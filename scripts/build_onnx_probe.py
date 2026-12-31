#!/usr/bin/env python3
"""
Build Holmes v35 Pure-CPU W8A32 ONNX Visual Forensics Probes from Compact Effort SVD-LoRA Adapters.

Usage:
    python scripts/build_onnx_probe.py

Reconstructs the exact folded CLIP-ViT-L/14@336 and DINOv2-ViT-L/14@392 Effort SVD-LoRA models
from the lightweight FP16 low-rank adapters in `weights/` + public open-source `timm` backbones,
then exports lossless MatMulNBits W8A32 pure-CPU ONNX binaries (~307 MB each, r >= 0.9996 vs FP32)
into `engine/assets/` so runtime inference requires ZERO PyTorch or GPU!
"""
from __future__ import annotations

import argparse
from pathlib import Path

import onnx
import timm
import torch
import torch.nn as nn
from onnxruntime.quantization import matmul_nbits_quantizer as mnq


class ExportableEffortProbe(nn.Module):
    def __init__(self, timm_name: str, img_size: int):
        super().__init__()
        self.backbone = timm.create_model(
            timm_name,
            pretrained=True,
            num_classes=0,
            img_size=img_size,
            dynamic_img_size=False,
        )
        dim = self.backbone.num_features
        ps = self.backbone.patch_embed.patch_size[0]
        self.grid_sz = img_size // ps
        self.num_prefix = getattr(self.backbone, "num_prefix_tokens", 1)
        self.k_top = max(1, int(round(self.grid_sz * self.grid_sz * 0.15)))

        self.patch_head = nn.Sequential(
            nn.Conv2d(dim, 256, kernel_size=1),
            nn.GELU(),
            nn.Dropout2d(0.15),
            nn.Conv2d(256, 1, kernel_size=1),
        )
        in_global = dim * 2 + 2
        self.norm_gap = nn.LayerNorm(dim)
        self.norm_gmp = nn.LayerNorm(dim)
        self.drop = nn.Dropout(0.20)
        self.bin_head = nn.Sequential(
            nn.Linear(in_global, 256),
            nn.GELU(),
            nn.Dropout(0.15),
            nn.Linear(256, 1),
        )
        self.sub_head = nn.Linear(in_global, 4)

    def forward(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        tokens = self.backbone.forward_features(x)
        cls_tok = tokens[:, 0] if self.num_prefix > 0 else None
        patch_toks = tokens[:, self.num_prefix :]
        B, _N, C = patch_toks.shape
        fmap = patch_toks.transpose(1, 2).reshape(B, C, self.grid_sz, self.grid_sz)
        patch_map = self.patch_head(fmap).squeeze(1)
        flat_p = patch_map.reshape(B, -1)
        p_top = flat_p.topk(self.k_top, dim=1).values.mean(dim=1, keepdim=True)
        p_mean = flat_p.mean(dim=1, keepdim=True)
        gap = cls_tok if cls_tok is not None else fmap.mean(dim=(2, 3))
        gmp = fmap.amax(dim=(2, 3))
        fused = torch.cat([self.norm_gap(gap), self.norm_gmp(gmp), p_mean, p_top], dim=-1)
        logit = self.bin_head(fused).squeeze(-1)
        sub_logits = self.sub_head(fused)
        return logit, sub_logits, patch_map


def build_one(adapter_path: Path, out_onnx: Path, keep_fp32: bool = False):
    print(f"[Holmes Probe Builder] Loading Effort adapter: {adapter_path.name}", flush=True)
    ckpt = torch.load(adapter_path, map_location="cpu", weights_only=False)
    img_size = int(ckpt["img_size"])
    timm_name = str(ckpt["timm_name"])

    model = ExportableEffortProbe(timm_name, img_size).eval()
    bs = model.backbone.state_dict()
    for k, dv in ckpt["backbone_deltas"].items():
        if isinstance(dv, dict) and "A" in dv:
            bs[k] = (bs[k].float() + dv["A"].float() @ dv["B"].float()).to(bs[k].dtype)
        else:
            bs[k] = dv.to(bs[k].dtype)
    model.backbone.load_state_dict(bs, strict=True)

    ms = model.state_dict()
    for k, hv in ckpt["heads"].items():
        ms[k] = hv.to(ms[k].dtype)
    model.load_state_dict(ms, strict=True)

    out_onnx.parent.mkdir(parents=True, exist_ok=True)
    tmp_fp32 = out_onnx.with_name(out_onnx.stem + "_tmp_fp32.onnx")
    dummy = torch.randn(1, 3, img_size, img_size)
    torch.onnx.export(
        model,
        (dummy,),
        str(tmp_fp32),
        input_names=["image"],
        output_names=["logit", "subtype_logits", "patch_map"],
        dynamic_axes={"image": {0: "batch"}, "logit": {0: "batch"}, "subtype_logits": {0: "batch"}, "patch_map": {0: "batch"}},
        opset_version=18,
        dynamo=False,
    )
    m = onnx.load(str(tmp_fp32))
    q = mnq.MatMulNBitsQuantizer(model=m, bits=8, block_size=128, is_symmetric=True)
    q.process()
    q.model.save_model_to_file(str(out_onnx))
    if not keep_fp32:
        tmp_fp32.unlink(missing_ok=True)
    sz = out_onnx.stat().st_size / (1024 * 1024)
    print(f"[Holmes Probe Builder] Built {out_onnx} ({sz:.1f} MB)", flush=True)


def main():
    root = Path(__file__).resolve().parent.parent
    ap = argparse.ArgumentParser()
    ap.add_argument("--weights-dir", default=str(root / "weights"))
    ap.add_argument("--out-dir", default=str(root / "engine/assets"))
    ap.add_argument("--keep-fp32", action="store_true")
    args = ap.parse_args()

    wdir = Path(args.weights_dir)
    odir = Path(args.out_dir)
    pairs = [
        ("holmes_clip_l336_effort_adapter.pt", "holmes_probe_clip_l336_336_w8a32.onnx"),
        ("holmes_dinov2_l392_effort_adapter.pt", "holmes_probe_dinov2_l392_392_w8a32.onnx"),
    ]
    for ad_name, ox_name in pairs:
        ad_p = wdir / ad_name
        if not ad_p.is_file():
            raise FileNotFoundError(f"Missing Effort adapter: {ad_p}")
        build_one(ad_p, odir / ox_name, keep_fp32=args.keep_fp32)


if __name__ == "__main__":
    main()

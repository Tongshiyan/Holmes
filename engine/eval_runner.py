#!/usr/bin/env python3
"""
Concurrent benchmark evaluator & error-clustering analyzer for AIGC / Deepfake Detection Agent.
Evaluates both raw and adversarial stripped views, computing Acc, F1, Macro-F1, TPR, TNR, FPR,
ROC-AUC, EER, TPR@FPR=5%, per-slice recall/FPR, tool usage, and latency percentiles.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import math
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_case import run_single_case


def compute_roc_auc_and_eer(y_true: list[int], y_score: list[float]) -> tuple[float, float, float]:
    pairs = sorted(zip(y_score, y_true), key=lambda x: -x[0])
    pos = sum(y_true)
    neg = len(y_true) - pos
    if pos == 0 or neg == 0:
        return 0.0, 1.0, 0.0
    # Compute full ROC curve across unique thresholds
    tps, fps = [0], [0]
    tp = fp = 0
    i = 0
    n = len(pairs)
    while i < n:
        j = i
        while j < n and pairs[j][0] == pairs[i][0]:
            if pairs[j][1] == 1:
                tp += 1
            else:
                fp += 1
            j += 1
        tps.append(tp)
        fps.append(fp)
        i = j
    tprs = [t / pos for t in tps]
    fprs = [f / neg for f in fps]
    auc = 0.0
    for k in range(1, len(tprs)):
        auc += (fprs[k] - fprs[k - 1]) * (tprs[k] + tprs[k - 1]) / 2.0
    # EER
    eer = 1.0
    for tpr, fpr in zip(tprs, fprs):
        fnr = 1.0 - tpr
        err = max(fpr, fnr)
        if err < eer:
            eer = err
    # TPR @ FPR <= 5%
    tpr_at_5 = 0.0
    for tpr, fpr in zip(tprs, fprs):
        if fpr <= 0.05 and tpr > tpr_at_5:
            tpr_at_5 = tpr
    return round(auc, 4), round(eer, 4), round(tpr_at_5, 4)


def summarize_results(records: list[dict], threshold: int = 50) -> dict:
    # Deduplicate by case_id (preferring ok=True latest record)
    dedup: dict[str, dict] = {}
    for r in records:
        cid = r["case_id"]
        if cid not in dedup or (r.get("ok") and not dedup[cid].get("ok")) or r.get("ok"):
            dedup[cid] = r
    records = list(dedup.values())

    total = len(records)
    valid_recs = [r for r in records if r.get("ok") and r.get("verdict_obj")]
    valid_cnt = len(valid_recs)

    y_true, y_score, y_pred = [], [], []
    tp = fp = tn = fn = 0
    by_slice = defaultdict(lambda: {"n": 0, "valid": 0, "correct": 0, "tp": 0, "fp": 0, "tn": 0, "fn": 0, "verdicts": Counter()})
    by_stratum = defaultdict(lambda: {"n": 0, "valid": 0, "tp": 0, "fp": 0, "tn": 0, "fn": 0, "y_true": [], "y_score": []})
    tool_usage = Counter()
    total_tool_calls = 0
    latencies = []
    verdict_counts = Counter()

    for r in records:
        sl = r["slice"]
        st = r.get("stratum") or sl.split("_")[0]
        lbl = int(r["label"])
        by_slice[sl]["n"] += 1
        by_stratum[st]["n"] += 1
        if not (r.get("ok") and r.get("verdict_obj")):
            continue
        by_slice[sl]["valid"] += 1
        by_stratum[st]["valid"] += 1
        vo = r["verdict_obj"]
        prob = int(vo["fake_prob"])
        verdict = vo["verdict"]
        verdict_counts[verdict] += 1
        by_slice[sl]["verdicts"][verdict] += 1

        # Clean calibrated binary prediction from fake_prob >= threshold
        pred = 1 if prob >= threshold else 0

        y_true.append(lbl)
        y_score.append(float(prob))
        y_pred.append(pred)
        by_stratum[st]["y_true"].append(lbl)
        by_stratum[st]["y_score"].append(float(prob))

        if lbl == 1 and pred == 1:
            tp += 1; by_slice[sl]["tp"] += 1; by_slice[sl]["correct"] += 1; by_stratum[st]["tp"] += 1
        elif lbl == 0 and pred == 1:
            fp += 1; by_slice[sl]["fp"] += 1; by_stratum[st]["fp"] += 1
        elif lbl == 0 and pred == 0:
            tn += 1; by_slice[sl]["tn"] += 1; by_slice[sl]["correct"] += 1; by_stratum[st]["tn"] += 1
        else:
            fn += 1; by_slice[sl]["fn"] += 1; by_stratum[st]["fn"] += 1

        tc = r.get("tool_calls") or []
        total_tool_calls += len(tc)
        for c in tc:
            tool_usage[c.get("tool", "unknown")] += 1
        latencies.append(float(r.get("elapsed_sec", 0.0)))

    acc = (tp + tn) / max(1, valid_cnt)
    prec = tp / max(1, tp + fp)
    tpr = tp / max(1, tp + fn)
    tnr = tn / max(1, tn + fp)
    fpr = fp / max(1, tn + fp)
    f1_pos = 2 * prec * tpr / max(1e-9, prec + tpr)
    npv = tn / max(1, tn + fn)
    f1_neg = 2 * npv * tnr / max(1e-9, npv + tnr)
    macro_f1 = (f1_pos + f1_neg) / 2.0
    auc, eer, tpr5 = compute_roc_auc_and_eer(y_true, y_score)

    slice_summary = {}
    for sl, d in sorted(by_slice.items()):
        v = max(1, d["valid"])
        slice_summary[sl] = {
            "n": d["n"],
            "valid": d["valid"],
            "acc": round(d["correct"] / v, 4),
            "tp": d["tp"], "fp": d["fp"], "tn": d["tn"], "fn": d["fn"],
            "verdicts": dict(d["verdicts"]),
        }

    stratum_summary = {}
    for st, d in sorted(by_stratum.items()):
        v = max(1, d["valid"])
        s_acc = (d["tp"] + d["tn"]) / v
        s_tpr = d["tp"] / max(1, d["tp"] + d["fn"])
        s_fpr = d["fp"] / max(1, d["tn"] + d["fp"])
        s_auc, s_eer, s_tpr5 = compute_roc_auc_and_eer(d["y_true"], d["y_score"])
        stratum_summary[st] = {
            "n": d["n"], "valid": d["valid"],
            "acc": round(s_acc, 4), "tpr": round(s_tpr, 4), "fpr": round(s_fpr, 4),
            "auc": s_auc, "eer": s_eer, "tpr_at_fpr5": s_tpr5,
            "tp": d["tp"], "fp": d["fp"], "tn": d["tn"], "fn": d["fn"],
        }

    return {
        "total": total,
        "valid": valid_cnt,
        "valid_rate": round(valid_cnt / max(1, total), 4),
        "threshold": threshold,
        "confusion": {"tp": tp, "fp": fp, "tn": tn, "fn": fn},
        "accuracy": round(acc, 4),
        "precision": round(prec, 4),
        "recall_tpr": round(tpr, 4),
        "specificity_tnr": round(tnr, 4),
        "fpr": round(fpr, 4),
        "f1_fake": round(f1_pos, 4),
        "macro_f1": round(macro_f1, 4),
        "roc_auc": auc,
        "eer": eer,
        "tpr_at_fpr5": tpr5,
        "avg_tool_calls": round(total_tool_calls / max(1, valid_cnt), 2),
        "tool_usage": dict(tool_usage),
        "verdict_dist": dict(verdict_counts),
        "latency_p50": round(float(np.percentile(latencies, 50)), 2) if latencies else 0.0,
        "latency_p95": round(float(np.percentile(latencies, 95)), 2) if latencies else 0.0,
        "by_stratum": stratum_summary,
        "by_slice": slice_summary,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--view", choices=["raw", "stripped"], default="raw")
    ap.add_argument("--mode", choices=["baseline", "agent"], default="agent")
    ap.add_argument("--tools", default="")
    ap.add_argument("--prefill", action="store_true")
    ap.add_argument("--no-academic-cot", action="store_true")
    ap.add_argument("--blind-pass2", action="store_true")
    ap.add_argument("--dual-pass", action="store_true")
    ap.add_argument("--parallel-2view", action="store_true")
    ap.add_argument("--tier-calibration", action="store_true")
    ap.add_argument("--fuse-physics", action="store_true")
    ap.add_argument("--tool-budget", type=int, default=2)
    ap.add_argument("--effort", default="low")
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--tag", required=True)
    a = ap.parse_args()

    out_dir = Path(a.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_jsonl = out_dir / f"{a.tag}.jsonl"
    out_summary = out_dir / f"{a.tag}_summary.json"

    rows = [json.loads(l) for l in Path(a.dataset).read_text(encoding="utf-8").splitlines() if l.strip()]
    if a.limit > 0:
        rows = rows[:a.limit]

    tools = [x.strip() for x in a.tools.split(",") if x.strip()]
    path_key = "raw_path" if a.view == "raw" else "stripped_path"

    # Resume support: skip already ok cases if rerunning same tag
    done_map = {}
    if out_jsonl.exists():
        for l in out_jsonl.read_text(encoding="utf-8").splitlines():
            if l.strip():
                obj = json.loads(l)
                if obj.get("ok"):
                    done_map[obj["case_id"]] = obj

    todo = [r for r in rows if r["case_id"] not in done_map]
    print(f"[{a.tag}] total={len(rows)}, resumed_ok={len(done_map)}, todo={len(todo)}, view={a.view}, mode={a.mode}, tools={tools}, prefill={a.prefill}, workers={a.workers}", flush=True)

    t0 = time.time()
    results = list(done_map.values())

    def _run_one(r: dict) -> dict:
        res = run_single_case(
            r[path_key],
            mode=a.mode,
            enabled_tools=tools,
            use_prefill=a.prefill,
            academic_cot=not a.no_academic_cot,
            blind_pass2=a.blind_pass2,
            dual_pass=a.dual_pass,
            parallel_2view=a.parallel_2view,
            tier_calibration=a.tier_calibration,
            fuse_physics=a.fuse_physics,
            tool_budget=a.tool_budget,
            effort=a.effort,
        )
        merged = {
            "case_id": r["case_id"],
            "label": r["label"],
            "stratum": r.get("stratum", ""),
            "slice": r["slice"],
            "subtype": r.get("subtype", ""),
            "generator_or_source": r.get("generator_or_source", ""),
            "remarks": r.get("remarks", ""),
            "orig_format": r.get("orig_format", ""),
            "view": a.view,
            "img_path": r[path_key],
            **res,
        }
        return merged

    with out_jsonl.open("a", encoding="utf-8") as fout:
        with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as ex:
            futs = [ex.submit(_run_one, r) for r in todo]
            done_cnt = len(done_map)
            for fut in concurrent.futures.as_completed(futs):
                rec = fut.result()
                results.append(rec)
                fout.write(json.dumps(rec, ensure_ascii=False) + "\n")
                fout.flush()
                done_cnt += 1
                if done_cnt % 20 == 0 or done_cnt == len(rows):
                    cur = summarize_results(results)
                    print(
                        f"  [{done_cnt}/{len(rows)}] elapsed={time.time()-t0:.1f}s | "
                        f"valid={cur['valid']} acc={cur['accuracy']:.3f} f1={cur['f1_fake']:.3f} "
                        f"tpr={cur['recall_tpr']:.3f} fpr={cur['fpr']:.3f} auc={cur['roc_auc']:.4f} "
                        f"tools/img={cur['avg_tool_calls']} p50={cur['latency_p50']}s",
                        flush=True,
                    )

    summary = summarize_results(results)
    summary["tag"] = a.tag
    summary["view"] = a.view
    summary["mode"] = a.mode
    summary["tools"] = tools
    summary["prefill"] = a.prefill
    summary["academic_cot"] = not a.no_academic_cot
    summary["blind_pass2"] = a.blind_pass2
    summary["dual_pass"] = a.dual_pass
    summary["parallel_2view"] = a.parallel_2view
    summary["tier_calibration"] = a.tier_calibration
    summary["fuse_physics"] = a.fuse_physics
    summary["tool_budget"] = a.tool_budget
    summary["wall_time_sec"] = round(time.time() - t0, 1)
    out_summary.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\n=== FINAL SUMMARY ===")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

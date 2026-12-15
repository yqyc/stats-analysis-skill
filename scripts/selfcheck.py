#!/usr/bin/env python3
"""selfcheck.py — 交付闸门（第 4 步，零模型请求）。

检查 result.json 是否满足交付要求；FAIL 则按提示修 plan 重跑 analyze。
1. case_id 与 /input/case.json 一致；output_contract 字段齐全
2. results 非空；每个结果有 qid/type/interpretation，统计类有 p_value（∈[0,1]）、effect_size、区间
3. 数值有限、CI 下界 ≤ 上界
4. report.md / stats.json 存在；result.status 与是否有 error 一致

用法：python3 scripts/selfcheck.py --out /app/output --case /input/case.json
"""
import argparse
import json
import math
import os
import sys


def load(p, d=None):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return d


def contract_fields(case):
    raw = case.get("output_contract") or case.get("outputContract") or []
    out = []
    if isinstance(raw, dict):
        for k, v in raw.items():
            out.append((str(k), bool(v) if isinstance(v, bool) else True))
    elif isinstance(raw, list):
        for it in raw:
            if isinstance(it, str):
                out.append((it, True))
            elif isinstance(it, dict):
                nm = it.get("name") or it.get("key") or it.get("field")
                if nm:
                    out.append((str(nm), bool(it.get("required", True))))
    return out


def finite(x):
    try:
        v = float(x)
        return not (math.isnan(v) or math.isinf(v))
    except Exception:
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/app/output")
    ap.add_argument("--case", default="/input/case.json")
    args = ap.parse_args()

    rp = os.path.join(args.out, "result.json")
    problems, warns = [], []
    if not os.path.exists(rp):
        print(f"FAIL: 缺 result.json（先跑 analyze.py）: {rp}", file=sys.stderr)
        sys.exit(2)
    r = load(rp, {}) or {}
    case = load(args.case, {}) or {}

    cid = case.get("case_id") or case.get("id")
    if cid and r.get("case_id") != cid:
        problems.append(f"case_id 不一致: result={r.get('case_id')} case={cid}")

    for name, req in contract_fields(case):
        if name not in r and req:
            problems.append(f"output_contract 字段缺失: {name}")

    res = r.get("results") or []
    if not res:
        problems.append("results 为空")

    for x in res:
        qid = x.get("qid")
        if not x.get("qid") or not x.get("type"):
            problems.append(f"结果缺 qid/type: {x.get('qid')}")
        if x.get("error"):
            warns.append(f"{qid}: {x['error'][:120]}")
            continue
        if not x.get("interpretation"):
            problems.append(f"{qid}: 缺 interpretation")
        t = x.get("type")
        if t in ("group_compare", "correlation", "paired_compare", "categorical_assoc"):
            p = x.get("p_value")
            if p is None:
                problems.append(f"{qid}: 缺 p_value")
            elif not finite(p) or not (0 <= float(p) <= 1):
                problems.append(f"{qid}: p_value 非法 ({p})")
            e = x.get("effect_size") or {}
            if not e.get("name") or e.get("value") is None:
                problems.append(f"{qid}: 缺效应量")
            ci = (x.get("ci_95") or (x.get("difference") or {}).get("ci_95")
                  or (x.get("effect_size") or {}).get("ci_95"))
            if isinstance(ci, list) and len(ci) == 2 and None not in ci:
                if float(ci[0]) > float(ci[1]):
                    problems.append(f"{qid}: CI 下界>上界 {ci}")
            elif t in ("group_compare", "correlation"):
                warns.append(f"{qid}: 无 95% CI（注明于 limitations 即可）")
        if t == "group_compare" and x.get("groups"):
            n = sum(g.get("n", 0) for g in x["groups"])
            if x.get("n") is not None and int(x["n"]) != int(n):
                problems.append(f"{qid}: n 与各组 n 之和不一致")

    st = r.get("status")
    if st == "success" and any(x.get("error") for x in res):
        problems.append("status=success 但有 error 结果，应为 partial")
    if st not in ("success", "partial", "failed"):
        problems.append(f"status 非法: {st}")

    for f in ("report.md", "stats.json"):
        if not os.path.exists(os.path.join(args.out, f)):
            problems.append(f"缺产物: {f}")
    for fig in (r.get("figures") or []):
        if not os.path.exists(fig):
            warns.append(f"图不存在: {os.path.basename(fig)}")

    if problems:
        print(f"FAIL: {len(problems)} 项")
        for p in problems:
            print(" -", p)
        sys.exit(1)
    for w in warns:
        print(" [warn]", w)
    print(f"PASS: status={st} | {len(res)} 个结果 | 契约字段齐全 | 数值/区间/产物 OK")
    sys.exit(0)


if __name__ == "__main__":
    main()

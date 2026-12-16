---
name: stats-analysis-and-interpretation
description: "科研数据的统计分析与结果解读 Skill：读数据字典与 CSV/SQLite → 清洗（缺失/异常/重复，全程留痕）→ 描述统计 → 按设计选检验并先验前提（正态性/方差齐性）→ 效应量 + 95% 置信区间 → 中文结果解读，交付可复算的 result.json/report.md/图。适用于组间比较、配对比较、相关、分类关联。触发词：统计分析、假设检验、t 检验、方差分析、效应量、置信区间、p 值、缺失值、异常值。"
---

# 统计分析与结果解读

## 何时用
/input 下给了若干表格或 SQLite 数据库 + 数据字典 + 一个或几个科研问题（比较组间差异 / 相关 / 分类关联），要交出**能复算、带效应量与区间、经得起复核**的结论时。

## 输入
`/input/case.json`、`/input/task.md`（题面与 output_contract）、数据文件（csv / tsv / sqlite / xlsx）、字典文件。**先 `ls /input` 看实际有什么，读字典确认字段语义与单位。**

## 步骤（0 → 6，脚本全部零模型请求）

0. 记时间：`date +%s > /app/work/start_time`
1. 概览：
   ```bash
   python3 scripts/profile.py --input /input --out /app/work/profile.json
   ```
   看每张表的列类型、缺失（含 -999 / NA / 空）、重复行、候选分组列与数值列、字典文件位置。
2. 写分析计划 `/app/work/analysis_plan.json`（格式见 `templates/analysis_plan.md`）：
   `questions[]`（`group_compare` / `paired_compare` / `correlation` / `categorical_assoc` / `describe`）、`alpha`、`cleaning`。
   **问题名与列名必须来自实际数据**（对照 profile 输出与字典）。
3. 清洗：`python3 scripts/clean.py --plan /app/work/analysis_plan.json --input /input --work /app/work`
   → `work/clean/*.csv` + `work/clean_log.json`（每步影响数量）。
4. 统计与解读：`python3 scripts/analyze.py --plan /app/work/analysis_plan.json --work /app/work --out /app/output --case /input/case.json`
   → `result.json`、`stats.json`、`report.md`、`figures/*.png`
5. 闸门：`python3 scripts/selfcheck.py --out /app/output --case /input/case.json` → PASS 才算可交付；FAIL 按提示修 plan 重跑 3-4。
6. 时间：每次模型调用前 `python3 scripts/tick.py --budget 900 --ratio 0.8`，**exit 1（TIME_UP）就停止模型调用**，直接第 5 步出当前结果。

## 硬规则（脚本已实现，别绕过）
1. **缺失只报告不静默**：`-999`/`NA`/空 不等 0；不整行删了不说数量。每步进 `cleaning_log`。
2. **检验前必须报前提**：Shapiro-Wilk（每组）+ Levene。选检验：
   - 两组：正态+方差齐 → Student t；正态+方差不齐 → Welch t；非正态 → Mann-Whitney U。
   - 多组：正态+方差齐 → 单因素 ANOVA；正态+方差不齐 → Welch ANOVA；非正态 → Kruskal-Wallis。
   - 显著后做两两比较 + **Holm 校正**。
3. **每个结论必须齐**：n、统计量（df）、p、效应量（Cohen d / Hedges g / rank-biserial r / eta² / omega² / ε² / Cramér's V）、95% CI、α。
4. **多重比较**：同一族检验统一 Holm。
5. **单位**：从字典读；不同单位先换算（`cleaning.unit_conversions`）再算；没有单位写 unknown 并进 limits。
5b. **去重启发式**：列数≤3 或重复占比>30% 的表**只报告不删**（疑似真实重复观测，如只有 sex/outcome 两列的交叉表）；
   确实要删请在 plan 里写 `dedupe_subset`。
6. **数字只从 stats.json 引用**：报告里每个数都能在 result.json 找到，不手写。
7. **不编造**：样本不足 / 假设不成立 / 无法判断 → 写进 `limits` 与 `uncertainty`，不硬答。

## result.json 结构（详见 templates/result_schema.md）
`case_id / status / alpha / results[] / assumptions / effect_sizes / confidence_intervals / interpretation /
cleaning / coverage（七类情形覆盖清单）/ reproducibility{versions,seed,input_sha256} / artifacts / figures / figure_spec
/ limitations / uncertainty / changes / limits`
+ `output_contract` 的全部字段（缺则 null 并在 `limits` 说明）。
每条 `results[]` 带 `sensitivity`（换相反家族检验的 p 与结论是否一致）与 `figure_spec`（图型 + 选择理由）。

## 边界
- 不做实验设计、样本量估算与论文写作；不做未声明填补（impute）或删数据。
- 相关不等于因果；统计显著不等于实际意义——解读里都写明。
- 数据分布不满足假设时不用参数方法硬算。

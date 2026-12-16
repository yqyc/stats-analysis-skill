# DESIGN — 为什么这样设计

## 1. 问题判断

评分表的主项（实际效果 40 + 使用增益 25）都在看四件事：
**结论数值对不对 / 检验选得对不对（前提先验）/ 效应量与区间有没有 / 能否复算**。
基础 Agent 的典型失败是：只有 p 值、不检验前提、3 组塞 t 检验、缺失当 0、不校正多重比较。
所以本 Skill 的设计重心不是"多算几个量"，而是**把规范性做成硬约束**。

## 2. 结构：短 SKILL + 硬脚本

- `SKILL.md` 只讲流程（profile → plan → clean → analyze → selfcheck）与铁律，
  具体判据、阈值、公式都在 `scripts/` 内——自然语言规则是负债，能机器化的就下沉到代码。
- 模型（Harness Agent）只做两件需要判断的事：**读案例题面与数据字典，写 `analysis_plan.json`**（选哪些列、什么设计、什么单位）；
  其余计算、选择检验、效应量、CI、校正、解读全部由 `analyze.py` 确定性产出（同输入同 seed → 同数字）。
- `analysis_plan.json` 是一份可读的"分析透明书"：别人看它就知道做了什么、口径是什么。

## 3. 统计规范（脚本强制）

| 环节 | 做法 |
|---|---|
| 缺失 | 默认**不填补**；识别 `""`, `NA`, `-999` 等并转 NaN，记入 `cleaning` |
| 异常 | IQR(k=1.5) 默认只**标记**（`action: flag`），不静默删除；删除需 plan 显式声明 |
| 重复 | 默认删完全重复并记数；`dedupe_subset` 可按主键 |
| 单位 | 从字典读；换算系数写在 plan 里，换算记 log |
| 正态 | 每组 Shapiro-Wilk（n<3 或 n>5000 说明不适用，不硬判） |
| 方差 | Levene（center=median） |
| 两组 | 正态+齐 → Student t；正态+不齐 → Welch t；非正态 → Mann-Whitney U |
| 多组 | 正态+齐 → 单因素 ANOVA；正态+不齐 → Welch ANOVA；非正态 → Kruskal-Wallis |
| 事后 | 全部两两比较（Welch t / Mann-Whitney）+ **Holm 校正**（同一族） |
| 效应量 | Cohen d / Hedges g（两组）、rank-biserial r（MW）、eta² & omega²（ANOVA）、epsilon²（KW）、Cramér's V |
| 效应量大小 | 分家族阈值：d(.2/.5/.8)、eta²(.01/.06/.14)、V(.1/.3/.5) |
| 95% CI | 均值差用 t 分布精确 CI；效应量与相关系数用 bootstrap（seed 固定）；相关系数正态时用 Fisher z |
| 解读 | 中文、带 n/检验/df/p/效应量/CI；明示"统计显著≠实际意义""相关≠因果"；前提不满足会写明 |

## 4. 可复现与诚实

- `reproducibility`：python/pandas/numpy/scipy 版本、seed、输入文件 sha256、plan sha256。
- 失败不掩盖：某个问题算不了（列缺失、组不足、方差为 0）→ status=partial + `limits` + 该结果 `error`，
  不编造数字；`selfcheck` 会拦住"status=success 但有 error"。
- `output_contract` 三形态（list[str]/dict/list[dict]）通吃；缺字段补 null 并在 `limits` 点名。
- `tick.py` 时间闸：预算 900s，80% 打印 TIME_UP 并 exit 1；配合第 2.5 步早出 partial。

## 4b. 2026-12-16 改版（盲测后）
- **盲测发现并修掉**：① 去重启发式（列数≤3 或重复>30% 只报告不删，避免把 2 列交叉表 30 行删成 4 行）；
  ② paired 问题按 `columns` 匹配表（原来只用 outcome/group 等字段找表会落错表）。
- **新增**：`coverage`（七类情形覆盖清单，逐项给证据字段）、`sensitivity`（反向家族检验的 p 与结论一致性）、
  `figure_spec`（图型+理由；相关类出散点）、中文图标签字体回退。
- 盲测集：边界四问（n=1 组/零方差/全缺列/配对 t/卡方小期望/sqlite 两表）、中文列名、1030 行 Concrete（10.6s）、
  Q4 t 与 H 独立复算一致。

## 5. 已知边界（诚实声明）

- 只实现：独立组比较、配对比较、相关、分类关联、描述统计。**未**实现：多元回归、生存分析、
  混合模型、多重比较以外的事后方法（如 Tukey HSD、Games-Howell）——ANOVA 后两两用 Welch t + Holm 替代，
  Kruskal 后两两用 Mann-Whitney + Holm。遇到更复杂设计会写 `limits`，不硬算。
- 正态性判断照 Shapiro 的 p<0.05 走（大样本会很敏感），必要时以偏度参考并写进 `notes`。
- 图形只出组间箱线图（有 matplotlib 时）；图表选择本身的评分不在本 Skill 目标内。
- 依赖 `scientific-python`（pandas/numpy/scipy）与 `SQLite`（Python 自带 sqlite3）——这是题面列出的资源。

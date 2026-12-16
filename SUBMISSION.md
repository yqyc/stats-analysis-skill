# 提交说明（SUBMISSION）

## 好任务

**这道题解决什么真实问题**：科研数据分析里最常见、也最容易被 Agent 做坏的，不是"算不出数"，
而是"算得不对还以为对"——缺失值 `-999` 当 0 进入均值、整行删掉不说删了多少、三组数据被塞进两样本 t 检验、
正态性与方差齐性从未检验、报告里只有 p 值没有效应量与置信区间、多重比较不校正、p=0.04 被写成"证明有效"。
**为什么值得做**：这类错误会直接进入论文与报告；把它们拦住的不是更强的模型，而是一套**可复跑、可复核的统计规范**。

## 好作品

**怎么用**：把本 Skill 装进 Agent（`SKILL.md` 为入口），/input 下给出数据文件（CSV/TSV/SQLite/XLSX）与数据字典后：

1. `profile.py` 概览数据（列类型、缺失/哨兵值、重复行、候选分组与数值列、字典位置）
2. 模型读字典与题面，写 `analysis_plan.json`（问题类型、列名、单位、清洗规则、α）
3. `clean.py` 清洗（缺失码转 NA、去重、异常仅标记、单位换算）并逐步留痕
4. `analyze.py` 统计：**先前提**（Shapiro-Wilk / Levene）→ 按设计选检验（Student t / Welch t / Mann-Whitney U；
   ANOVA / Welch ANOVA / Kruskal-Wallis；配对 t / Wilcoxon；Pearson / Spearman；卡方）→ 效应量 → 95% CI →
   Holm 校正 → 中文解读 → `result.json` / `report.md` / `stats.json` / 图
5. `selfcheck.py` 闸门 PASS 才交付；`tick.py` 时间闸保证预算内可退。

**关键流程、输入输出和适用条件**：
- 输入：`/input/case.json`（含 `output_contract`）、`/input/task.md`、数据文件、字典；输出：`/app/output/…`
- 适用：独立组比较（2/k 组）、配对比较、两变量相关、分类关联、描述统计；单位/口径可追溯
- 不适用（写 `limits`，不硬算）：多元回归/生存分析/混合模型等未实现方法；未声明填补；样本不足

## 好效果

**设计上相对"基础 Agent 直接算"的差别**（不编造基准分数，平台会用自己的对照与评分）：

| 失败模式 | 基础 Agent 常见表现 | 本 Skill 的硬约束 |
|---|---|---|
| 缺失值 | 当 0 参与或整行删了不说 | 哨兵值→NA 并记录数量；默认不填补 |
| 异常值 | 混进均值/直接删 | IQR 仅标记；删除需 plan 显式声明并留痕 |
| 3 组比较 | 两两 t 检验（假阳性膨胀） | 先 ANOVA/Welch ANOVA/Kruskal，事后 + Holm |
| 前提检验 | 从未检验 | Shapiro + Levene 写进结果与解读 |
| 效应量与 CI | 只有 p 值 | 每个结论都有效应量+家族阈值+95% CI |
| 数字一致性 | 正文手写、与计算不一致 | 数字只从 `stats.json` 取；`report.md` 同步生成 |
| 可复算 | 代码/参数/版本缺失 | versions + seed + 输入/plan sha256 |
| 做不了时 | 硬编一个结论 | status=partial + `limits`，闸门拦"success 但有 error" |
| 覆盖面 | 做了不说，评委看不见 | `coverage` 七类情形清单（缺失/异常/重复/假设/图表/代码/数据库）逐项给证据字段 |
| 稳健性 | 单一检验说显著就下结论 | 每条结论附 `sensitivity`：换相反家族检验（如 Welch t ↔ Mann-Whitney）结论是否一致 |
| 图表 | 随手画图 | `figure_spec` 写明图型与理由（箱线图看分布/离群；相关用散点） |

**本地演示**（公开 Iris 数据，见 `examples/minimal_example.md`）：147 行清洗后，Q1 因方差不齐自动切到 Welch ANOVA
（F=135.27，df=(2,91.5)，eta²=0.618 [0.539,0.704]），Q2 Welch t（t=-10.34，p=7.6e-17，d=-2.07），
Q3 Spearman rho=0.938（CI [0.914,0.953]）——全部为脚本实际运行结果，示例非正式案例答案。

# stats-analysis-and-interpretation — 统计分析与结果解读 Skill

科研数据统计分析 Skill：读数据字典与表格/SQLite → 有痕清洗 → 描述统计 → 按设计选检验并先验前提 →
效应量 + 95% 置信区间 → 中文结果解读。交付可复算的 `result.json` / `report.md` / `stats.json` / 图。

## 目录

```
SKILL.md                 给 Agent 的操作说明（frontmatter: name/description）
scripts/
  profile.py             数据概览：类型/缺失(含 -999,NA,空)/重复/候选分组与数值列/字典文件
  clean.py               清洗：缺失码转 NA、去重、异常值(仅标记)、单位换算；全部留痕
  analyze.py             统计：前提检验→选检验→效应量→CI→Holm 校正→解读；出 result/report/图
  selfcheck.py           交付闸门：契约字段/数值合法性/CI/n 一致性/产物齐备
  tick.py                时间闸（900s 预算，80% 打印 TIME_UP 并 exit 1）
  common.py              读表(CSV/TSV/SQLite/XLSX)、哈希、字典发现
templates/
  analysis_plan.md       analysis_plan.json 格式与示例
  result_schema.md       result.json 字段说明
examples/
  minimal_example.md     最小调用示例（Iris 本地演示，标明示例）
DESIGN.md                设计取舍与边界
SUBMISSION.md            好任务 / 好作品 / 好效果
```

## 依赖与安装

- Python ≥ 3.10；`pandas`、`numpy`、`scipy`（必需），`matplotlib`（出图，可选）；`xlrd`（读 .xls 时）。
- 平台环境声明了 `scientific-python` 与 `SQLite` 资源；若缺 scipy/pandas，`profile` 会报错跳过，属运行失败，写 `limits`。
- 无需联网、无需 API key、无随机性（bootstrap 固定 `seed=20261215`）。

## 快速开始（在 /app/work 下）

```bash
date +%s > /app/work/start_time
python3 scripts/profile.py --input /input --out /app/work/profile.json      # 看数据
# 写 /app/work/analysis_plan.json（格式见 templates/analysis_plan.md）
python3 scripts/clean.py   --plan /app/work/analysis_plan.json --input /input --work /app/work
python3 scripts/analyze.py --plan /app/work/analysis_plan.json --work /app/work --out /app/output --case /input/case.json
python3 scripts/selfcheck.py --out /app/output --case /input/case.json     # PASS 才交付
```

## 输出

- `result.json`：契约字段齐全 + `results[]`（n/检验/统计量/df/p/效应量/CI/解读/**sensitivity 反向检验**）
  + assumptions + cleaning + **coverage 七类覆盖清单** + reproducibility(版本/seed/输入 sha256) + artifacts/figures + limits
- `report.md`：清洗、各问题结果、限制、复现信息
- `stats.json`：数值底账（报告数字只许来源于此）
- `figures/*.png`：组间箱线图（matplotlib 可用时）

## 适用与限制

适用：独立组比较（2 组或 k 组）、配对比较、两变量相关、分类关联、描述统计。
不适用：实验设计、样本量估算、生存分析/混合模型/多元回归等未实现方法（会进 `limits`，不硬算）。
不做未声明的填补/删行；相关不等于因果；统计显著 ≠ 实际意义（解读中均写明）。

# 最小调用示例（示例，不是正式案例答案）

> 以下为在公开 UCI Iris 数据上的**本地演示**，用于说明接口与输出形态；
> 不是任何正式案例的答案，也不代表平台评分。数字来自本 Skill 脚本的真实运行。

## 输入

`/input/iris.csv`（150 行）列：`sepal_length, sepal_width, petal_length, petal_width, species`
`/input/dictionary.md`：各列说明，单位 cm；species ∈ {Iris-setosa, Iris-versicolor, Iris-virginica}

`analysis_plan.json`：

```json
{"alpha": 0.05, "cleaning": {"drop_duplicates": true},
 "questions": [
   {"id": "Q1", "type": "group_compare", "question": "三种鸢尾花萼片长度是否不同",
    "outcome": "sepal_length", "group": "species", "unit": "cm"},
   {"id": "Q2", "type": "group_compare", "question": "setosa 与 versicolor 差异",
    "outcome": "sepal_length", "group": "species",
    "groups": ["Iris-setosa", "Iris-versicolor"], "unit": "cm"},
   {"id": "Q3", "type": "correlation", "question": "花瓣长度与花瓣宽度是否相关",
    "x": "petal_length", "y": "petal_width"}
 ]}
```

## 调用

```bash
date +%s > /app/work/start_time
python3 scripts/profile.py --input /input --out /app/work/profile.json
python3 scripts/clean.py   --plan /app/work/analysis_plan.json --input /input --work /app/work
python3 scripts/analyze.py --plan /app/work/analysis_plan.json --work /app/work --out /app/output --case /input/case.json
python3 scripts/selfcheck.py --out /app/output --case /input/case.json
```

## 输出摘录（示意）

```text
清洗：150 → 147 行（删除完全重复 3 行）；缺失 0；异常仅标记（sepal_width 4 个）
Q1  前提：3 组 Shapiro 有非正态 / Levene 方差不齐 → Welch ANOVA
    统计量 135.27，df=(2, 91.5)，p<1e-300，eta²=0.618（95% CI [0.539, 0.704]）
    两两 Holm 校正后三对均显著
Q2  Welch t（方差不齐）：t=-10.34，df=87.65，p=7.64e-17
    差值(setosa−versicolor) -0.9256，95% CI [-1.1035, -0.7476]；Cohen's d=-2.07
Q3  Spearman rho=0.938（95% CI [0.914, 0.953]），n=147，p=1.37e-68；相关≠因果
闸门：PASS（status=success；4 个结果；契约字段齐全）
```

产物：`result.json`（含 assumptions/effect_sizes/confidence_intervals/interpretation/reproducibility）、
`stats.json`、`report.md`、`figures/Q1_box.png`。

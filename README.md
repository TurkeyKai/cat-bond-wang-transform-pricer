# Catastrophe Bond (ILS) Wang Transform & Lane Pricer (`cat-bond-wang-transform-pricer`)

> **Beginner-Friendly Bilingual Guide (English Primary + 中文详解)**  
> A **zero-dependency pure-Python** Insurance-Linked Securities (**Catastrophe Bond**) pricing lab simulating compound Poisson-Pareto catastrophe loss distributions and pricing Junior/Mezz/Senior tranches using the **Wang (2000) Distortion Transform** and the **Lane Financial** empirical ILS spread model.  
> 零依赖纯 Python **巨灾债券（Cat Bond / ILS）** 定价实验室：模拟复合泊松-帕累托巨灾损失，并基于 **Wang 扭曲变换**与 **Lane Financial 模型** 对次级/夹层/优先档债券计算风险利差与期望损失倍数。

---

## Step-by-Step Quickstart | 零基础分步运行指南

```bash
git clone https://github.com/TurkeyKai/cat-bond-wang-transform-pricer.git
cd cat-bond-wang-transform-pricer
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m cat_bond --report docs/sample_catbond_report.html
open docs/sample_catbond_report.html
```

---

## Author | 作者

**Kai Teng (滕凯)** — Honours B.Sc. Specialist in Actuarial Science, University of Toronto · SOA Affiliate Member · [Portfolio](https://turkeykai.github.io)

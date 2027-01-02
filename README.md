# Catastrophe Bond (ILS) Wang Transform & Lane Pricer (`cat-bond-wang-transform-pricer`)

[![CI](https://github.com/TurkeyKai/cat-bond-wang-transform-pricer/actions/workflows/ci.yml/badge.svg)](https://github.com/TurkeyKai/cat-bond-wang-transform-pricer/actions/workflows/ci.yml)
[![LM Studio Local](https://img.shields.io/badge/LM%20Studio-ILS%20Memo-c2410c.svg)](src/cat_bond/lm_studio.py)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-15803d.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-orange.svg)](LICENSE)

> **Beginner-Friendly Bilingual Guide (English Primary + 中文详解)**  
> A **zero-dependency pure-Python** Insurance-Linked Securities (**Catastrophe Bond**) pricing lab simulating compound Poisson-Pareto catastrophe loss distributions, pricing Junior/Mezz/Senior tranches using the **Wang (2000) Distortion Transform** and the **Lane Financial** empirical ILS spread model, and generating privacy-first **local LM Studio** structuring memos.  
> 零依赖纯 Python **巨灾债券（Cat Bond / ILS）** 定价实验室：模拟复合泊松-帕累托巨灾损失，基于 **Wang (2000) 扭曲变换** 与 **Lane Financial 经验利差模型** 对次级/夹层/优先档债券计算风险利差与期望损失倍数，并接入本地 **LM Studio** 生成结构化简报。

---

## Step-by-Step Actuarial Walkthrough | 新手分步精算教程

### Step 1: Simulate Aggregate Catastrophe Losses (复合泊松-帕累托损失模拟)
- Annual event count $N \sim \text{Poisson}(\lambda_{\text{cat}})$ and single-event severity $X_i \sim \text{Pareto}(\alpha, x_m)$.
- For each tranche with attachment $A$ and exhaustion $E$, tranche fractional loss is $\min(E-A, \max(0, S - A)) / (E-A)$.

### Step 2: Apply the Wang (2000) Distortion Transform (Wang 扭曲变换定价)
- Standard normal CDF $\Phi$ distorts the empirical survival probability $S(u)$ using market price of risk $\lambda_W$:
  $$S^*(u) = \Phi\!\left(\Phi^{-1}(S(u)) + \lambda_W\right)$$
- Integrating $S^*(u)$ over $[0,1]$ yields the risk-adjusted expected loss and technical **Wang Spread (bps)**.

### Step 3: Benchmark Against Lane Financial Model (Lane 经验利差对标)
- Compares theoretical Wang spread against the empirical **Lane Financial** ILS market spread formula combining Expected Loss ($EL$) and Conditional Expected Loss ($CEL$).

### Step 4: Generate Local LM Studio ILS Memo & Warm SVG Report (本地 AI 简报与可视化)
```bash
git clone https://github.com/TurkeyKai/cat-bond-wang-transform-pricer.git
cd cat-bond-wang-transform-pricer
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m cat_bond --lm-studio --report docs/sample_catbond_report.html
open docs/sample_catbond_report.html
```

---

## Author | 作者

**Kai Teng (滕凯)** — Honours B.Sc. Specialist in Actuarial Science, University of Toronto · SOA Affiliate Member · [Portfolio](https://turkeykai.github.io)

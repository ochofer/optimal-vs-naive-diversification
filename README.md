# Optimal versus naive diversification: a replication, and the same question under an index mandate

The study asks DeMiguel, Garlappi and Uppal's question, whether optimising does better than a naive portfolio, in two places.

- **The replication.** DeMiguel, Garlappi and Uppal (2009) find that none of the optimising strategies they test is consistently better out of sample than naive 1/N, the strategy that holds every asset at the same weight, also referred to as the equal-weights portfolio, because the error in the estimated inputs costs more than optimising gains. The study replicates their comparison on Ken French's data and runs it on the 261 months since their sample.
- **Under an index mandate.** An index fund's mandate fixes most of the portfolio and needs no return forecast, so what the fund decides is where to put the weight the mandate moves away from the benchmark. The study compares an optimiser that places it with a covariance estimate with two naive portfolios that place it by a fixed formula: the naive industry tilt when Coal, Oil and Utilities are held at half their benchmark weight, and the factor-tilted index when a risk budget of tracking error is spent on four factors.

The results are on the [dashboard](https://www.carlohofer.com/optimal-vs-naive-diversification/dashboard/) and in the [note](note/optimal-vs-naive-diversification_note_2026-11.pdf). The project page is [carlohofer.com/projects/optimal-vs-naive-diversification](https://www.carlohofer.com/projects/optimal-vs-naive-diversification/). The optimised portfolios and the comparison of covariance estimators behind them are the companion study's, [risk-models-for-index-tracking](https://github.com/ochofer/risk-models-for-index-tracking).

## Findings

- **The replication.** On the paper's sample, July 1963 to November 2004, the replication matches the paper: 29 of the 30 Sharpe ratios tested are within 0.03 of the published values, and all 26 turnover figures of the strategies that trade are within 25 per cent. The one Sharpe ratio more than 0.03 away, minimum variance on the FF-4-factor dataset, is consistent with French having revised his size and book-to-market portfolios since the paper. In the 261 months since the paper's sample, to August 2026, no optimising strategy's Sharpe ratio exceeds 1/N's by a margin that is statistically significant at the 5 per cent level on the two-sided Jobson-Korkie test, on any of the four datasets.
- **Under the industry tilt alone.** On French's 49 industries from July 1979 to August 2026, with Coal, Oil and Utilities held at no more than half their benchmark weight, every other industry within 2 percentage points of its benchmark weight, and the optimised portfolios at one-way turnover of at most 2 per cent a month, the naive industry tilt realises 105.6 basis points a year of tracking error and the seven optimised portfolios 79.7 to 90.9: one for each of six covariance estimators, and one for a robust portfolio built from five of them. The naive industry tilt's tracking error is 14.7 to 25.9 basis points a year higher than each optimised portfolio's. Each difference is statistically significant at the 5 per cent level on the paired variance test of Ledoit and Wolf (2011), after Holm's correction for the seven comparisons made together, and the seven 95 per cent intervals have lower ends of 5.5 to 17.4 basis points a year.
- **Under the factor tilt.** With tobacco and weapons excluded as well, a beta of one, and a risk budget of 100 basis points a year of forecast tracking error spent on value, profitability, investment and momentum, the optimiser's forecast exposure per basis point of realised tracking error is 0.000824 to 0.000979, the exposure its own betas give, and the factor-tilted index's 0.000185, at a realised tracking error of 119.3 basis points a year, inside the optimised portfolios' 115.6 to 150.1. The optimiser's is 4.5 to 5.3 times the factor-tilted index's. Each difference is statistically significant at the 5 per cent level on a paired bootstrap that resamples blocks of 12 months, after Holm's correction for the seven comparisons, and each 95 per cent interval lies at least 0.00041 per basis point below zero. Measured on the returns, no difference in realised exposure per basis point is detected between the optimised portfolios and the factor-tilted index at the 5 per cent level on the same paired bootstrap after Holm's correction (factor-tilted index minus optimised portfolio -0.000022 to -0.000170, 95 per cent intervals within -0.000595 to +0.000219). The factor-tilted index's own realised exposure per basis point, 0.000351, is not statistically significant at that level on the same bootstrap (95 per cent interval -0.000081 to +0.000644).
- **The active returns.** Before costs the naive industry tilt's active return over the sample is +13.5 basis points a year and the optimised portfolios' +1.8 to +6.9; the factor-tilted index's is +16.4 and theirs +2.3 to +15.5. The study runs no test of these differences in active return. On the paired test of the information ratios, i.e., the active return divided by the tracking error, on the same 2,000 block bootstrap resamples, no difference between a naive portfolio and an optimised portfolio is detected at the 5 per cent level after Holm's correction, before costs or net of 50 or 100 basis points per unit of turnover (before costs, naive minus optimised, 0.05 to 0.11 under the industry tilt alone, 95 per cent intervals within -0.16 to +0.30, and 0.02 to 0.12 under the factor tilt, within -0.21 to +0.38). Net of 100 basis points under the industry tilt alone, four of the seven differences are statistically significant when each is tested on its own (p = 0.010 to 0.043) and none after Holm's correction (adjusted p = 0.070 to 0.237). Month by month, the naive industry tilt's active return is the weight removed from Coal, Oil and Utilities times the spread between the other industries' return and theirs; the spread's mean, +1.22 per cent a year with a standard deviation of 15.28 per cent, is not statistically significant at the 5 per cent level (t = 0.55, months taken as independent). The naive portfolios trade less: one-way turnover is 0.42 per cent a month against 0.81 to 1.50 under the industry tilt alone, and 0.77 against 1.78 to 2.00 under the factor tilt.

## The note and the dashboard

The note is a PDF with its HTML source beside it in `note/`, built by `note/build_note.py` from `note/template.html` and the committed tables. The dashboard, `dashboard/index.html`, built by `dashboard/build_dashboard.py`, shows the results in five views, *Summary*, *Replication*, *Tracking error*, *Factor exposure* and *Method*. The last lists the committed tables each exhibit is drawn from.

## How to run

Notebooks 01 to 07 run from a blank Google Colab runtime: upload one and run all cells. It writes the code it needs into `src/bp/` and downloads French's files when it runs, so nothing from his library is stored here. Notebooks 08 and 09 also read the code and the tables copied from the companion study, so they run from the root of a checkout. From a checkout, run `pip install -r requirements.txt`, then `python3 -m pytest tests`, then the notebooks in order. `build_notebooks.py` writes the notebooks from their text and the modules in `src/bp/`, and they are committed without outputs.

Each notebook writes its tables to `outputs/`, with a record of each file's download date, hash and CRSP vintage. The tables the note and the dashboard cite are committed in `results/202608/`, computed on the files French built from the CRSP database of August 2026. The figures of notebooks 04, 05 and 06 are not in committed tables and come from rerunning those notebooks. To rebuild the note and the dashboard, run `python3 note/build_note.py` and `python3 dashboard/build_dashboard.py` from the repository root. The note's PDF also needs Playwright with Chromium and pypdf, and `--no-pdf` builds its HTML alone. The dashboard's build stops unless each table it reads is the file at the current commit. French revises his files, so a run on a later vintage reproduces the comparisons and not every digit.

## What is fixed in advance

The tolerances of the replication, the sample boundaries and every setting of the two comparisons are in `src/bp/constants.py`, each with its source. The tolerances were fixed before the code ran, except the limit on which Sharpe ratios are tested. The paper's published figures are in `src/bp/dgu_published.py`. Notebooks 01 to 07 open with the expectations they test, written before their code ran. Notebooks 08 and 09 report their comparisons as results.

## The notebooks

One idea per notebook, run in order: the replication in 01 to 07, and the comparisons under the mandate in 08 and 09.

| Notebook | What it does |
|---|---|
| 01 `french_loader` | Loads French's monthly and daily files, records their vintage, and checks the counts the paper's Table 2 implies |
| 02 `1N_vs_mean_variance` | Runs 1/N and sample mean-variance through the backtest, beside the paper's Tables 3 to 5 |
| 03 `shrinkage_and_constraints` | Adds Bayes-Stein, minimum variance and the constrained strategies, and compares all nine with the paper: 29 of the 30 Sharpe ratios tested within 0.03 of the published values, and all 26 turnover figures of the strategies that trade within 25 per cent |
| 04 `critical_window_and_simulation` | Reproduces the paper's Proposition 1 (all 13 values) and its simulation (77 of 81 Sharpe ratios within 0.03) |
| 05 `fat_tails` | Reruns the simulation with fat-tailed returns: no change in the estimated strategies' mean Sharpe ratio is detected against the simulation's sampling error (-0.002 at 5 degrees of freedom, +0.002 at 10); the largest single fall, 0.015, is larger than two standard errors of a difference |
| 06 `volatility_clustering` | Reruns the simulation with volatility that clusters over time: no change in the estimated strategies' mean Sharpe ratio is detected against the simulation's sampling error (mean change +0.0015); the largest single fall, 0.016, is larger than two standard errors of a difference |
| 07 `extended_sample` | Runs the nine strategies on every month to August 2026 and compares the 261 months since the paper with its period |
| 08 `naive_tilt` | Runs the naive industry tilt month by month, 1979 to 2026, and compares its realised tracking error, turnover, returns and factor exposures with the seven optimised portfolios under the industry tilt alone |
| 09 `tilted_index` | Runs the factor-tilted index month by month and compares its forecast and realised factor exposure per basis point of tracking error, turnover, returns and attribution with the seven optimised portfolios under the factor tilt |

## Terms

- **Strategy**: one of the ways of setting a portfolio's weights that DeMiguel, Garlappi and Uppal (2009) compare, e.g., 1/N or minimum variance.
- **1/N**: the strategy that holds every asset at the same weight and rebalances to it each month, also referred to as the equal-weights portfolio.
- **Optimising strategy**: a strategy that estimates its inputs, e.g., minimum variance.
- **Sharpe ratio**: the mean monthly excess return divided by its standard deviation.
- **Tracking error**: the standard deviation of the monthly difference between the portfolio's return and the benchmark's, times the square root of 12. It is forecast before the month and realised after it.
- **Active return**: the portfolio's return minus the benchmark's.
- **Mandate**: the rules the portfolio obeys, set out under Findings.
- **Industry tilt**: holding Coal, Oil and Utilities at no more than half their benchmark weight.
- **Industry tilt alone**: the first setting, in which the mandate holds the industry tilt without the two rules the factor tilt adds.
- **Optimiser**: the routine that chooses the portfolio's weights each month from a covariance estimate, within the mandate's rules.
- **Optimised portfolio**: the portfolio an optimiser holds month by month, under the industry tilt alone or under the factor tilt, with one of six covariance estimators or as a robust portfolio built from five of them.
- **Forecast exposure**: the sum of the portfolio's active exposures to value, profitability, investment and momentum as the optimiser computes it: the sum over industries of the active weights times each industry's betas to the four factors, from the three years before the month.
- **Risk budget**: the largest forecast tracking error the optimiser may take while it makes the forecast exposure as large as it can.
- **Factor tilt**: the second setting, in which the mandate also excludes tobacco and weapons and holds the portfolio's beta at one, and the optimiser makes the forecast exposure as large as it can within the risk budget.
- **Realised exposure**: the sum of the slopes on the four factors when the portfolio's monthly active returns are regressed on the six factors' monthly returns.
- **Residual**: the part of the active return the six factors do not explain.
- **Naive industry tilt**: the benchmark with Coal, Oil and Utilities held at half their benchmark weight and the removed weight spread over the other 46 industries in proportion to their benchmark weights, rebalanced to that target every month, with no risk model.
- **Factor-tilted index**: the benchmark under the industry tilt and the exclusions of the factor tilt, with each of the other 44 industries' weights changed by a percentage proportional to the distance of its factor score from their weighted average score, as far as the bound of 2 percentage points on each active weight and a floor of zero allow, rebalanced every month, with no risk model.
- **The two naive portfolios**: the naive industry tilt and the factor-tilted index together.

The note opens with the full list of the terms it uses.

## Layout

```
build_notebooks.py      writes notebooks/ from their text and the modules in src/bp/
src/bp/                 the code: French's files, the datasets, the nine strategies, the backtest, the simulations,
                        and the two naive portfolios
src/bp/source/          the code of the optimised portfolios, copied unchanged from the companion study
notebooks/              one idea per notebook, run in order, committed without outputs
results/202608/         the tables the note and the dashboard cite, with the record of French's files and the solver
results/202608/source/  the optimised portfolios' tables, copied unchanged from the companion study
note/                   the note, as PDF and HTML, its template and its build script
dashboard/              the dashboard, its template and its build script
tests/                  known-answer tests that run without a network connection
outputs/                written when the notebooks run, and not committed
index.html, .nojekyll   the GitHub Pages site, which opens the dashboard
LICENSE                 the MIT licence
```

## Other projects

**Which risk model for an index mandate? Covariance estimators and tracking error on 49 US industries.** Runs a long-only index-tracking mandate on Ken French's 49 US industries from 1979 to 2026 with six covariance estimators. The factor and principal-component models realise 7 to 9 basis points a year more tracking error than the sample covariance's 84.7, each difference statistically significant at the 5 per cent level on the paired variance test of Ledoit and Wolf (2011) after Holm's correction. On minimum-variance portfolios, by which Dom, Howard, Jansen and Lohre (2025) judge estimators, the same two models realise 0.95 to 1.58 percentage points a year more volatility than the sample covariance when weights may be negative, each difference statistically significant at that level on the same test after Holm's correction, and no difference from it is detected when weights may not be negative. [Page](https://www.carlohofer.com/projects/risk-models-for-index-tracking/), [dashboard](https://www.carlohofer.com/risk-models-for-index-tracking/dashboard/), [note](https://www.carlohofer.com/risk-models-for-index-tracking/note/risk-models-for-index-tracking_note_2026-11.pdf), [code](https://github.com/ochofer/risk-models-for-index-tracking)

**Climate risk as an equity signal.** An ownership graph linking 328 ownership entities in the US and developed Europe, 302 of them listed companies with a price series, to 5,115 asset holdings, built from Global Energy Monitor's free tracker. Of 19 restatement changes between two releases, drawn at random and checked by hand, 12 had no corporate event behind them. [Page](https://www.carlohofer.com/projects/climate-risk-equity-signal/), [note](https://github.com/ochofer/paper1-hazard-exposure-data/releases/latest/download/what-a-vintage-difference-measures.pdf), [code](https://github.com/ochofer/paper1-hazard-exposure-data)

**Volatility-managed portfolios: a replication, the real-time critique, and the months after the sample.** Volatility estimation and position sizing on Ken French's six equity factors, replicating Moreira and Muir (2017) and the real-time critique of Cederburg, O'Doherty, Wang and Yan (2020). A volatility-managed factor is the factor scaled each month by the inverse of last month's realised variance. Its Sharpe ratio differs from the original factor's by a margin that is statistically significant at the 5 per cent level on the bootstrap of Ledoit and Wolf (2008) for momentum alone, tested on its own, where it is higher, and for no factor after Holm's correction for the six tests. In the 136 months after Moreira and Muir's sample no difference is detected for any factor, and for the six volatility-managed factors the confidence intervals do not rule out the differences found on their sample. [Page](https://www.carlohofer.com/projects/volatility-managed-portfolios/), [dashboard](https://www.carlohofer.com/volatility-managed-portfolios/dashboard/), [note](https://www.carlohofer.com/volatility-managed-portfolios/note/volatility-managed-portfolios_note_2026-11.pdf), [code](https://github.com/ochofer/volatility-managed-portfolios)

**S&P 500 index tracking and performance attribution: a point-in-time benchmark, a long-only mandate, and its active return by sector.** Rebuilds the S&P 500 month by month from the list of members kept by the Center for Research in Security Prices (CRSP), at a tracking error of 11.5 basis points a year from 1926 to 2024 against CRSP's own return of the same list, and runs a long-only index-tracking mandate on it from 1999 to 2024, with its active return attributed by sector. Under the four covariance estimators the mandate realises 78.9 to 83.6 basis points a year of tracking error, and each estimator's forecast understates it by a margin that is statistically significant at the 5 per cent level on a circular block bootstrap of the months: the realised active return is 48 to 85 per cent more volatile than forecast. Index changes require 11.4 per cent of the turnover under the Ledoit-Wolf estimator. [Page](https://www.carlohofer.com/projects/stock-level-tracking/), [dashboard](https://www.carlohofer.com/stock-level-tracking/dashboard/), [note](https://www.carlohofer.com/stock-level-tracking/note/stock-level-tracking_note_2026-11.pdf), [code](https://github.com/ochofer/stock-level-tracking)

**Return prediction: machine learning on the S&P 500's members, corrected for overfitting.** Forecasts of each S&P 500 member's return over the next month from twelve characteristics built from CRSP and Compustat, by six models from least squares to a neural network, out of sample from 2006 to 2024. The study follows the method of Gu, Kelly and Xiu (2020), reduced to the index's members, and corrects the highest Sharpe ratio among the portfolios built from these forecasts for overfitting, that is, for having tried many versions and kept the one with the highest. In build: its findings are stated when the study is complete. [Page](https://www.carlohofer.com/projects/ml-return-prediction-backtest-overfitting/), [code](https://github.com/ochofer/ml-return-prediction-backtest-overfitting)

**Rules-based portfolio.** Runs a real-money portfolio under rules published before the first trade, with every later change dated in the repository: two UCITS ETFs at 70/30, a monthly cycle with each rule checked before the trades, and a public dashboard with the look-through of both ETFs and the estimated risk. [Page](https://www.carlohofer.com/projects/rules-based-portfolio/), [dashboard](https://www.carlohofer.com/rules-based-portfolio/), [guide](https://www.carlohofer.com/rules-based-portfolio/guide/guide.pdf), [code](https://github.com/ochofer/rules-based-portfolio)

The code, the notebooks and the text are released under the MIT licence (`LICENSE`). French's data are his and are downloaded from his library at run time.

Carlo Hofer, 2026.

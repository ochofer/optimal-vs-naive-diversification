"""
Builds the notebooks in notebooks/ from this file and from the modules in src/bp/.

A .ipynb is JSON with outputs and execution counts stored beside the code, so a
hand-edited notebook cannot be reviewed as a diff. The notebooks here are build
artefacts: this script is the source of truth for the prose, and src/bp/ is the
source of truth for the code. Each notebook writes the modules it needs into
src/bp/ with %%writefile cells, so it runs standalone in Colab from a blank
runtime, and the same modules run from the repository checkout. Notebooks 08 and
09 also read the modules and tables copied from risk-models-for-index-tracking
into src/bp/source/ and results/202608/source/, so they run from the root of a
checkout of this repository.

Run:  python3 build_notebooks.py
Notebooks are written without outputs. Never commit a notebook with outputs.

Carlo Hofer, 2026.
"""
from __future__ import annotations

import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent
SRC = ROOT / "src" / "bp"
OUT = ROOT / "notebooks"


def _lines(src: str) -> list[str]:
    """Split text into the list-of-strings form a .ipynb expects (each line keeps its newline)."""
    parts = src.split("\n")
    return [p + "\n" for p in parts[:-1]] + ([parts[-1]] if parts[-1] else [])


def md(text: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": _lines(text.strip("\n"))}


def code(text: str) -> dict:
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
            "source": _lines(text.strip("\n"))}


def writefile(relpath: str) -> dict:
    """A cell that writes one module from src/bp/ so the notebook runs from a blank runtime."""
    body = (SRC / relpath).read_text()
    return code(f"%%writefile src/bp/{relpath}\n{body}")


def writefile_path(relpath: str) -> dict:
    """A cell that writes one small record file from the repository, so the notebook can read it in Colab."""
    body = (ROOT / relpath).read_text()
    return code(f"%%writefile {relpath}\n{body}")


def notebook(cells: list[dict]) -> dict:
    return {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python"},
        },
        "nbformat": 4,
        "nbformat_minor": 4,
    }


def write(name: str, cells: list[dict]) -> pathlib.Path:
    OUT.mkdir(exist_ok=True)
    path = OUT / name
    path.write_text(json.dumps(notebook(cells), indent=1, ensure_ascii=False) + "\n")
    return path


# ---------------------------------------------------------------------------
# 01: the French data loader
# ---------------------------------------------------------------------------

NB01 = [
    md("""
# 01. The data: Ken French's library, downloaded and counted

**Terms used in this notebook.**

| Term | Meaning |
|---|---|
| Vintage | the version of Ken French's files on the download date, named by the release of the CRSP database they were built from (202607 is the July 2026 release) |
| Provenance | the record of what was downloaded, when, with its checksum and vintage |
| Factor | a return series that moves many assets at once, for example the return of the whole market; the Fama-French factors SMB and HML are the returns of small firms over large ones and of cheap firms over expensive ones |
| Market capitalisation | the number of a firm's shares times their price, the firm's size in money |
| Value-weighted return | the return of a group of firms in which each firm counts in proportion to its market capitalisation at the start of the month |
| Risk-free rate | the return on a one-month US Treasury bill, the closest thing to a return with no risk |
| Excess return | a return minus the risk-free rate over the same month |
| Rolling estimation window | the M months of past returns a strategy sees when it forms its weights, 120 here, moved forward one month at a time |
| Backtesting | moving the rolling estimation window forward one month at a time, forming the weights, and recording the return of the month after the window; one such run is a backtest |
| Out-of-sample | measured on months the strategy had not seen when it formed its weights |
| In-sample | measured on the same months that were used to form the weights |
| Sharpe ratio | the average monthly return above the risk-free rate, divided by the standard deviation of that return; the reward earned per unit of risk taken |
| Turnover | the fraction of the portfolio bought and sold at a rebalance, summed over the assets |
| Tolerance | the accepted range within which a computed number counts as matching the published one, 0.03 for a Sharpe ratio and 25% for turnover |
| Gated | said of a cell the tolerance applies to |
| Verdict | pass or MISS for a gated cell |

**What this notebook does.** It downloads the ten Ken French files this project uses (six monthly files for the replication, four daily files for the comparisons under the index mandate in notebooks 08 and 09), records what it downloaded (date, URL, SHA-256 of the zip, and the CRSP vintage French prints at the top of each file), parses each file into monthly tables, and counts what is in them against what DeMiguel, Garlappi and Uppal (2009) say they used.

**Why it comes first.** Every number in the project is computed from these files, and French revises history: a return from 1985 can differ between the file served today and the one served last year. A replication that misses a published number by 0.01 has to be able to say whether the code or the vintage moved. The provenance record written here makes that possible, and it is attached to every later output.

**What I expect to see, and where it comes from.**

- The three portfolio files (10 industries, 49 industries, 25 size-and-value portfolios) and the three-factor file run monthly from 1926-07. On the vintage read on 10 September 2026 (CRSP 202607) that is 1,201 rows to 2026-07; a later vintage adds one row per month. The five-factor file starts in 1963-07 (757 rows on that vintage) and the momentum factor in 1927-01.
- DGU's sample is 1963-07 to 2004-11 (their Table 2), which is **497 months**. With their 120-month rolling estimation window the out-of-sample period is 1973-07 to 2004-11, **377 months**. Both counts are asserted below.
- Their four French-sourced datasets have N = 11, 3, 21 and 24 assets (Table 2). The 21 and 24 come from 20 of the 25 size-and-value portfolios: DGU drop the five largest-size portfolios (their footnote 24), because the market, SMB and HML are almost a linear combination of all 25.
- In French's 49-industry file nine industries have gaps coded -99.99 in the early decades. All 49 are populated from **1969-07**; the sample of notebooks 08 and 09 starts there.
- The four daily files (49 industries, three factors and momentum from 1926, five factors from 1963-07) are downloaded and recorded here and first used in notebooks 08 and 09, which build three-year windows of daily returns from them.
- One number that is already a replication check: DGU's Table 3 reports the Sharpe ratio of the value-weighted market, "vw", as 0.1138 in every French-sourced column. That is the monthly Sharpe ratio of French's Mkt-RF over the out-of-sample window. The same calculation on today's vintage is printed beside it. The two differ because the vintages differ, and the size of the difference shows how much revision the sample has absorbed since 2009.
"""),
    md("""
## The constants file

Every tolerance, gate, sample boundary and design parameter the project uses lives in one module, `src/bp/constants.py`, with the source of each number beside it. The notebooks read these names and never introduce numbers of their own. The cell below writes that module into the runtime so this notebook runs from scratch; in the repository the file is the same text.
"""),
    code("""
import os
os.makedirs("src/bp", exist_ok=True)
open("src/bp/__init__.py", "w").close()
"""),
    writefile("constants.py"),
    md("""
## The loader

A French CSV holds between two and ten blocks, each announced by a title line, then a header row that starts with a comma, then rows that start with a date (six digits for months, four for years). Returns are in percent and missing values are coded -99.99 or -999. The loader splits the file into blocks, indexes each by a monthly `Period`, converts percent to decimal once, replaces the missing codes with NaN, and records provenance for the zip it read.
"""),
    writefile("french_loader.py"),
    md("""
## Download and record

Ten files. The table shows what was fetched and the vintage line French prints at the top of each. The record is written to `outputs/provenance_french.json`, which later notebooks read so that every output can name the vintage it was computed on.
"""),
    code("""
import sys
sys.path.insert(0, "src")
import pandas as pd
import numpy as np
from bp import constants as C
from bp import french_loader as fl

pd.set_option("display.width", 160)
pd.set_option("display.max_colwidth", 70)

records = [fl.download(key) for key in C.FRENCH_FILES]
path = fl.write_provenance(records)
prov = pd.DataFrame(records)[["key", "filename", "zip_bytes", "zip_sha256", "download_time_local", "vintage_line"]]
prov["zip_sha256"] = prov["zip_sha256"].str[:16] + "..."
print("provenance written to", path)
prov
"""),
    md("""
## What is in each file

One row per block. The first block of each portfolio file is the value-weighted monthly return, which is the one the project uses; the 49-industry file also carries the number of firms and the average firm size per industry per month, which is how the cap weights of the industries are derived in notebook 08.
"""),
    code("""
summaries = pd.concat([fl.block_summary(key) for key in C.FRENCH_FILES], ignore_index=True)
summaries
"""),
    md("""
## Count first

Each check below is an assertion. If a later vintage moves a count, the cell fails and names the count. A silent change in the sample would be worse than a stopped notebook.
"""),
    code("""
f3  = fl.load_monthly("factors3", 0)
f5  = fl.load_monthly("factors5", 0)
mom = fl.load_monthly("momentum", 0)
i10 = fl.load_monthly("ind10", 0)
i49 = fl.load_monthly("ind49", 0)
p25 = fl.load_monthly("size_bm25", 0)

# 1. The DGU sample window: 497 months, 377 of them out of sample.
window = slice(pd.Period(C.DGU_SAMPLE_START, "M"), pd.Period(C.DGU_SAMPLE_END, "M"))
T = len(f3.loc[window])
assert T == C.DGU_EXPECTED_T, f"DGU window holds {T} months, expected {C.DGU_EXPECTED_T}"
assert T - C.DGU_ESTIMATION_WINDOW == C.DGU_EXPECTED_OOS
print(f"DGU sample {C.DGU_SAMPLE_START} to {C.DGU_SAMPLE_END}: T = {T} months, out of sample = {T - C.DGU_ESTIMATION_WINDOW}")

# 2. No missing values inside the DGU window, in any file the replication uses.
for name, frame in [("ind10", i10), ("size_bm25", p25), ("factors3", f3), ("momentum", mom)]:
    n_missing = int(frame.loc[window].isna().sum().sum())
    assert n_missing == 0, f"{name} has {n_missing} missing values inside the DGU window"
    assert len(frame.loc[window]) == T, f"{name} has {len(frame.loc[window])} rows in the DGU window"
print("no missing values in the DGU window in ind10, size_bm25, factors3, momentum")

# 3. The 20 of 25: drop the five largest-size portfolios (DGU footnote 24).
big = [c for c in p25.columns if c.startswith("BIG") or c.startswith("ME5")]
assert len(big) == 5, big
p20 = p25.drop(columns=big)
assert p20.shape[1] == 20
print("dropped from the 25:", big)

# 4. Asset counts per DGU dataset, against Table 2.
counts = {
    "Industry":    i10.shape[1] + 1,
    "MKT/SMB/HML": 3,
    "FF-1-factor": p20.shape[1] + 1,
    "FF-4-factor": p20.shape[1] + 4,
}
for name, n in counts.items():
    assert n == C.DGU_DATASETS[name]["N"], (name, n)
print("N per dataset:", counts)

# 5. The 49 industries: which have gaps, and from when all 49 are populated.
gaps = i49.isna().sum()
gaps = gaps[gaps > 0]
first_full = i49.dropna(how="any").index[0]
assert str(first_full) == C.EXT_SAMPLE_START, f"all 49 industries populated from {first_full}, constants say {C.EXT_SAMPLE_START}"
assert not i49.loc[first_full:].isna().any().any()
print("industries with early gaps (months missing):", gaps.to_dict())
print("all 49 industries populated from", first_full, "to", i49.index[-1], "=", len(i49.loc[first_full:]), "months")

# 6. Tilt industries exist under the names the constants use.
assert all(t in i49.columns for t in C.TILT_INDUSTRIES), C.TILT_INDUSTRIES
print("tilt industries present:", C.TILT_INDUSTRIES)
"""),
    md("""
## One replication number, before any strategy exists

DGU's "vw" row is the value-weighted market held without trading. Its Sharpe ratio is the mean of monthly Mkt-RF divided by its standard deviation over the out-of-sample months. DGU report 0.1138. The cell prints the same quantity on today's vintage, and for reference on the full 497-month window as well.
"""),
    code("""
oos = slice(pd.Period(C.DGU_SAMPLE_START, "M") + C.DGU_ESTIMATION_WINDOW, pd.Period(C.DGU_SAMPLE_END, "M"))
mkt_oos = f3.loc[oos, "Mkt-RF"]
mkt_full = f3.loc[window, "Mkt-RF"]
sr_oos = mkt_oos.mean() / mkt_oos.std(ddof=1)
sr_full = mkt_full.mean() / mkt_full.std(ddof=1)
print(f"out-of-sample window {oos.start} to {oos.stop}: {len(mkt_oos)} months")
print(f"Sharpe ratio of Mkt-RF, out of sample : {sr_oos:.4f}   (DGU Table 3, vw: 0.1138)")
print(f"Sharpe ratio of Mkt-RF, full DGU window: {sr_full:.4f}")
print(f"difference to the published 0.1138: {sr_oos - 0.1138:+.4f}  (band for the rules' Sharpe ratios: {C.BAND_SHARPE_ABS})")
"""),
    md("""
## What this notebook established, and what could be wrong

The ten files parse, the DGU window holds 497 months with no gaps, the asset counts match Table 2, and all 49 industries are populated from 1969-07. The market Sharpe ratio on today's vintage sits within 0.0025 of the 0.1138 DGU printed, which is the size of revision to expect on the strategy rows too.

Three things this does not settle. French's risk-free rate is the one-month Treasury bill; DGU describe theirs as the 90-day bill taken from French's site, and French's site only carries the one-month series, so the study uses that. The vintage line names the CRSP cut French built the file from and nothing else; two files with the same vintage line can still differ if French changed a method. And the checks above count rows and columns; they do not verify a single return value, which only the replication itself can do.
"""),
]


# ---------------------------------------------------------------------------
# 02: 1/N against sample-based mean-variance
# ---------------------------------------------------------------------------

NB02 = [
    md("""
# 02. 1/N against sample-based mean-variance: the rolling out-of-sample test

**Terms used in this notebook.**

| Term | Meaning |
|---|---|
| Risk-free rate | the return on a one-month US Treasury bill, the closest thing to a return with no risk |
| Excess return | a return minus the risk-free rate over the same month |
| Sharpe ratio | the average monthly excess return divided by the standard deviation of the excess return; the reward earned per unit of risk taken |
| Certainty-equivalent return (CEQ) | the average return minus half the variance (times a risk aversion of one); the sure monthly return an investor would accept in place of the risky one |
| Turnover | the fraction of the portfolio bought and sold at a rebalance, summed over the assets; a turnover of 0.02 means that 2% of the portfolio changes hands in the month |
| Rolling estimation window | the M months of past returns a strategy sees when it forms its weights, 120 here, moved forward one month at a time |
| Backtesting | moving the rolling estimation window forward one month at a time, forming the weights, and recording the return of the month after the window; one such run is a backtest |
| Out-of-sample | measured on months the strategy had not seen when it formed its weights |
| In-sample | measured on the same months that were used to form the weights |
| Estimation error | the difference between a mean or covariance estimated from a window and its true value |
| Tolerance | the accepted range within which a computed number counts as matching the published one, 0.03 for a Sharpe ratio and 25% for turnover |
| Gated | said of a cell the tolerance applies to |
| Verdict | pass or MISS for a gated cell |
| Robustness test | adding small random noise to every return and rerunning a strategy fifty times, to see how far its result can move on a slightly different version of the data |
| Basis point | one hundredth of a percentage point, so 10 basis points is 0.1% |
| Vintage | the version of Ken French's files on the download date, named by the release of the CRSP database they were built from (202607 is the July 2026 release) |
| Provenance | the record of what was downloaded, when, with its checksum and vintage |
| Factor | a return series that moves many assets at once, for example the return of the whole market; the Fama-French factors SMB and HML are the returns of small firms over large ones and of cheap firms over expensive ones |
| Market capitalisation | the number of a firm's shares times their price, the firm's size in money |
| Value-weighted return | the return of a group of firms in which each firm counts in proportion to its market capitalisation at the start of the month |
| Upper bound | the Sharpe ratio a mean-variance investor would earn with no estimation error, from a strategy estimated on the whole sample and judged on the same sample |
| Simulated history | the 24,000 months of returns the simulation produces |
| Seed | the number that fixes the random numbers a simulation uses; the same seed gives the same random numbers |
| Draw | one simulated history, produced from one seed |
| Standard error | the uncertainty of an estimate; for an average over M months it is the standard deviation of the months divided by the square root of M |
| P-value | the probability of a difference at least as large as the one observed if the two strategies were equally good; below 0.05 the difference is unlikely to be chance |
| Jobson-Korkie | the standard test of whether two Sharpe ratios measured on the same months differ; its result is reported as a p-value |
| Delta method | a standard way to obtain a standard error for a quantity built from means and variances, used for the CEQ |
| Covariance matrix | the table of all variances and covariances of a set of assets; the covariance of two assets says how they move together, positive when both tend to be above their averages in the same months |
| Near-singular | said of a covariance matrix in which one asset's return is almost a combination of the others', so that the matrix carries almost no information about the difference between them; inverting it then divides by a number close to zero |

**What this notebook does.** It builds the four DGU datasets from French's files, runs the 1/N strategy and the sample-based mean-variance strategy through DGU's rolling 120-month window, and puts the out-of-sample Sharpe ratio, certainty-equivalent return and turnover beside Tables 3, 4 and 5 of the paper, with the verdict of the tolerance written down before the run.

**Why it comes second.** These two strategies are the paper's two extremes. 1/N estimates nothing. Sample-based mean-variance estimates everything, a mean and a covariance for every asset, and plugs the estimates into Markowitz's formula as if they were true. Every other strategy in the paper is an attempt to move the second toward the first, so this pair has to be right before any of them is worth running.

**The method.** At the end of each month t, from t = 120 onward, the strategy sees the previous 120 months of excess returns, forms its weights, and holds them through month t + 1. Over 497 months that is 377 out-of-sample returns per strategy and dataset (DGU section 2). The Sharpe ratio is the mean of those 377 returns over their standard deviation, equation (12); the CEQ return is the mean less half the variance, equation (14) with gamma = 1; turnover is the average absolute trade needed each month to move from the weights the last month's returns drifted the portfolio to and the new target, equation (15). The mean-variance weights are Sigma^-1 mu, equation (3), scaled so that they sum to one in absolute value, equation (1). The 1/N weights are 1/N.

**What I expect to see, and where it comes from.** From Table 3, monthly Sharpe ratios for 1/N of 0.1353, 0.2240, 0.1623 and 0.1753 on Industry, MKT/SMB/HML, FF-1-factor and FF-4-factor; for mean-variance out of sample 0.0679, 0.2186, 0.0128 and 0.1841; for mean-variance in sample, the upper bound estimation error costs, 0.2124, 0.2851, 0.5098 and 0.5364. From Table 5, 1/N turns over 2.2%, 2.4%, 1.6% and 2.0% of the portfolio a month, and mean-variance 606,594, 2.83, 10,466 and 3,553 times that. The tolerance written down before the run: an out-of-sample Sharpe ratio within 0.03 of the published one passes, and turnover within 25% where the published relative turnover is below 100; above that the number is reported and not gated. The value-weighted market, "vw", is run too, as the data check from notebook 01.

**Which rows the Sharpe tolerance applies to.** The Sharpe tolerance applies to the same rows as the turnover tolerance: strategies whose published relative turnover is below 100. The robustness test at the end of this notebook shows why. The unconstrained mean-variance strategy on the Industry, FF-1-factor and FF-4-factor datasets is above that level and is reported with the range that noise produces, with no verdict; the in-sample row carries no verdict either, because the tolerance is written for out-of-sample ratios. The level is the paper's own number, and it is in `src/bp/constants.py` as `BAND_SHARPE_APPLIES_BELOW_RELATIVE`.
"""),
    md("""
## Modules

The first four cells are the infrastructure from notebook 01 (the constants, the loader, DGU's published tables, and the dataset builder), unchanged. The three after them are the substance of this notebook: the strategies, the backtest, and the comparison against the paper.
"""),
    code("""
import os
os.makedirs("src/bp", exist_ok=True)
open("src/bp/__init__.py", "w").close()
"""),
    writefile("constants.py"),
    writefile("french_loader.py"),
    writefile("dgu_published.py"),
    writefile("datasets.py"),
    md("""
### The strategies

`ew` is 1/N. `mv` is Sigma^-1 mu on the window's sample moments, normalised. `min` and `vw` are here because they are one line each; `min` is used in notebook 03 and `vw` is the market check. The risk aversion gamma does not appear because it cancels in the normalisation for every unconstrained strategy.
"""),
    writefile("rules.py"),
    md("""
### The backtest

`rolling` walks the window forward one month at a time and records, for each out-of-sample month, the return earned, the target weights, the weights the month's returns drifted the previous portfolio to, and the trade between the two. The measures follow DGU's equations; the two p-values are the Jobson-Korkie test for Sharpe ratios and the delta-method test for CEQ returns (a standard way to obtain a standard error for a quantity built from means and variances), both against 1/N.
"""),
    writefile("backtest.py"),
    md("""
### The comparison

Replicated beside published, one row per strategy and dataset, with the verdict of the tolerance where one applies.
"""),
    writefile("compare.py"),
    md("""
## Build the datasets

Each is monthly excess returns over French's one-month Treasury bill, 1963-07 to 2004-11, with the factor portfolios as the last columns. The 20 size-and-value portfolios are the 25 less the five with the largest firms, DGU footnote 24.
"""),
    code("""
import sys
sys.path.insert(0, "src")
import numpy as np
import pandas as pd
from bp import constants as C
from bp import datasets as D
from bp import rules as S
from bp import backtest as B
from bp import compare as CMP
from bp import dgu_published as P

pd.set_option("display.width", 160)
pd.set_option("display.float_format", lambda v: f"{v:,.4f}")

data = D.build_all()
for name, R in data.items():
    assert R.shape == (C.DGU_EXPECTED_T, C.DGU_DATASETS[name]["N"]), (name, R.shape)
    print(f"{name:12s} {R.shape[0]} months x {R.shape[1]} assets, {R.index[0]} to {R.index[-1]}, columns end with {list(R.columns[-2:])}")
"""),
    md("""
## Run the two strategies, and the market

377 out-of-sample months per strategy and dataset. The in-sample mean-variance Sharpe ratio, estimated once on all 497 months, is computed beside them: it is the upper bound, the Sharpe ratio a mean-variance investor would earn with no estimation error.
"""),
    code("""
results, in_sample, runs = {}, {}, {}
for name, R in data.items():
    mkt = list(R.columns).index("Mkt-RF")
    rules = {"ew": S.ew, "mv": S.mv, "vw": S.vw(mkt)}
    bts = {k: B.rolling(R, f, name=k) for k, f in rules.items()}
    assert all(len(bt.oos) == C.DGU_EXPECTED_OOS for bt in bts.values())
    runs[name] = bts
    results[name] = B.evaluate(bts)
    in_sample[name] = S.in_sample_sharpe(R.to_numpy())
    print(f"{name:12s} done: {len(bts['ew'].oos)} out-of-sample months, {bts['ew'].oos.index[0]} to {bts['ew'].oos.index[-1]}")
"""),
    md("""
## Table 3: Sharpe ratios
"""),
    code("""
sharpe_cmp = CMP.sharpe_table(results, in_sample)
sharpe_cmp
"""),
    md("""
## Table 4: certainty-equivalent returns

No tolerance applies to the CEQ; the rows are reported beside the published ones. For the mean-variance strategy the CEQ is dominated by the variance term, and the variance is dominated by the months with extreme weights (the next table shows the five largest), so its value is a statement about those months.
"""),
    code("""
CMP.ceq_table(results)
"""),
    md("""
## Table 5: turnover and return-loss

1/N's turnover is its absolute monthly figure; the other rows are relative to 1/N. Return-loss is the extra monthly return a strategy would need for its Sharpe ratio net of a 50 basis point cost to equal 1/N's, equation (17).
"""),
    code("""
CMP.turnover_table(results)
"""),
    code("""
CMP.return_loss_table(results)
"""),
    md("""
## Where the mean-variance strategy goes wrong, month by month

The five out-of-sample months with the largest absolute mean-variance return on the Industry dataset, with the sum of absolute weights the strategy held going into each. A sum of absolute weights of 50 means the strategy was 2,500% long and 2,400% short in some combination of eleven industry portfolios, on the strength of ten years of monthly data.
"""),
    code("""
mv_ind = runs["Industry"]["mv"]
worst = mv_ind.oos.abs().sort_values(ascending=False).head(5).index
pd.DataFrame({
    "mv return": mv_ind.oos.loc[worst],
    "sum |weights|": mv_ind.weights.loc[worst].abs().sum(axis=1),
    "1/N return": runs["Industry"]["ew"].oos.loc[worst],
})
"""),
    md("""
## The robustness test on the mean-variance row

This test separates a miss caused by the code from a miss caused by the data. Add Gaussian noise to every return, at one basis point and at ten (a tenth of a percent, small against monthly standard deviations of four to six percent and below the size of many revisions French makes to a published month), and rerun the strategy fifty times at each level with a fixed seed. If the published number sits inside the range the noise produces, no code can replicate the row to a tighter tolerance on any vintage. The known-answer test in `tests/test_rules_backtest.py`, which recovers the tangency weights from simulated data, shows that the code is right. This cell measures how far the data can move the number. About two minutes.
"""),
    code("""
rng = np.random.default_rng(C.SIM_SEED)
rows = []
for name, R in data.items():
    j = CMP.DATASETS.index(name)
    row = {"dataset": name, "mv OOS": results[name].loc["mv", "sharpe"], "OOS published": P.SHARPE["mv"][0][j],
           "in-sample": in_sample[name], "in-sample published": P.SHARPE["mv (in sample)"][0][j]}
    for bp in (1, 10):
        oos, ins = [], []
        for _ in range(50):
            Rp = R + rng.normal(0.0, bp * 1e-4, size=R.shape)
            oos.append(B.sharpe(B.rolling(Rp, S.mv).oos))
            ins.append(S.in_sample_sharpe(Rp.to_numpy()))
        row[f"OOS min {bp}bp"], row[f"OOS max {bp}bp"] = min(oos), max(oos)
        row[f"IS min {bp}bp"], row[f"IS max {bp}bp"] = min(ins), max(ins)
    rows.append(row)
fragility = pd.DataFrame(rows).set_index("dataset")
fragility[["mv OOS", "OOS published", "OOS min 1bp", "OOS max 1bp", "OOS min 10bp", "OOS max 10bp"]]
"""),
    code("""
fragility[["in-sample", "in-sample published", "IS min 1bp", "IS max 1bp", "IS min 10bp", "IS max 10bp"]]
"""),
    md("""
## What this notebook established, and what could be wrong

On the vintage of 10 September 2026 the 1/N rows replicate to the third decimal on three datasets (0.1353 against 0.1353 on Industry) and to 0.011 on MKT/SMB/HML, whose three assets are the factors themselves and have been revised more than the portfolios. The market row is within 0.0025 everywhere. 1/N's turnover is within 2.5% of the paper on every dataset, which fixes the turnover convention: trades are measured against the weights the portfolio has drifted to after the month's returns (an asset that rose became a larger share of the portfolio, and the trade back to 1/N is the turnover), and the first purchase is not counted.

The unconstrained mean-variance strategy does not replicate within the 0.03 tolerance on Industry or FF-1-factor, and the robustness test's table says why it cannot: ten basis points of noise move its out-of-sample Sharpe ratio across a range of 0.14 on Industry, 0.12 on FF-1-factor and 0.25 on FF-4-factor, and the published figure lies inside that range on all three. One basis point is already enough on the two size-and-value datasets. In each of the three datasets the market return is nearly a weighted average of the other assets, so the strategy sees two assets that move almost identically. The covariance matrix then has almost no information about the difference between them, and inverting it divides by a number close to zero: a tiny change in the inputs becomes a huge change in the weights, and the strategy can hold an enormous long position in one and an enormous short position in the other at almost no measured risk. The January 1975 position of 4,500 times wealth is an example. On MKT/SMB/HML, three assets with no such near-duplicate among them, the same strategy moves by 0.001 under the noise and passes. This table is why the Sharpe tolerance applies only to strategies whose published relative turnover is below 100, as the introduction says.

The in-sample mean-variance Sharpe ratios on the two size-and-value datasets are 0.04 to 0.06 below the paper's, and those two numbers move by less than 0.01 under ten basis points of noise, so the difference is in the data. Two causes are possible. The first is revisions to French's 25 portfolios since the paper's 2004 download. The second is the risk-free rate, the Treasury bill return that is subtracted from each portfolio's return to make it an excess return: DGU describe a 90-day bill in one place and a one-month bill in another, and French's site carries only the one-month series, which this notebook uses. Shifting the excess returns of the long-only assets by 3 basis points (0.03 percentage points) a month moves the FF-1-factor in-sample figure by 0.004, far less than the gap of 0.04 to 0.06, so a difference between the two bill rates of that size does not explain the gap. The cause stays unresolved in this notebook.
"""),
]


# ---------------------------------------------------------------------------
# 03: the rules that try to fix mean-variance
# ---------------------------------------------------------------------------

NB03 = [
    md("""
# 03. Shrink the means, ignore the means, or impose the short-sale constraint: the rest of the paper's strategies

**Terms used in this notebook.**

| Term | Meaning |
|---|---|
| Risk-free rate | the return on a one-month US Treasury bill, the closest thing to a return with no risk |
| Excess return | a return minus the risk-free rate over the same month |
| Sharpe ratio | the average monthly excess return divided by the standard deviation of the excess return; the reward earned per unit of risk taken |
| Certainty-equivalent return (CEQ) | the average return minus half the variance (times a risk aversion of one); the sure monthly return an investor would accept in place of the risky one |
| Turnover | the fraction of the portfolio bought and sold at a rebalance, summed over the assets; a turnover of 0.02 means that 2% of the portfolio changes hands in the month |
| Rolling estimation window | the M months of past returns a strategy sees when it forms its weights, 120 here, moved forward one month at a time |
| Backtesting | moving the rolling estimation window forward one month at a time, forming the weights, and recording the return of the month after the window; one such run is a backtest |
| Out-of-sample | measured on months the strategy had not seen when it formed its weights |
| In-sample | measured on the same months that were used to form the weights |
| Estimation error | the difference between a mean or covariance estimated from a window and its true value |
| Tolerance | the accepted range within which a computed number counts as matching the published one, 0.03 for a Sharpe ratio and 25% for turnover |
| Gated | said of a cell the tolerance applies to |
| Verdict | pass or MISS for a gated cell |
| Robustness test | adding small random noise to every return and rerunning a strategy fifty times, to see how far its result can move on a slightly different version of the data |
| Basis point | one hundredth of a percentage point, so 10 basis points is 0.1% |
| Factor | a return series that moves many assets at once, for example the return of the whole market; the Fama-French factors SMB and HML are the returns of small firms over large ones and of cheap firms over expensive ones |
| Covariance matrix | the table of all variances and covariances of a set of assets; the covariance of two assets says how they move together, positive when both tend to be above their averages in the same months |
| Bayes-Stein | the strategy of Jorion (1986) that pulls each estimated mean towards one common value; this pulling is called shrinkage |
| Minimum variance | the strategy that holds the minimum-variance portfolio, the fully invested portfolio with the lowest variance under the estimated covariance, and uses no expected returns |
| Short-sale constraint | no weight may be negative |
| Budget constraint | the weights must sum to one |
| Corner solution | a portfolio with all wealth in a single asset |
| Lagrangian | the expression an optimisation problem is written as when it has constraints |
| Active-set method | a way of solving a constrained minimisation exactly: it keeps a list of the constraints that hold with equality, solves the problem on that list, and adds or removes a constraint while that lowers the objective |
| Simulated history | the 24,000 months of returns the simulation produces |
| Seed | the number that fixes the random numbers a simulation uses; the same seed gives the same random numbers |
| Draw | one simulated history, produced from one seed |

**What this notebook does.** It adds the strategies DGU built to tame the estimation error that notebook 02 exposed, runs all nine strategies through the same rolling test, and completes the comparison with Tables 3, 4 and 5 of the paper, including the pre-committed check that the top three strategies on each dataset come out in the paper's order.

**Why it comes third.** Notebook 02 showed the two extremes: 1/N, which estimates nothing, and mean-variance, which trusts every estimate. The literature's answer is to trust the estimates less. There are three ways to do that, each a strategy in the paper.

- **Shrink the means toward a common value.** Bayes-Stein (`bs`, section 1.3.2, Jorion 1986) replaces each asset's estimated mean by a weighted average of that estimate and one number common to all assets, the mean return of the minimum-variance portfolio. The weight on the common number, phi, rises when the estimated means are close together relative to their estimation error. The covariance is inflated a little for the uncertainty in the mean.
- **Ignore the means altogether.** Minimum variance (`min`, section 1.4.1) uses only the covariance matrix and finds the lowest-risk fully invested portfolio. The means carry the largest estimation error, so dropping them removes most of the damage, at the cost of any information they held.
- **Impose the short-sale constraint.** The short-sale-constrained strategies (`mv-c`, `bs-c`, `min-c`, section 1.5) add the condition that no weight can be negative. Jagannathan and Ma (2003) showed that this constraint acts as shrinkage: constraining an asset's weight to be non-negative is the same as raising its estimated mean, or shrinking its covariances, until the strategy no longer shorts it. `g-min-c` goes one step further and requires every weight to be at least half of 1/N.

**The method** is notebook 02's: a 120-month rolling estimation window, 377 out-of-sample months, Sharpe ratio, CEQ and turnover beside the paper's, with notebook 02's tolerance (0.03 on the Sharpe ratio for strategies whose published relative turnover is below 100; the rest reported with no verdict).

**What I expect to see, from Table 3.** Minimum variance 0.1554, 0.2493, 0.2778 and -0.0183 on Industry, MKT/SMB/HML, FF-1-factor and FF-4-factor; Bayes-Stein 0.0719, 0.2536, 0.0138, 0.1791; mv-c 0.0678, 0.1084, 0.1977, 0.2024; bs-c 0.0819, 0.1514, 0.1955, 0.2062; min-c 0.1425, 0.2493, 0.1546, 0.3580; g-min-c 0.1451, 0.2467, 0.1615, 0.3028. From footnote 21, the Bayes-Stein shrinkage factor phi averages between 0.32 (FF-4-factor) and 0.66 (MKT/SMB/HML). And from Table 3 read as a whole: the paper's constrained strategies have higher Sharpe ratios than its unconstrained ones on every dataset, a difference the paper does not test, and none of them beats 1/N by a statistically significant margin except on the size-and-value datasets.
"""),
    md("""
## One question the paper leaves open

The paper's Lagrangian for the constrained strategies, equation (8) on page 1925 (the expression an optimisation problem is written as when it has constraints), shows only the condition that weights be non-negative. Read literally, the strategy would find the best non-negative position at any scale and then rescale it to sum to one, exactly as the unconstrained strategies do, and the risk aversion gamma would drop out. But footnote 22 on page 1934 says of constrained Bayes-Stein on MKT/SMB/HML that the constraints generate "corner solutions with all wealth invested in a single asset at a particular time", and that only happens if the budget condition, weights summing to one, sits *inside* the optimisation with gamma = 1: the risk penalty is then small against the differences in estimated means, and the strategy puts all wealth in the asset with the highest mean.

Both readings are built below. On the MKT/SMB/HML dataset the literal reading gives a Sharpe ratio of 0.238 and never holds a single asset; the budget-inside reading gives 0.109 against the paper's 0.1084 and holds a single asset in 257 of 377 months. The paper's tables match the budget-inside reading. The choice is recorded in `constants.py` as `DGU_CONSTRAINED_BUDGET_INSIDE`, with this evidence, and the literal version is kept in the code as `mv_c_cone` so the comparison can be rerun.
"""),
    md("""
## Modules

Infrastructure from notebooks 01 and 02, unchanged, then the rules module with the new strategies added. The constrained strategies are quadratic programmes with the budget as an equality and the short-sale constraint as a bound on each weight, solved exactly by an active-set method written in the module (a way of solving a constrained minimisation exactly: it keeps a list of the constraints that hold with equality, solves the problem on that list, and adds or removes a constraint while that lowers the objective), so no result depends on a solver setting; `tests/test_rules_backtest.py` checks each against an independent solver and checks the optimality conditions at the scale of the study's data.
"""),
    code("""
import os
os.makedirs("src/bp", exist_ok=True)
open("src/bp/__init__.py", "w").close()
"""),
    writefile("constants.py"),
    writefile("french_loader.py"),
    writefile("dgu_published.py"),
    writefile("datasets.py"),
    writefile("rules.py"),
    writefile("backtest.py"),
    writefile("compare.py"),
    md("""
## Build the datasets and run the nine strategies
"""),
    code("""
import sys
sys.path.insert(0, "src")
import numpy as np
import pandas as pd
from bp import constants as C
from bp import datasets as D
from bp import rules as S
from bp import backtest as B
from bp import compare as CMP
from bp import dgu_published as P

pd.set_option("display.width", 160)
pd.set_option("display.max_colwidth", 60)
pd.set_option("display.float_format", lambda v: f"{v:,.4f}")

ORDER = list(C.DGU_RULES)          # ew, mv, bs, min, vw, mv-c, bs-c, min-c, g-min-c
data = D.build_all()
results, in_sample, runs, phi = {}, {}, {}, {}
for name, R in data.items():
    rules = dict(S.RULES)
    rules["vw"] = S.vw(list(R.columns).index("Mkt-RF"))
    bts = {k: B.rolling(R, rules[k], name=k) for k in ORDER}
    assert all(len(bt.oos) == C.DGU_EXPECTED_OOS for bt in bts.values())
    runs[name] = bts
    results[name] = B.evaluate(bts)
    in_sample[name] = S.in_sample_sharpe(R.to_numpy())
    Rn = R.to_numpy()
    phi[name] = np.mean([S.bayes_stein_moments(Rn[t - C.DGU_ESTIMATION_WINDOW:t])[2] for t in range(C.DGU_ESTIMATION_WINDOW, len(Rn))])
    print(f"{name:12s} nine rules, {len(bts['ew'].oos)} out-of-sample months, mean Bayes-Stein phi {phi[name]:.3f}")
print("DGU footnote 21: phi ranges from a low of 0.32 (FF-4-factor) to a high of 0.66 (MKT/SMB/HML)")
"""),
    md("""
## The specification question, in numbers

The literal reading of equation (8) beside the budget-inside reading, on the dataset where they differ most, and the count of months in which the strategy held a single asset.
"""),
    code("""
rows = []
for name, R in data.items():
    j = CMP.DATASETS.index(name)
    for label, rule in [("mv-c, equation (8) literal", S.mv_c_cone), ("mv-c, budget inside", S.mv_c)]:
        bt = B.rolling(R, rule)
        rows.append({"dataset": name, "variant": label, "Sharpe": B.sharpe(bt.oos), "published": P.SHARPE["mv-c"][0][j],
                     "months in a single asset": int((bt.weights.max(axis=1) > 0.999).sum())})
pd.DataFrame(rows).set_index(["dataset", "variant"])
"""),
    md("""
## Table 3: Sharpe ratios, all strategies
"""),
    code("""
sharpe_cmp = CMP.sharpe_table(results, in_sample)
sharpe_cmp
"""),
    code("""
gated = sharpe_cmp[sharpe_cmp["verdict"].isin(["pass", "MISS"])]
print(f"gated cells: {len(gated)}, pass: {(gated['verdict'] == 'pass').sum()}, MISS: {(gated['verdict'] == 'MISS').sum()}")
gated[gated["verdict"] == "MISS"]
"""),
    md("""
## The ranking check

Pre-committed: the top three strategies by out-of-sample Sharpe ratio on each dataset, among the gated strategies, come out in the paper's order. The check is strict, and the numbers beside the verdict show how far apart the exchanged strategies are: where the published Sharpe ratios of the top strategies differ by less than the 0.03 tolerance, an exchange of places is inside the range the tolerance allows.
"""),
    code("""
top3 = CMP.top3_preserved(results, ORDER)
top3[["replicated_top3", "published_top3", "verdict"]]
"""),
    code("""
detail = []
for name in data:
    j = CMP.DATASETS.index(name)
    for rule in sorted(set(top3.loc[name, "replicated_top3"]) | set(top3.loc[name, "published_top3"])):
        detail.append({"dataset": name, "rule": rule, "replicated": results[name].loc[rule, "sharpe"], "published": P.SHARPE[rule][0][j]})
pd.DataFrame(detail).set_index(["dataset", "rule"])
"""),
    md("""
## Table 4: certainty-equivalent returns
"""),
    code("""
CMP.ceq_table(results)
"""),
    md("""
## Table 5: turnover and return-loss
"""),
    code("""
turn = CMP.turnover_table(results)
print(f"gated turnover cells: {turn['verdict'].isin(['pass', 'MISS']).sum()}, MISS: {(turn['verdict'] == 'MISS').sum()}")
turn
"""),
    code("""
CMP.return_loss_table(results)
"""),
    md("""
## The robustness test on the two strategies that are reported or missed

The robustness test from notebook 02, ten basis points and fifty draws, for Bayes-Stein on the three datasets where it is reported without a verdict, and for minimum variance on FF-4-factor, the one gated cell that misses. About a minute.
"""),
    code("""
rng = np.random.default_rng(C.SIM_SEED)
rows = []
for rule_name, rule, datasets_ in [("bs", S.bs, ["Industry", "FF-1-factor", "FF-4-factor"]), ("min", S.min_variance, ["FF-1-factor", "FF-4-factor"])]:
    for name in datasets_:
        R = data[name]
        j = CMP.DATASETS.index(name)
        vals = [B.sharpe(B.rolling(R + rng.normal(0.0, 1e-3, size=R.shape), rule).oos) for _ in range(50)]
        rows.append({"rule": rule_name, "dataset": name, "replicated": results[name].loc[rule_name, "sharpe"],
                     "published": P.SHARPE[rule_name][0][j], "min under 10 bp noise": min(vals), "max under 10 bp noise": max(vals),
                     "published inside range": bool(min(vals) <= P.SHARPE[rule_name][0][j] <= max(vals))})
pd.DataFrame(rows).set_index(["rule", "dataset"])
"""),
    md("""
## Save

The three comparison tables (Sharpe ratios, turnover, certainty-equivalent returns, each replicated beside published with its verdict) and the ranking check are written to `outputs/`, with the vintage (the version of French's files, named by the CRSP cut they were built from) in the file name, so that the write-up and the dashboard read the same numbers this notebook prints.

A fifth table compares every strategy with 1/N on the paper's period, one row per strategy and dataset, with the Sharpe ratios, their difference, the p-value of the Jobson-Korkie test as the study computes it, which is two-sided (the probability of a difference at least this large in either direction if the two strategies were equally good), the one-sided value beside it, half of the two-sided one, which is the convention the paper's Table 3 prints, and the paper's printed p-value. The study's convention stays two-sided; the table lets the two be compared like with like.
"""),
    code("""
from bp import french_loader as fl
records = [fl.download(key) for key in ("factors3", "momentum", "ind10", "size_bm25")]
fl.write_provenance(records)
vintage = records[0]["vintage_line"].split("using the ")[1].split(" ")[0]
os.makedirs(C.OUTPUT_DIR, exist_ok=True)
sharpe_cmp.to_csv(f"{C.OUTPUT_DIR}/replication_sharpe_{vintage}.csv", float_format="%.6f")
turn.to_csv(f"{C.OUTPUT_DIR}/replication_turnover_{vintage}.csv", float_format="%.6f")
CMP.ceq_table(results).to_csv(f"{C.OUTPUT_DIR}/replication_ceq_{vintage}.csv", float_format="%.6f")
top3.to_csv(f"{C.OUTPUT_DIR}/replication_ranking_{vintage}.csv")
vs_rows = []
for name in data:
    fr = results[name]
    j = CMP.DATASETS.index(name)
    for rule in ORDER:
        if rule == "ew":
            continue
        published_p = P.SHARPE[rule][1][j] if P.SHARPE[rule][1] is not None else np.nan
        vs_rows.append({"dataset": name, "rule": rule, "Sharpe": fr.loc[rule, "sharpe"], "1/N": fr.loc["ew", "sharpe"],
                        "difference": fr.loc[rule, "sharpe"] - fr.loc["ew", "sharpe"],
                        "p-value, two-sided": fr.loc[rule, "sharpe_p"], "p-value, one-sided": fr.loc[rule, "sharpe_p"] / 2,
                        "published p-value, one-sided": published_p})
vs_1N = pd.DataFrame(vs_rows)
vs_1N.to_csv(f"{C.OUTPUT_DIR}/replication_vs_1N_{vintage}.csv", index=False, float_format="%.6f")
assert len(vs_1N) == 32
print(vs_1N.to_string(index=False, float_format=lambda x: f"{x:.4f}"))
print("written:", sorted(f for f in os.listdir(C.OUTPUT_DIR) if f.startswith("replication")))
"""),
    md("""
## What this notebook established, and what could be wrong

Twenty-nine of the thirty Sharpe ratios tested are within 0.03 of the published values, most within 0.01, and all twenty-six turnover figures of the strategies that trade are within 25 per cent. Some tested figures repeat a portfolio: the value-weighted market is the same portfolio, all US stocks held in proportion to their market value, in each of the four datasets, and on MKT/SMB/HML minimum variance is the same with or without the ban on short sales. The value-weighted market trades nothing, so its four turnover figures test nothing. Counting each portfolio once, 25 of 26 Sharpe ratios are within 0.03, and 25 of 25 turnover figures of the strategies that trade are within 25 per cent. The CEQ returns of the four constrained strategies are within 0.0004 of the paper's on all 16 cells and within 0.0002 on 15. The Bayes-Stein shrinkage factor averages 0.33 on FF-4-factor and 0.68 on MKT/SMB/HML against the paper's 0.32 and 0.66, so the shrinkage is implemented as Jorion specified it. The paper's reading of Table 3 (its fourth and fifth observations) reproduces in sign, as a replication check: each difference from 1/N it describes for constrained mean-variance, constrained Bayes-Stein and constrained minimum variance has the same sign here. Eight of these twelve differences are not statistically significant here on the two-sided test (p = 0.06 to 0.76). The paper reports five differences among these strategies as significant at the 5% level in its Table 3, three in favour of a constrained strategy and two against it, and its p-values are one-sided where this notebook's are two-sided (the probability of a difference at least this large in either direction), so the comparison halves this notebook's values; on that footing all five reproduce (constrained Bayes-Stein above 1/N on FF-1-factor, one-sided 0.02 against the paper's 0.03; constrained minimum variance above 1/N on FF-4-factor, 0.0002 against 0.00; constrained mean-variance above 1/N on FF-1-factor, 0.03 against 0.02; constrained mean-variance below 1/N on Industry, 0.02 against 0.03, and on MKT/SMB/HML, 0.009 against 0.02). The paper's other nine one-sided values below 0.05 reproduce for the value-weighted market on all four datasets, for minimum variance on the two size-and-value datasets and for the generalised minimum-variance strategy on FF-4-factor (0.000002 here against 0.00), and not for the unconstrained mean-variance and Bayes-Stein strategies on FF-1-factor (0.05 and 0.07 here against 0.02), cells that carry no verdict. Three cells are below 0.05 here and not in the paper: the unconstrained mean-variance and Bayes-Stein strategies on Industry (one-sided 0.007 and 0.010 against the paper's 0.17 and 0.19; two of the cells that carry no verdict, with replicated Sharpe ratios of minus 0.049 and minus 0.038 against the paper's 0.068 and 0.072) and constrained Bayes-Stein on MKT/SMB/HML (0.045 against 0.09), a sixth difference among the constrained strategies below 0.05 on the one-sided test; on the study's two-sided test (p = 0.090) no difference from 1/N is detected.

One tested Sharpe ratio is more than 0.03 from the published value: minimum variance on FF-4-factor, 0.033 against the paper's -0.018. Ten basis points of noise in the returns move it across 0.08 and the published value lies outside that range, so noise alone does not explain the difference; the data differ, as the in-sample rows on the size-and-value datasets showed in notebook 02. It is reported as a miss.

The ranking check passes on Industry and FF-4-factor and fails strictly on the other two, where the strategies that change places have published Sharpe ratios 0.002 to 0.007 apart, closer than the tolerance of 0.03. The check as written cannot distinguish an exchange of places at that resolution from a replication error, so the numbers beside it are reported.

The specification question matters beyond these numbers. The equation in a paper and the code behind its tables can differ, and when they do, a footnote about the results is better evidence of what was run than the equation is. Choosing the reading that reproduces the tables is a choice between two readings of the text, made once and recorded with its evidence; it is not tuning.
"""),
]


# ---------------------------------------------------------------------------
# 04: the amount of data mean-variance needs; the analytical result and the simulation
# ---------------------------------------------------------------------------

NB04 = [
    md("""
# 04. The amount of data mean-variance needs: DeMiguel, Garlappi and Uppal's analytical result and their simulation

**Terms used in this notebook.**

| Term | Meaning |
|---|---|
| Risk-free rate | the return on a one-month US Treasury bill, the closest thing to a return with no risk |
| Excess return | a return minus the risk-free rate over the same month |
| Sharpe ratio | the average monthly excess return divided by the standard deviation of the excess return; the reward earned per unit of risk taken |
| Rolling estimation window | the M months of past returns a strategy sees when it forms its weights, 120 here, moved forward one month at a time |
| Backtesting | moving the rolling estimation window forward one month at a time, forming the weights, and recording the return of the month after the window; one such run is a backtest |
| Out-of-sample | measured on months the strategy had not seen when it formed its weights |
| In-sample | measured on the same months that were used to form the weights |
| Estimation error | the difference between a mean or covariance estimated from a window and its true value |
| Tangency portfolio | the mix of risky assets with the highest Sharpe ratio when the true means and covariances are known |
| Critical window | the window length at which sample-based mean-variance starts to beat 1/N on average |
| Factor | a return series that moves many assets at once, for example the return of the whole market; the Fama-French factors SMB and HML are the returns of small firms over large ones and of cheap firms over expensive ones |
| Beta | how much an asset moves with the factor |
| Alpha | the part of an asset's expected return that its beta on the factor does not explain, zero in this simulation |
| Idiosyncratic | an asset's own noise, unrelated to the factor |
| Simulated history | the 24,000 months of returns the simulation produces |
| Seed | the number that fixes the random numbers a simulation uses; the same seed gives the same random numbers |
| Draw | one simulated history, produced from one seed |
| Turnover | the fraction of the portfolio bought and sold at a rebalance, summed over the assets |
| Tolerance | the accepted range within which a computed number counts as matching the published one, 0.03 for a Sharpe ratio and 25% for turnover |
| Gated | said of a cell the tolerance applies to |
| Verdict | pass or MISS for a gated cell |
| Standard error | the uncertainty of an estimate; for an average over M months it is the standard deviation of the months divided by the square root of M |
| P-value | the probability of a difference at least as large as the one observed if the two strategies were equally good; below 0.05 the difference is unlikely to be chance |
| Bayes-Stein | the strategy of Jorion (1986) that pulls each estimated mean towards one common value; this pulling is called shrinkage |
| Minimum variance | the strategy that holds the fully invested portfolio with the lowest variance and uses no expected returns |
| Short-sale constraint | no weight may be negative |
| Budget constraint | the weights must sum to one |
| Corner solution | a portfolio with all wealth in a single asset |
| Lagrangian | the expression an optimisation problem is written as when it has constraints |
| Active-set method | a way of solving a constrained minimisation exactly: it keeps a list of the constraints that hold with equality, solves the problem on that list, and adds or removes a constraint while that lowers the objective |

**What this notebook does.** The paper does two things after its empirical tables, both with known answers. The first is Proposition 1: a formula for the number of months of data the sample-based mean-variance strategy needs before it beats 1/N on average, as a function of the number of assets and of how much better the tangency portfolio is than 1/N. The paper states thirteen values of that formula in its text, and this notebook checks each of them. The second is Table 6: one simulated history of 24,000 months from a one-factor model, with the strategies of notebooks 02 and 03 run through windows of 120, 360 and 6,000 months on universes of 10, 25 and 50 assets. In the simulation the true means and covariances are known, so the effect of the window length and of the number of assets can be measured against the true answer.

**Why it comes fourth.** Notebooks 02 and 03 found on real data that no unconstrained optimising strategy's Sharpe ratio exceeds 1/N's by a margin that is statistically significant at the 5 per cent level on the two-sided test of Jobson and Korkie (1981), the standard test of whether two Sharpe ratios measured on the same months differ, and that sample mean-variance and Bayes-Stein on Industry are below 1/N at that level (p = 0.014 and 0.019). Real data cannot say how long a window would repair that, because no longer window exists. The formula and the simulation can, because the window in a simulation can be as long as one likes.

**The formula.** An investor who knew the true means and covariances would hold the tangency portfolio, whose Sharpe ratio is S*. Holding 1/N instead costs a fixed amount that depends on the gap between S* and the Sharpe ratio of 1/N, S_ew. Estimating the moments from M months and plugging them in costs an amount that grows with the number of assets N and shrinks with M. The critical window is the M at which the second cost drops below the first. The three cases of the proposition separate the cost of estimating the means (case 1), the covariances (case 2), and both (case 3). In the paper's calibration the means account for most of the cost.

**What I expect to see.** For the six panels of the paper's Figure 1 the text states values: panel B gives 270, 530 and 1,060 months for 25, 50 and 100 assets; panel E, the one calibrated to US stocks (S* = 0.15, S_ew = 0.12), gives more than 3,000 months for 25 assets and more than 6,000 for 50, the two numbers the abstract quotes. All thirteen stated values are checked. For Table 6, the paper's Sharpe ratios per strategy, N and M are in `dgu_published.py`; the tolerance written down before the run is 0.03 per cell (`BAND_SIM_SHARPE_ABS`), and in addition the sign of mean-variance minus 1/N must match the paper in every cell. A single simulated history is one draw, so a second check reruns every strategy on eight alternative draws and asks whether the paper's value lies inside the range they produce. Running time: the nine backtests take about two minutes and the eight-draw check about twenty-five more; on Google Colab expect roughly double.
"""),
    md("""
## Modules

Infrastructure from the earlier notebooks, then two new modules: `critical_window`, the proposition's formulas, and `simulate`, the one-factor market. `rules` and `backtest` gain moment-based versions of the strategies and a backtest that keeps running sums, so that 24,000-month simulated histories run in seconds; the tests check that they return exactly what the window-based versions return.
"""),
    code("""
import os
os.makedirs("src/bp", exist_ok=True)
open("src/bp/__init__.py", "w").close()
"""),
    writefile("constants.py"),
    writefile("dgu_published.py"),
    writefile("rules.py"),
    writefile("backtest.py"),
    writefile("critical_window.py"),
    writefile("simulate.py"),
    md("""
## Proposition 1: the thirteen values the paper states

Each row is one value the text gives for Figure 1, beside the value the formula produces. "about" and "more than" are the paper's own qualifiers; where it prints an exact figure (panel B) the check is within 10 months, because the figure was read off a plot.
"""),
    code("""
import sys
sys.path.insert(0, "src")
import time
import numpy as np
import pandas as pd
from bp import constants as C
from bp import critical_window as CW
from bp import simulate as SIM
from bp import rules as S
from bp import backtest as B
from bp import dgu_published as P

pd.set_option("display.width", 160)
pd.set_option("display.max_rows", 200)
pd.set_option("display.float_format", lambda v: f"{v:,.4f}")

fig1 = CW.figure_1_table()
print(f"{(fig1['verdict'] == 'pass').sum()} of {len(fig1)} stated values reproduced")
fig1
"""),
    md("""
## The three cases on the US calibration

Panel E, S* = 0.15 and S_ew = 0.12, the calibration the abstract's numbers come from. Case 1 estimates only the means, case 2 only the covariances, case 3 both.
"""),
    code("""
rows = []
for N in (10, 25, 50, 100):
    rows.append({"N": N, **{f"case {c}": CW.critical_window(N, C.ANALYTIC_SHARPE_TANGENCY, C.ANALYTIC_SHARPE_1N, case=c) for c in (1, 2, 3)}})
cases = pd.DataFrame(rows).set_index("N")
for N, floor in C.EXPECT_CRITICAL_M_LOWER.items():
    assert cases.loc[N, "case 3"] > floor, (N, cases.loc[N, "case 3"], floor)
print("months of data needed before sample-based mean-variance beats 1/N on average")
cases
"""),
    md("""
## The simulated market

One factor with an annual excess mean of 8% and standard deviation of 16%; N - 1 assets with betas evenly spread from 0.5 to 1.5, no alpha, and idiosyncratic volatility drawn once per asset between 10% and 30% a year. The factor's own returns are shared across the three universes; Table 6's identical "mv (true)" column across N implies that the paper did the same. With no alpha the true tangency portfolio is the factor, so its Sharpe ratio is 0.08 / 0.16 a year, 0.144 a month; the realised value in one 24,000-month simulated history lands within a standard error, about 0.0065, of that.
"""),
    code("""
markets = {N: SIM.build_market(N) for N in C.SIM_N}
for N, mkt in markets.items():
    w = mkt.true_tangency_weights
    r_true = mkt.returns @ w
    print(f"N={N:2d}: {mkt.returns.shape[0]:,} months; population tangency Sharpe {mkt.mu @ w / np.sqrt(w @ mkt.Sigma @ w):.4f}; "
          f"realised in this history {r_true.mean() / r_true.std(ddof=1):.4f}; mean idiosyncratic vol {np.sqrt(mkt.idio_var[1:] * 12).mean():.3f}")
"""),
    md("""
## Table 6: the strategies through 120, 360 and 6,000-month windows

Nine backtests. 1/N and the true tangency portfolio are full-sample Sharpe ratios, as the paper's constant values across M imply; the estimated strategies are out of sample from month M + 1. Progress is printed per cell.
"""),
    code("""
sim_results = {}
t_all = time.time()
for N, mkt in markets.items():
    w_true = mkt.true_tangency_weights
    r_true, r_ew = mkt.returns @ w_true, mkt.returns.mean(axis=1)
    for M in C.SIM_M:
        t0 = time.time()
        bts = B.rolling_moments(mkt.returns, S.MOMENT_RULES, window=M)
        row = {"mv (true)": B.sharpe(pd.Series(r_true)), "ew": B.sharpe(pd.Series(r_ew))}
        row.update({k: B.sharpe(bt.oos) for k, bt in bts.items() if k != "ew"})
        sim_results[(N, M)] = row
        print(f"N={N:2d} M={M:5d}: {len(bts['mv'].oos):,} out-of-sample months, {time.time() - t0:5.1f}s")
print(f"total {time.time() - t_all:.0f}s")
ours = pd.DataFrame(sim_results).T
ours.index.names = ["N", "M"]
ours
"""),
    md("""
## Beside the paper, cell by cell
"""),
    code("""
pub = P.table("sim_sharpe").T[ours.columns]
diff = ours - pub
verdict = diff.abs().le(C.BAND_SIM_SHARPE_ABS).replace({True: "pass", False: "MISS"})
print(f"cells within {C.BAND_SIM_SHARPE_ABS}: {(verdict == 'pass').values.sum()} of {verdict.size}; largest absolute difference {diff.abs().values.max():.4f}")
sign_match = (np.sign(ours["mv"] - ours["ew"]) == np.sign(pub["mv"] - pub["ew"]))
print(f"sign of (mean-variance minus 1/N) matches the paper in {int(sign_match.sum())} of {len(sign_match)} cells")
print("published, DGU Table 6")
pub
"""),
    code("""
print("ours minus published, with the verdict of the 0.03 band")
pd.concat({"difference": diff.round(4), "verdict": verdict}, axis=1).swaplevel(axis=1).sort_index(axis=1, level=0, sort_remaining=False)[ours.columns]
"""),
    code("""
misses = verdict[verdict == "MISS"].dropna(how="all").dropna(axis=1, how="all")
misses if not misses.empty else "no cell outside the band"
"""),
    code("""
print("where mean-variance and 1/N rank differently from the paper:")
pd.DataFrame({"ours mv - 1/N": (ours["mv"] - ours["ew"]).round(4), "published mv - 1/N": (pub["mv"] - pub["ew"]).round(4), "sign matches": sign_match})
"""),
    md("""
## One simulated history is one draw

The paper ran one 24,000-month simulated history and so did the cell above, with a different random seed. A difference between the two tables mixes two things: any difference in the code, and the ordinary variation between two draws of the same market, whose idiosyncratic volatilities are themselves drawn at random. To separate them, every strategy is rerun on eight alternative draws (seeds 1 to 8) for every N and M, and the paper's value is checked against the range they produce. A published value inside the range is a difference between draws; one outside it needs another explanation. About twenty-five minutes, most of it the four constrained strategies, which solve a small optimisation every month.
"""),
    code("""
spread_rules = S.MOMENT_RULES
spread_rows = []
t0 = time.time()
for N in C.SIM_N:
    for M in C.SIM_M:
        vals = {k: [] for k in spread_rules}
        for seed in range(1, C.SIM_SPREAD_DRAWS + 1):
            mkt_s = SIM.build_market(N, seed=seed)
            bts = B.rolling_moments(mkt_s.returns, spread_rules, window=M)
            for k in spread_rules:
                vals[k].append(B.sharpe(pd.Series(mkt_s.returns.mean(axis=1))) if k == "ew" else B.sharpe(bts[k].oos))
        wins = int(sum(m > e for m, e in zip(vals["mv"], vals["ew"])))
        for k in spread_rules:
            lo, hi = min(vals[k]), max(vals[k])
            spread_rows.append({"N": N, "M": M, "rule": k, "ours": ours.loc[(N, M), k], "published": pub.loc[(N, M), k],
                                "min over draws": lo, "max over draws": hi, "published inside": bool(lo <= pub.loc[(N, M), k] <= hi),
                                "draws where mv beats 1/N": wins})
print(f"{time.time() - t0:.0f}s")
spread = pd.DataFrame(spread_rows).set_index(["rule", "N", "M"]).sort_index()
print(f"published value inside the eight-draw range in {int(spread['published inside'].sum())} of {len(spread)} cells")
spread
"""),
    code("""
print("cells where the published value lies outside the eight-draw range")
spread[~spread["published inside"]]
"""),
    code("""
print("draws (of eight) in which sample-based mean-variance beat 1/N, by N and window; the paper's single draw has it winning only at N = 10, M = 6000")
spread.xs("mv", level="rule")["draws where mv beats 1/N"].unstack("M")
"""),
    md("""
## What this notebook established, and what could be wrong

The formula reproduces all thirteen values the paper states for Figure 1, including the two the abstract quotes: on the calibration to US stocks, sample-based mean-variance needs more than 3,000 months of data to beat 1/N on average with 25 assets and more than 6,000 with 50. Case 2, where only the covariances are estimated, needs 152 months for 25 assets and 294 for 50 on the same calibration. Most of the cost of estimation is in the means.

The simulated market repeats the result from the real data, with the true answer known. With 120 or 360 months of data, sample-based mean-variance earns a Sharpe ratio near zero on every universe while 1/N earns 0.13 to 0.14, a difference many times the simulation's sampling error. 77 of the 81 cells sit within 0.03 of Table 6, the replication check; in the 10-asset, 6,000-month cell the paper has mean-variance minus 1/N at +0.006 and this draw at -0.0004, and a Sharpe ratio measured on 24,000 months has a sampling error of about 0.0065, so no difference between the two strategies is detected in that cell, in the paper's draw or in this one.

The four cells outside the tolerance all belong to the minimum-variance strategy and its constrained version, three of them on the 10-asset universe. Minimum variance puts most of its weight on the assets with the least noise of their own. Which assets those are, and how little noise they have, depends on the draw of the idiosyncratic volatilities, and with only nine such assets the draw changes the result by more than for any other strategy. The eight-draw ranges for minimum variance are the widest in the table; this draw's own values sit at the low end of them, and the paper's sit at the high end. Across all 72 cells of strategy, N and M, the paper's value lies inside the eight-draw range in 65; the seven outside it miss the edge of the range by 0.0001 to 0.0033, less than one standard error of a Sharpe ratio on these samples, and three of them are the minimum-variance cells just named. Nothing in the comparison points to a difference in the code.

One thing this notebook does not settle. The formula and the simulation both assume two things about returns: that each month's return follows a normal distribution (the bell curve, under which a month more than five standard deviations from its mean happens about once in two million months), and that each month is independent of the one before (a turbulent month says nothing about the next). The paper chooses these assumptions on purpose. Most portfolio strategies, mean-variance among them, are derived under them, so a market that satisfies them should favour mean-variance; if the strategy cannot beat 1/N in that market, the paper argues, it should not do so in real markets, where the tails are fatter and volatility comes in waves. The paper argues this direction and does not test it. Its section of robustness checks changes the design of the empirical test (a 60-month window in place of 120, a window that grows over time in place of one that rolls, a holding period of a year in place of a month, other levels of risk aversion) and keeps both assumptions, and a footnote notes that the paper's own p-values assume them and that real data violate them. Notebooks 05 and 06 test the two assumptions one at a time, by rerunning this simulation first with fat-tailed shocks and then with volatility that clusters, with nothing else changed.
"""),
]


# ---------------------------------------------------------------------------
# 05: beyond the paper, the same market with fat tails
# ---------------------------------------------------------------------------

NB05 = [
    md("""
# 05. Beyond the paper: the same simulated market with fat tails

**Terms used in this notebook.**

| Term | Meaning |
|---|---|
| Risk-free rate | the return on a one-month US Treasury bill |
| Excess return | a return minus the risk-free rate over the same month |
| Sharpe ratio | the average monthly excess return divided by the standard deviation of the excess return; the reward earned per unit of risk taken |
| Rolling estimation window | the M months of past returns a strategy sees when it forms its weights, 120 here, moved forward one month at a time |
| Backtesting | moving the rolling estimation window forward one month at a time, forming the weights, and recording the return of the month after the window; one such run is a backtest |
| Out-of-sample | measured on months the strategy had not seen when it formed its weights |
| In-sample | measured on the same months that were used to form the weights |
| Estimation error | the difference between a mean or covariance estimated from a window and its true value |
| Tangency portfolio | the mix of risky assets with the highest Sharpe ratio when the true means and covariances are known |
| Critical window | the window length at which sample-based mean-variance starts to beat 1/N on average |
| Factor | a return series that moves many assets at once, for example the return of the whole market; the Fama-French factors SMB and HML are the returns of small firms over large ones and of cheap firms over expensive ones |
| Beta | how much an asset moves with the factor |
| Alpha | the part of an asset's expected return that its beta on the factor does not explain, zero in this simulation |
| Idiosyncratic | an asset's own noise, unrelated to the factor |
| Simulated history | the 24,000 months of returns the simulation produces |
| Seed | the number that fixes the random numbers a simulation uses; the same seed gives the same random numbers |
| Draw | one simulated history, produced from one seed |
| Standard error | the uncertainty of an estimate; for an average over M months it is the standard deviation of the months divided by the square root of M |
| Covariance matrix | the table of all variances and covariances of a set of assets; the covariance of two assets says how they move together, positive when both tend to be above their averages in the same months |
| Fat tails | extreme months more frequent and more extreme than a normal distribution allows |
| Kurtosis | a measure of how heavy the tails of a distribution are; excess kurtosis is zero for the normal distribution |
| Student-t | a fat-tailed relative of the normal distribution |
| Degrees of freedom | the Student-t's tail parameter, fewer meaning fatter tails |
| Scale mixture | a fat-tailed variable built by multiplying a normal one by a random scale |
| Crossing | in the simulation, the first window tested at which mean-variance's out-of-sample Sharpe ratio reaches 1/N's |
| Slack | the allowance of 0.01 within which a comparison still counts as in the expected direction |
| Bayes-Stein | the strategy of Jorion (1986) that pulls each estimated mean towards one common value; this pulling is called shrinkage |
| Minimum variance | the strategy that holds the fully invested portfolio with the lowest variance and uses no expected returns |

**What this notebook does.** The formula and the simulation of notebook 04 assume that returns are normally distributed and independent from month to month. The paper chose that setting because most portfolio strategies are derived in it and it should favour mean-variance. This notebook reruns the Table 6 simulation with fat-tailed shocks and nothing else changed, and measures what the normality assumption is worth. The paper has no table for this, so the pre-committed statements are three expectations, written in `constants.py` before the run and each reported as a count of cells. A further section runs the same fat tails with a scale factor per asset in place of one per month, so that the shape of the estimated covariance moves as well as its level, and reports what changes, as a measurement with no expectation.

**Fat tails.** A normal distribution says a month more than three standard deviations below the mean happens about once in 370 months, once in a working life. On French's US market series from 1926 to 2026 (1,202 months), months more than three standard deviations below the mean occurred 11 times, where a normal distribution gives 1.6; no test is run. Fat tails means that extreme months are more frequent and more extreme than a normal distribution allows. Fat tails matter for estimation because the extreme months pull the sample mean and the sample covariance around: one crash month inside a 120-month window changes every covariance in the window and stays in it for ten years. For the same window, estimation error is larger under fat tails, and a strategy that trusts its estimates should lose more.

**How the fat tails are built.** The Student-t distribution is the standard fat-tailed relative of the normal: the same bell shape in the middle, more weight in the tails, and one parameter, the degrees of freedom, that sets how much; the smaller it is, the fatter the tails. Two levels are run: 10 degrees of freedom, whose excess kurtosis of 1 is about that of a broad index's monthly returns, and 5, whose excess kurtosis of 6 is about that of an industry portfolio's. The construction is a scale mixture: each month's normal shocks, the same draws as notebook 04 from the same seed, are multiplied by one random scale factor for that month, drawn so that the variance is unchanged. Because one scale applies to every asset in the month, an extreme month hits all of them together, as crashes do. The means and covariances of the fat-tailed market are exactly those of notebook 04's, so the tangency portfolio, S*, S_ew and the formula's critical window are the same numbers, and only the strategies' estimates of them change.

**What I expect to see, written before the run.** First, a construction check: 1/N and the tangency portfolio, which estimate nothing, keep their full-sample Sharpe ratios to within two standard errors (0.013). Second, the direction: in every cell of the Table 6 grid, every estimated strategy's Sharpe ratio is no higher under fat tails than under normal shocks, allowing a slack of 0.01 for noise, and the loss grows as the tails fatten and as the window shortens. Third, the crossing: for 10 assets, the window at which mean-variance draws level with 1/N comes later under fat tails; for 25 and 50 assets, 1/N is so close to the tangency portfolio in this market that no crossing is expected within 12,000 months under any distribution, and the formula says so. Running time: three runs of the Table 6 grid, about six minutes, and the crossing table, about five.
"""),
    md("""
## Modules

The modules of notebook 04; `simulate` gains the fat-tailed option and a kurtosis function.
"""),
    code("""
import os
os.makedirs("src/bp", exist_ok=True)
open("src/bp/__init__.py", "w").close()
"""),
    writefile("constants.py"),
    writefile("dgu_published.py"),
    writefile("rules.py"),
    writefile("backtest.py"),
    writefile("critical_window.py"),
    writefile("simulate.py"),
    md("""
## What fat tails look like

The factor's monthly return under the three distributions, from the same seed. Excess kurtosis is zero for a normal distribution, 1 for a t with 10 degrees of freedom and 6 for one with 5. The share of months beyond three standard deviations is 0.27% under a normal distribution. The last two columns check that the scaling left the mean and the variance where they were.
"""),
    code("""
import sys
sys.path.insert(0, "src")
import time
import numpy as np
import pandas as pd
from bp import constants as C
from bp import critical_window as CW
from bp import simulate as SIM
from bp import rules as S
from bp import backtest as B
from bp import dgu_published as P

pd.set_option("display.width", 160)
pd.set_option("display.max_rows", 200)
pd.set_option("display.float_format", lambda v: f"{v:,.4f}")

DISTS = [("normal", None)] + [(f"t, {d} d.o.f.", d) for d in C.SIM_T_DOF]
markets = {(N, label): SIM.build_market(N, dof=dof) for N in C.SIM_N for label, dof in DISTS}

rows = []
for label, dof in DISTS:
    f = markets[(10, label)].returns[:, 0]
    z = (f - f.mean()) / f.std(ddof=1)
    rows.append({"shocks": label, "excess kurtosis": SIM.excess_kurtosis(f), "months beyond 3 sd (%)": 100 * np.mean(np.abs(z) > 3),
                 "worst month": f.min(), "best month": f.max(),
                 "mean (true 0.0067)": f.mean(), "sd (true 0.0462)": f.std(ddof=1)})
pd.DataFrame(rows).set_index("shocks")
"""),
    md("""
## Expectation 1: the strategies that estimate nothing

1/N and the tangency portfolio held on the full 24,000 months, under each distribution and for each universe. They use no estimates, so the fat tails can only move them through sampling error, and the check is that they stay within two standard errors of their normal-shock values.
"""),
    code("""
rows = []
for N in C.SIM_N:
    ref = {}
    for label, dof in DISTS:
        mkt = markets[(N, label)]
        w = mkt.true_tangency_weights
        sr = {"ew": B.sharpe(pd.Series(mkt.returns.mean(axis=1))), "mv (true)": B.sharpe(pd.Series(mkt.returns @ w))}
        if dof is None:
            ref = sr
        for k, v in sr.items():
            rows.append({"N": N, "rule": k, "shocks": label, "Sharpe": v, "minus normal": v - ref[k],
                         "within check": bool(abs(v - ref[k]) <= C.FAT_TAIL_MOMENT_CHECK_ABS)})
check1 = pd.DataFrame(rows).set_index(["N", "rule", "shocks"])
print(f"expectation 1: {int(check1['within check'].sum())} of {len(check1)} within {C.FAT_TAIL_MOMENT_CHECK_ABS} of the normal-shock value")
check1
"""),
    md("""
## Table 6 under each distribution

The nine cells of notebook 04, run three times: normal shocks (the same table as notebook 04), then 10 and 5 degrees of freedom. About two minutes per run.
"""),
    code("""
grid = {}
t_all = time.time()
for label, dof in DISTS:
    for N in C.SIM_N:
        mkt = markets[(N, label)]
        w_true = mkt.true_tangency_weights
        r_true, r_ew = mkt.returns @ w_true, mkt.returns.mean(axis=1)
        for M in C.SIM_M:
            bts = B.rolling_moments(mkt.returns, S.MOMENT_RULES, window=M)
            row = {"mv (true)": B.sharpe(pd.Series(r_true)), "ew": B.sharpe(pd.Series(r_ew))}
            row.update({k: B.sharpe(bt.oos) for k, bt in bts.items() if k != "ew"})
            grid[(label, N, M)] = row
    print(f"{label:14s} done, {time.time() - t_all:.0f}s so far")
tables = pd.DataFrame(grid).T
tables.index.names = ["shocks", "N", "M"]
for label, _ in DISTS:
    print(label)
    print(tables.loc[label].to_string())
    print()
"""),
    md("""
## Expectation 2: every estimated strategy, every cell, fat-tailed minus normal

A negative number is the direction expected. The count is over the seven estimated strategies, nine cells and two fat-tailed distributions, 126 comparisons.
"""),
    code("""
estimated = [k for k in tables.columns if k not in ("ew", "mv (true)")]
normal = tables.loc["normal"]
diffs = {}
for label, dof in DISTS[1:]:
    d = (tables.loc[label] - normal)[estimated]
    diffs[label] = d
    in_dir = (d <= C.FAT_TAIL_DIRECTION_SLACK)
    print(f"{label}: {int(in_dir.values.sum())} of {in_dir.size} cells in the expected direction; mean change {d.values.mean():+.4f}; largest fall {d.values.min():+.4f}")
    print(d.round(4).to_string())
    print()
"""),
    code("""
print("mean change in Sharpe ratio by window, averaged over rules and N: the loss should be largest at M = 120 and shrink as the window grows")
pd.DataFrame({label: d.groupby(level="M").mean().mean(axis=1) for label, d in diffs.items()})
"""),
    code("""
print("mean change by rule, averaged over cells: which rules fat tails hurt most")
pd.DataFrame({label: d.mean(axis=0) for label, d in diffs.items()})
"""),
    md("""
## Expectation 3: the crossing

Sample-based mean-variance against 1/N, both measured on the same out-of-sample months, over a grid of windows from 120 to 12,000 months. The gap is mean-variance's Sharpe ratio minus 1/N's; the crossing is the first window at which it is not negative. Beside it, the formula's critical window for this market's own S* and S_ew (notebook 04, case 3), which is the same number under every distribution because the moments are the same. About five minutes.
"""),
    code("""
pair = {k: S.MOMENT_RULES[k] for k in ("ew", "mv")}
gap_rows, cross_rows = [], []
t0 = time.time()
for N in C.SIM_N:
    mkt = markets[(N, "normal")]
    w = mkt.true_tangency_weights
    s_star = float(mkt.mu @ w / np.sqrt(w @ mkt.Sigma @ w))
    w_ew = np.full(N, 1.0 / N)
    s_ew = float(mkt.mu @ w_ew / np.sqrt(w_ew @ mkt.Sigma @ w_ew))
    formula = CW.critical_window(N, s_star, s_ew, case=3, m_max=C.SIM_T)
    for label, dof in DISTS:
        R = markets[(N, label)].returns
        gaps = {}
        for M in C.SIM_CROSSING_WINDOWS:
            bts = B.rolling_moments(R, pair, window=M)
            gaps[M] = B.sharpe(bts["mv"].oos) - B.sharpe(bts["ew"].oos)
            gap_rows.append({"N": N, "shocks": label, "M": M, "gap": gaps[M]})
        crossing = next((M for M in C.SIM_CROSSING_WINDOWS if gaps[M] >= 0), None)
        cross_rows.append({"N": N, "shocks": label, "S*": s_star, "S_ew": s_ew, "formula (months)": formula if formula is not None else f"none up to {C.SIM_T:,}",
                           "first window with mv >= 1/N": crossing if crossing is not None else f"none up to {C.SIM_CROSSING_WINDOWS[-1]:,}"})
    print(f"N={N:2d} done, {time.time() - t0:.0f}s so far")
crossing_table = pd.DataFrame(cross_rows).set_index(["N", "shocks"])
crossing_table
"""),
    code("""
print("the gap, mean-variance minus 1/N, by window: negative means 1/N is ahead")
pd.DataFrame(gap_rows).set_index(["N", "shocks", "M"])["gap"].unstack("M").round(4)
"""),
    md("""
## Fat tails with a scale per asset

The fat tails above use one scale factor per month for every asset, so an extreme month multiplies every entry of that month's contribution to the sample covariance by the same number: the level of the estimated covariance moves and its shape, the ratios between its entries, hardly does, and the weights of the paper's strategies depend only on the shape. This section reruns the fat-tailed market with one scale factor per shock series: the factor's shock and each asset's own shock get their own independent scale each month. In a month where one asset's scale is large and another's is small, their estimated variances and their estimated correlations with the other assets move apart, so the shape of the estimated covariance moves as well as its level. The covariance of returns is still exactly the normal market's, because each scale has a mean square of one and the shocks are independent, so expectation 1 and the formula's numbers are unchanged. It reports two comparisons, each at both degrees of freedom: the mean change in Sharpe ratio across the seven estimated strategies and the nine cells, beside the same mean under the common scale, and the mean change of the minimum-variance strategies (min, min-c, g-min-c), whose weights depend on the shape of the covariance and use no means, beside that of the other estimated strategies. Running time: about four minutes, two runs of the grid.
"""),
    code("""
# Fat tails with one scale per shock series.
markets_pa = {(N, label): SIM.build_market(N, dof=dof, common_scale=False) for N in C.SIM_N for label, dof in DISTS[1:]}
grid_pa = {}
t_all = time.time()
for label, dof in DISTS[1:]:
    for N in C.SIM_N:
        mkt = markets_pa[(N, label)]
        w_true = mkt.true_tangency_weights
        r_true, r_ew = mkt.returns @ w_true, mkt.returns.mean(axis=1)
        for M in C.SIM_M:
            bts = B.rolling_moments(mkt.returns, S.MOMENT_RULES, window=M)
            row = {"mv (true)": B.sharpe(pd.Series(r_true)), "ew": B.sharpe(pd.Series(r_ew))}
            row.update({k: B.sharpe(bt.oos) for k, bt in bts.items() if k != "ew"})
            grid_pa[(label, N, M)] = row
    print(f"{label:14s} per-asset scale done, {time.time() - t_all:.0f}s so far")
tables_pa = pd.DataFrame(grid_pa).T
tables_pa.index.names = ["shocks", "N", "M"]

kurt = {label: {"common scale": SIM.excess_kurtosis(markets[(10, label)].returns[:, 3]), "per-asset scale": SIM.excess_kurtosis(markets_pa[(10, label)].returns[:, 3])} for label, _ in DISTS[1:]}
print("excess kurtosis of one asset's return (asset 4 of the 10-asset universe) under each construction:")
print(pd.DataFrame(kurt).T.round(2).to_string())
print()

shape_rules = list(C.FAT_TAIL_SHAPE_RULES)
other_rules = [k for k in estimated if k not in shape_rules]
per_asset_rows = []
for label, dof in DISTS[1:]:
    d_common = diffs[label]
    d_pa = (tables_pa.loc[label] - normal)[estimated]
    row = {"shocks": label, "mean change, common scale": d_common.values.mean(), "mean change, per-asset scale": d_pa.values.mean(),
           "shape rules, per-asset": d_pa[shape_rules].values.mean(), "other rules, per-asset": d_pa[other_rules].values.mean(),
           "cells inside the slack, per-asset": int((d_pa <= C.FAT_TAIL_DIRECTION_SLACK).values.sum()), "largest fall, per-asset": d_pa.values.min()}
    per_asset_rows.append(row)
    print(f"{label}, per-asset scale minus normal, by rule and cell:")
    print(d_pa.round(4).to_string())
    print()
per_asset = pd.DataFrame(per_asset_rows).set_index("shocks")
print(per_asset.round(4).to_string())
print()
print("mean change by rule under the per-asset scale, averaged over cells:")
print(pd.DataFrame({label: (tables_pa.loc[label] - normal)[estimated].mean(axis=0) for label, _ in DISTS[1:]}).round(4).to_string())
"""),
    md("""
## What this notebook established, and what could be wrong

| Expectation | Result | Verdict |
|---|---|---|
| 1. The strategies that estimate nothing keep their Sharpe ratios within 0.013 under fat tails | 18 of 18 | MET |
| 2. Every estimated strategy's Sharpe ratio is no higher under fat tails, slack 0.01 | 125 of 126 comparisons inside the slack; mean change -0.002 at 5 degrees of freedom and +0.002 at 10, both inside the sampling error, so no change in the mean is detected | MET |
| 3. The crossing for 10 assets comes later under fat tails; none for 25 and 50 within 12,000 months | 3,000 months under normal shocks, 4,000 under both fat-tailed markets, against the formula's 4,536; for 25 assets the gap is first not negative at 12,000 months, the last window tested, in every market, by 0.002, against the formula's 17,753; none for 50 | NOT MET as written: the first clause holds, the second fails for 25 assets |

Expectations 1 and 2 are met, expectation 3 in its first clause and not in its second, and the effect is small. Expectation 1: 18 of 18, so the fat-tailed markets are the same market with different tails. Expectation 2: 125 of 126 comparisons inside the slack, and the changes are small. With 5 degrees of freedom no change in the mean of the estimated strategies' Sharpe ratios is detected against the simulation's sampling error of about 0.0065 (mean change -0.002, -0.004 at the 120-month window and 0.000 at 6,000), and the largest single fall, 0.015, is larger than two standard errors of a difference, about 0.013; with 10 degrees of freedom the mean change is +0.002, no change in the mean is detected either, and the one cell of 126 outside the slack of 0.01 is a rise of 0.010. Expectation 3: for 10 assets the crossing is at 3,000 months under normal shocks and at 4,000 under both fat-tailed markets, against the formula's 4,536. The crossing is known only to the nearest window tested (the windows were 120, 240, 360, 600, 1,000, 2,000, 3,000, 4,000, 6,000, 9,000 and 12,000 months), and the gap between mean-variance and 1/N at 3,000 months under normal shocks is 0.0003, inside the sampling error, so no change in the crossing is detected. For 25 assets the gap is first not negative at 12,000 months, the last window tested, in every market: +0.0020 under normal shocks, +0.0021 and +0.0018 under t shocks with 10 and 5 degrees of freedom, against the formula's 17,753 months. The notebook's rule, which calls a gap of +0.0003 at 3,000 months the crossing for 10 assets, calls this the crossing for 25, so the second clause of the expectation fails. For 50 assets there is none within 12,000 months, as the formula says. On this grid the simulated crossing is defined by the sign of a gap inside the sampling error, so it is not a detected crossing: at 12,000 months no difference between the two strategies is detected for 25 assets (gaps 0.0018 to 0.0021 against a sampling error of about 0.009 for a Sharpe ratio measured on 12,000 months), and none for 10 assets at 3,000 months (0.0003).

The effect is small for two reasons, one about the estimated means and one about the estimated covariances.

The means. Every strategy that uses expected returns estimates them as the average return of each asset over the 120 months in the window. An average computed from 120 months is itself uncertain, because a different 120 months would give a different average. The size of that uncertainty is called the standard error, and it equals the standard deviation of the monthly returns divided by the square root of the number of months. For an asset whose monthly returns have a standard deviation of 5%, the standard error of its 120-month average is 5% divided by the square root of 120, about 0.46% a month. This formula contains only the standard deviation and the number of months; the shape of the distribution does not enter it. The fat-tailed market was built with the same standard deviations as the normal market, so every estimated mean in it is exactly as uncertain as under normal shocks: 0.46% a month in the example, under both distributions. Notebook 04 showed that the uncertainty in the means accounts for nearly all of the cost of estimation (3,087 of the 3,239 months of the critical window for 25 assets). The part of the problem that matters most is therefore untouched by the fat tails. In the proposition this is the case-1 term, N divided by M, which holds for any distribution with a finite variance; only the two covariance terms, k and h, were derived under normality.

The covariances. The sample covariance between two assets is the average, over the window, of the product of their two deviations from their means. A month in which both assets move five standard deviations contributes 25 times as much to that average as a month in which both move one standard deviation, so fat tails do make the sample covariance noisier. In this market, however, one scale factor multiplies every asset's shock in a given month. An extreme month therefore multiplies every entry of that month's contribution by the same number. This raises or lowers the whole estimated covariance matrix together and leaves the ratios between its entries almost unchanged, and the strategies use only those ratios. The mean-variance weights, for example, are the inverse of the covariance matrix times the vector of means, rescaled so that the weights sum to one: if every entry of the covariance matrix is doubled, the product is halved and the rescaling undoes the halving, so the weights do not change. The minimum-variance weights behave the same way. For the constrained mean-variance strategies the level of the covariance enters through the risk penalty, and the table shows that the effect is small there too. Fat tails of this kind therefore change the estimated level of risk and leave the estimated weights almost where they were, and the Sharpe ratio of a strategy depends on its weights.

Together: the inputs that carry most of the cost, the means, are exactly as uncertain as under normal shocks, and the inputs that became noisier, the covariances, became noisier in a way the weights hardly respond to. The paper's conclusion therefore does not depend on the normality assumption.

With a scale per asset no change in the Sharpe ratios is detected (mean change +0.0011 at 10 degrees of freedom and -0.0000 at 5, and +0.0017 and -0.0022 under the common scale; the minimum-variance strategies +0.0015 and +0.0013 and the other estimated strategies +0.0007 and -0.0010), and every one of the 126 cells is inside the slack. Two things explain the result. First, the size. Notebook 04 measured how much a Sharpe ratio moves between draws of the same market: a range of 0.01 to 0.02 for a strategy near 0.13. Every number in the per-asset table is smaller than that, as is every number in the common-scale table, so neither construction produces an effect that one draw can read: at two standard errors, about 0.013, no difference between the two constructions can be told apart from noise. Second, the shape. An asset's return is the factor part plus its own part, and with independent scales the two parts are rarely extreme in the same month, so the asset's own return has thinner tails under the per-asset construction than under the common one: the excess kurtosis of one asset's return is 0.68 against 1.02 at 10 degrees of freedom and 3.03 against 3.70 at 5. The construction that moves the shape of the estimated covariance more also feeds each estimate fewer extreme months, and the two effects offset in the sample covariance. What stands is a stronger form of the result above: with fat tails that hit all assets at once and with fat tails that hit them separately, no change in the estimated strategies' mean Sharpe ratio is detected against the simulation's sampling error.

**What this notebook does not settle.**

- The months in this market are still independent of one another: the volatility of one month says nothing about the next. In real markets volatility comes in waves, and turbulent months follow turbulent months. Under that pattern a covariance estimated from the last 120 months is wrong in a known direction for the month ahead, because the window averages over calm and stormy months while the next month belongs to whichever regime the market is in now. Notebook 06 builds a market with that pattern and repeats this notebook's three expectations on it.
- In this market the same scale factor multiplies every asset's shock in a given month, so an extreme month moves all assets together. A covariance matrix carries two kinds of information: the overall level of risk (how large the variances are) and the pattern of relative risk (which assets are more volatile than which others, and how strongly each pair moves together). A common scale changes the level and leaves the pattern almost intact, and the previous paragraph showed that the strategies' weights depend only on the pattern. A market in which each asset has its own scale factor each month changes the pattern as well: in a month where one asset's scale is large and another's is small, their estimated variances and their estimated correlations with the other assets move apart. The section with a scale per asset ran that market and found no larger loss; the paragraph on it above says why, and the limit is closed for this calibration.
- The fat tails here are symmetric. The scale factor multiplies the shock whatever its sign, so an extreme month is as likely to be an extreme gain as an extreme loss. In real markets extreme losses are more common than extreme gains of the same size. A one-sided version would need a different construction and is not run.
- Every number in this notebook comes from one draw of each market, that is, from one 24,000-month simulated history per distribution, all built from the same seed. A different seed would give slightly different Sharpe ratios for every strategy with nothing else changed. Notebook 04 measured how much a Sharpe ratio moves between draws by building its market eight more times: for a strategy with a Sharpe ratio near 0.13, the eight values spread over a range of about 0.01 to 0.02. That repetition was not done here, because it would cost eight further runs of the whole grid. A difference of about 0.005 between two cells of the tables above is therefore of the size that a change of seed alone produces, and it should not be read as an effect of the tails. The averages over many cells, and the counts in the three expectations, are the informative numbers.
"""),
]

# ---------------------------------------------------------------------------
# 06: beyond the paper, volatility that changes through time
# ---------------------------------------------------------------------------

NB06 = [
    md("""
# 06. Beyond the paper: volatility that changes through time

**Terms used in this notebook.**

| Term | Meaning |
|---|---|
| Risk-free rate | the return on a one-month US Treasury bill |
| Excess return | a return minus the risk-free rate over the same month |
| Sharpe ratio | the average monthly excess return divided by the standard deviation of the excess return; the reward earned per unit of risk taken |
| Rolling estimation window | the M months of past returns a strategy sees when it forms its weights, 120 here, moved forward one month at a time |
| Backtesting | moving the rolling estimation window forward one month at a time, forming the weights, and recording the return of the month after the window; one such run is a backtest |
| Out-of-sample | measured on months the strategy had not seen when it formed its weights |
| In-sample | measured on the same months that were used to form the weights |
| Estimation error | the difference between a mean or covariance estimated from a window and its true value |
| Tangency portfolio | the mix of risky assets with the highest Sharpe ratio when the true means and covariances are known |
| Critical window | the window length at which sample-based mean-variance starts to beat 1/N on average |
| Factor | a return series that moves many assets at once, for example the return of the whole market; the Fama-French factors SMB and HML are the returns of small firms over large ones and of cheap firms over expensive ones |
| Beta | how much an asset moves with the factor |
| Alpha | the part of an asset's expected return that its beta on the factor does not explain, zero in this simulation |
| Idiosyncratic | an asset's own noise, unrelated to the factor |
| Simulated history | the 24,000 months of returns the simulation produces |
| Seed | the number that fixes the random numbers a simulation uses; the same seed gives the same random numbers |
| Draw | one simulated history, produced from one seed |
| Standard error | the uncertainty of an estimate; for an average over M months it is the standard deviation of the months divided by the square root of M |
| Fat tails | extreme months more frequent and more extreme than a normal distribution allows |
| Kurtosis | a measure of how heavy the tails of a distribution are; excess kurtosis is zero for the normal distribution |
| Student-t | a fat-tailed relative of the normal distribution |
| Degrees of freedom | the Student-t's tail parameter, fewer meaning fatter tails |
| Crossing | in the simulation, the first window tested at which mean-variance's out-of-sample Sharpe ratio reaches 1/N's |
| Slack | the allowance of 0.01 within which a comparison still counts as in the expected direction |
| Volatility clustering | volatility that persists from month to month, so that a turbulent month is usually followed by another. GARCH(1,1): the standard model of volatility clustering, in which next month's variance is a constant plus a weight times this month's squared shock plus a weight times this month's variance |
| Persistence | the sum of the two GARCH weights, which sets how slowly a volatility shock fades |
| Autocorrelation | the correlation of a series with its own value one month earlier |
| Regime | a stretch of months with a similar level of volatility |
| Leverage effect | volatility rising more after a fall than after a rise of the same size |
| Oracle | a strategy given the truth it could never know in practice, run to find the ceiling on what knowing it would be worth |
| Unconditional | the long-run average of a variance or correlation |
| Conditional | its value in a given month, given what is known then |
| Bayes-Stein | the strategy of Jorion (1986) that pulls each estimated mean towards one common value; this pulling is called shrinkage |
| Minimum variance | the strategy that holds the fully invested portfolio with the lowest variance and uses no expected returns |

**What this notebook does.** The formula and the simulation of notebook 04 assume normally distributed returns and independent months. Notebook 05 relaxed the first assumption and found that it changes little. This notebook relaxes the second. It reruns the Table 6 simulation with volatility that clusters through time, with the unconditional means and covariances held exactly where they were, the same seed, and nothing else changed. The paper has no table for this, so three expectations were written in `constants.py` before the run, and each is reported as a count of cells.

**Volatility clustering.** In real markets volatility comes in waves. A turbulent month is usually followed by another turbulent month, calm stretches last for years, and after a crash the daily swings stay about twice their usual size for a year. Mandelbrot described it in 1963: large changes tend to be followed by large changes, of either sign. The paper's simulated market has no such memory; every month's volatility is the same as every other's. Clustering affects estimation differently from fat tails: fat tails make an estimate noisy, and clustering makes it wrong in a known direction. A 120-month average of a volatility that moves is the average of the regimes inside the window, and the month ahead belongs to the current regime. If the market has just turned turbulent, every covariance in the window understates next month's risk. If the market factor's volatility rises while the assets' own noise does not, the correlations between assets rise with it, as they do in a crisis, so the window's correlations are also too low, and the minimum-variance portfolio built from them is the wrong portfolio for the month ahead.

**How the clustering is built.** The standard model is GARCH(1,1) (Bollerslev 1986). Next month's variance is a constant, plus alpha times this month's squared shock, plus beta times this month's variance. The two weights are called alpha and beta in the GARCH literature, and they have nothing to do with the alpha and beta of the factor model. Alpha, here 0.10, sets how much a surprise raises volatility; beta, here 0.85, sets how slowly the rise fades; their sum, 0.95, is the persistence, and half of a volatility shock is still present thirteen months later. The constant is chosen so that the long-run variance is exactly the normal market's. The factor's shock and each asset's own shock follow separate processes driven by their own past, so the factor can be turbulent while an asset's own noise is quiet, and the correlations move. The normal shocks are the same draws as notebook 04's from the same seed, each multiplied by its month's volatility multiplier, so the two markets are paired shock for shock. Clustering produces an excess kurtosis of about 0.8, between the two levels of notebook 05; the shocks are otherwise normal.

**What I expect to see, written before the run.** First, the construction check: 1/N and the tangency portfolio, which estimate nothing, keep their full-sample Sharpe ratios to within 0.013. Second, the direction: in every cell of the Table 6 grid, every estimated strategy's Sharpe ratio is no higher under clustering than in the normal market, with a slack of 0.01; this time the loss is expected to be visible, and largest for the strategies whose weights depend on the shape of the covariance, minimum variance and its constrained versions, because the shape now moves. Third, the crossing: for 10 assets, the window at which mean-variance draws level with 1/N comes later than in the normal market; for 25 and 50, none within 12,000 months under either market. Two descriptive checks sit beside them: the autocorrelation of the factor's squared return, which the GARCH formula puts at 0.18 and which is zero in the normal market, and the true correlation between assets in the calmest and the stormiest months. Running time: about eight minutes.
"""),
    md("""
## Modules

The modules of notebook 05; `simulate` gains the GARCH option, the volatility recursion and an autocorrelation function.
"""),
    code("""
import os
os.makedirs("src/bp", exist_ok=True)
open("src/bp/__init__.py", "w").close()
"""),
    writefile("constants.py"),
    writefile("dgu_published.py"),
    writefile("rules.py"),
    writefile("backtest.py"),
    writefile("critical_window.py"),
    writefile("simulate.py"),
    md("""
## What volatility clustering looks like

The factor's monthly return under both markets, from the same seed. The autocorrelation of squared returns is the standard measure of clustering: a large squared return this month predicts a large one next month. The last two columns are the construction check on the mean and the standard deviation.
"""),
    code("""
import sys
sys.path.insert(0, "src")
import time
import numpy as np
import pandas as pd
from bp import constants as C
from bp import critical_window as CW
from bp import simulate as SIM
from bp import rules as S
from bp import backtest as B
from bp import dgu_published as P

pd.set_option("display.width", 160)
pd.set_option("display.max_rows", 200)
pd.set_option("display.float_format", lambda v: f"{v:,.4f}")

MARKETS = [("normal", False), ("clustered volatility", True)]
markets = {(N, label): SIM.build_market(N, garch=g) for N in C.SIM_N for label, g in MARKETS}
a, b = C.SIM_GARCH_ALPHA, C.SIM_GARCH_BETA
print(f"GARCH(1,1) with alpha {a}, beta {b}: persistence {a + b:.2f}, half-life of a volatility shock {np.log(0.5) / np.log(a + b):.1f} months, "
      f"autocorrelation of squared shocks {a * (1 - a * b - b**2) / (1 - 2 * a * b - b**2):.3f}, excess kurtosis {6 * a**2 / (1 - b**2 - 2 * a * b - 3 * a**2):.2f}")

rows = []
for label, g in MARKETS:
    f = markets[(10, label)].returns[:, 0]
    d = f - f.mean()
    z = d / f.std(ddof=1)
    rows.append({"market": label, "autocorrelation of squared return, lag 1": SIM.autocorrelation(d**2, 1),
                 "lag 12": SIM.autocorrelation(d**2, 12), "excess kurtosis": SIM.excess_kurtosis(f),
                 "months beyond 3 sd (%)": 100 * np.mean(np.abs(z) > 3),
                 "mean (true 0.0067)": f.mean(), "sd (true 0.0462)": f.std(ddof=1)})
pd.DataFrame(rows).set_index("market")
"""),
    md("""
## The target moves

In the clustered market the true covariance of any month is known, because the volatility multipliers are. The table takes the 10-asset universe and compares the calmest tenth of months (lowest factor volatility) with the stormiest tenth: the factor's annualised volatility, the true average correlation between the nine assets, and the true minimum-variance weight on the factor asset. In the normal market all three are constant. A strategy that averages 120 months of history estimates the middle row while the market is in the first or the last.
"""),
    code("""
def true_sigma(mkt, t):
    sf2 = (C.SIM_FACTOR_SD_ANNUAL**2 / 12.0) * (mkt.scales[t, 0] ** 2 if mkt.scales is not None else 1.0)
    idio = mkt.idio_var * (mkt.scales[t] ** 2 if mkt.scales is not None else 1.0)
    return sf2 * np.outer(mkt.betas, mkt.betas) + np.diag(idio)

def describe(mkt, months):
    corrs, w_factor, vol = [], [], []
    for t in months:
        Sg = true_sigma(mkt, t)
        sd = np.sqrt(np.diag(Sg))
        R = Sg / np.outer(sd, sd)
        off = R[1:, 1:][~np.eye(mkt.N - 1, dtype=bool)]
        corrs.append(off.mean())
        w = np.linalg.solve(Sg, np.ones(mkt.N)); w = w / w.sum()
        w_factor.append(w[0])
        vol.append(np.sqrt(Sg[0, 0] * 12))
    return {"factor volatility, annualised": np.mean(vol), "true average correlation between assets": np.mean(corrs), "true minimum-variance weight on the factor": np.mean(w_factor)}

g10 = markets[(10, "clustered volatility")]
order = np.argsort(g10.scales[:, 0])
tenth = len(order) // 10
rows = {"normal market, every month": describe(markets[(10, "normal")], [0]),
        "clustered, calmest tenth of months": describe(g10, order[:tenth]),
        "clustered, all months (average)": describe(g10, np.arange(0, len(order), 10)),
        "clustered, stormiest tenth of months": describe(g10, order[-tenth:])}
pd.DataFrame(rows).T
"""),
    md("""
## Expectation 1: the strategies that estimate nothing
"""),
    code("""
rows = []
for N in C.SIM_N:
    ref = {}
    for label, g in MARKETS:
        mkt = markets[(N, label)]
        w = mkt.true_tangency_weights
        sr = {"ew": B.sharpe(pd.Series(mkt.returns.mean(axis=1))), "mv (true)": B.sharpe(pd.Series(mkt.returns @ w))}
        if not g:
            ref = sr
        for k, v in sr.items():
            rows.append({"N": N, "rule": k, "market": label, "Sharpe": v, "minus normal": v - ref[k],
                         "within check": bool(abs(v - ref[k]) <= C.FAT_TAIL_MOMENT_CHECK_ABS)})
check1 = pd.DataFrame(rows).set_index(["N", "rule", "market"])
print(f"expectation 1: {int(check1['within check'].sum())} of {len(check1)} within {C.FAT_TAIL_MOMENT_CHECK_ABS} of the normal-market value")
check1
"""),
    md("""
## Table 6 under both markets

About two minutes each.
"""),
    code("""
grid = {}
t_all = time.time()
for label, g in MARKETS:
    for N in C.SIM_N:
        mkt = markets[(N, label)]
        w_true = mkt.true_tangency_weights
        r_true, r_ew = mkt.returns @ w_true, mkt.returns.mean(axis=1)
        for M in C.SIM_M:
            bts = B.rolling_moments(mkt.returns, S.MOMENT_RULES, window=M)
            row = {"mv (true)": B.sharpe(pd.Series(r_true)), "ew": B.sharpe(pd.Series(r_ew))}
            row.update({k: B.sharpe(bt.oos) for k, bt in bts.items() if k != "ew"})
            grid[(label, N, M)] = row
    print(f"{label:22s} done, {time.time() - t_all:.0f}s so far")
tables = pd.DataFrame(grid).T
tables.index.names = ["market", "N", "M"]
for label, _ in MARKETS:
    print(label)
    print(tables.loc[label].to_string())
    print()
"""),
    md("""
## Expectation 2: every estimated strategy, every cell, clustered minus normal

A negative number is the direction expected. 63 comparisons: seven estimated strategies, nine cells.
"""),
    code("""
estimated = [k for k in tables.columns if k not in ("ew", "mv (true)")]
d = (tables.loc["clustered volatility"] - tables.loc["normal"])[estimated]
in_dir = (d <= C.FAT_TAIL_DIRECTION_SLACK)
print(f"{int(in_dir.values.sum())} of {in_dir.size} cells in the expected direction; mean change {d.values.mean():+.4f}; largest fall {d.values.min():+.4f}; largest rise {d.values.max():+.4f}")
d.round(4)
"""),
    code("""
print("mean change by window, averaged over rules and N")
print(d.groupby(level="M").mean().mean(axis=1).round(4).to_string())
print()
print("mean change by rule, averaged over cells")
print(d.mean(axis=0).round(4).to_string())
"""),
    md("""
## Expectation 3: the crossing

As in notebook 05: mean-variance against 1/N on the same out-of-sample months over a grid of windows, with the formula's critical window for this market's S* and S_ew beside it. About three minutes.
"""),
    code("""
pair = {k: S.MOMENT_RULES[k] for k in ("ew", "mv")}
gap_rows, cross_rows = [], []
t0 = time.time()
for N in C.SIM_N:
    mkt = markets[(N, "normal")]
    w = mkt.true_tangency_weights
    s_star = float(mkt.mu @ w / np.sqrt(w @ mkt.Sigma @ w))
    w_ew = np.full(N, 1.0 / N)
    s_ew = float(mkt.mu @ w_ew / np.sqrt(w_ew @ mkt.Sigma @ w_ew))
    formula = CW.critical_window(N, s_star, s_ew, case=3, m_max=C.SIM_T)
    for label, g in MARKETS:
        R = markets[(N, label)].returns
        gaps = {}
        for M in C.SIM_CROSSING_WINDOWS:
            bts = B.rolling_moments(R, pair, window=M)
            gaps[M] = B.sharpe(bts["mv"].oos) - B.sharpe(bts["ew"].oos)
            gap_rows.append({"N": N, "market": label, "M": M, "gap": gaps[M]})
        crossing = next((M for M in C.SIM_CROSSING_WINDOWS if gaps[M] >= 0), None)
        cross_rows.append({"N": N, "market": label, "S*": s_star, "S_ew": s_ew,
                           "formula (months)": formula if formula is not None else f"none up to {C.SIM_T:,}",
                           "first window with mv >= 1/N": crossing if crossing is not None else f"none up to {C.SIM_CROSSING_WINDOWS[-1]:,}"})
    print(f"N={N:2d} done, {time.time() - t0:.0f}s so far")
pd.DataFrame(cross_rows).set_index(["N", "market"])
"""),
    code("""
print("the gap, mean-variance minus 1/N, by window: negative means 1/N is ahead")
pd.DataFrame(gap_rows).set_index(["N", "market", "M"])["gap"].unstack("M").round(4)
"""),
    md("""
## Why the effect is small: what perfect knowledge would be worth

In the clustered market the true covariance of every month is known, so two ceilings can be computed. First, a minimum-variance strategy that knew the current covariance exactly and re-solved its weights every month, against the same strategy holding the fixed weights of the unconditional covariance: the most that any relative-weight strategy could gain from tracking the regime. Second, the factor itself scaled up and down by the inverse of its current variance, normalised to the same average exposure, against the factor held fixed: the gain from changing the size of the whole position while its composition stays fixed. The paper's strategies are all of the first kind; they decide how to split wealth between assets and stay fully invested.
"""),
    code("""
def sr(x):
    return float(np.mean(x) / np.std(x, ddof=1))

sf2 = C.SIM_FACTOR_SD_ANNUAL**2 / 12.0
rows = []
for N in C.SIM_N:
    g = markets[(N, "clustered volatility")]
    w_fixed = np.linalg.solve(g.Sigma, np.ones(N)); w_fixed = w_fixed / w_fixed.sum()
    r_fixed = g.returns @ w_fixed
    r_oracle = np.empty(len(g.returns)); moved = np.empty(len(g.returns))
    for t in range(len(g.returns)):
        w = np.linalg.solve(true_sigma(g, t), np.ones(N)); w = w / w.sum()
        r_oracle[t] = w @ g.returns[t]
        moved[t] = np.abs(w - w_fixed).sum()
    f = g.returns[:, 0]
    cond_var = sf2 * g.scales[:, 0] ** 2
    lev = 1.0 / cond_var; lev = lev / lev.mean()
    rows.append({"N": N, "min-var, fixed weights from the unconditional covariance": sr(r_fixed),
                 "min-var, weights from the true covariance of each month": sr(r_oracle),
                 "average total weight change between the two": moved.mean(),
                 "factor held fixed": sr(f), "factor scaled by 1 / its current variance": sr(lev * f)})
pd.DataFrame(rows).set_index("N")
"""),
    md("""
## What this notebook established, and what could be wrong

| Expectation | Result | Verdict |
|---|---|---|
| 1. The strategies that estimate nothing keep their Sharpe ratios within 0.013 under clustering | 12 of 12 | MET |
| 2. Every estimated strategy's Sharpe ratio is no higher under clustering, slack 0.01, with a visible loss expected | 63 of 63 inside the slack; mean change +0.0015, inside the sampling error, so the loss the expectation predicted is not detected | MET as written, wrong in substance |
| 3. The crossing for 10 assets comes later than in the normal market; none for 25 and 50 | 3,000 to 4,000 months, one step of the grid; for 25 assets the gap is first not negative at 12,000 months, the last window tested, in both markets, by 0.001 to 0.002, against the formula's 17,753; none for 50 | NOT MET as written: the first clause holds, the second fails for 25 assets |

Expectations 1 and 2 are met as written, and expectation 3 in its first clause and not in its second. The second one predicted a visible loss, and no loss appears. The construction check: 12 of 12. The direction: 63 of 63 comparisons inside the slack, and the average change is +0.0015; the strategies that depend on the shape of the covariance (minimum variance and its constrained versions) change by +0.001 to +0.002, and the only change beyond two standard errors of a difference, about 0.013, is a fall of 0.016 for mean-variance and Bayes-Stein at the 120-month window on 50 assets. The crossing for 10 assets is at 3,000 months in the normal market and 4,000 under clustering, one step of the grid, with the gap at 3,000 months within 0.001 of zero either way, so no change in the crossing is detected. For 25 assets the gap is first not negative at 12,000 months, the last window tested, in both markets, +0.0020 in the normal market and +0.0009 under clustering, against the formula's 17,753, so the second clause of the expectation fails, as in notebook 05; for 50 assets there is none. On this grid the simulated crossing is defined by the sign of a gap inside the sampling error, so it is not a detected crossing: at 12,000 months no difference between the two strategies is detected for 25 assets (gaps 0.0009 and 0.0020 against a sampling error of about 0.009 for a Sharpe ratio measured on 12,000 months), and none for 10 assets at 3,000 months (within 0.001 of zero). Under volatility that clusters at textbook strength, with the true correlation between assets moving from 0.31 in the calmest tenth of months to 0.59 in the stormiest, no change in the estimated strategies' mean Sharpe ratio is detected against the simulation's sampling error.

The oracle table explains the result. The paper's strategies decide how to split a fixed sum between the assets, with all of it invested at every date. Two investors run minimum variance in the clustered market. The first holds one set of weights for all 2,000 years, the weights that are best on average. The second knows each month's true covariance in advance, recomputes the weights every month and moves 0.6 to 0.8 of the portfolio to follow them. The study runs no test of the difference between the two investors' Sharpe ratios (the second's minus the first's, +0.003 to +0.005 on the same simulated months). This is the most that perfect knowledge of changing risk can be worth to a strategy that only decides the split. A strategy that estimates the covariance from 120 noisy months cannot come near that ceiling, so no loss could show. The ceiling is low because the Sharpe ratio changes very little when the weights move a little away from the best ones; the loss grows with the square of the error in the weights. A two-asset example shows the size of the effect. Two assets have the same expected return, the same volatility and no correlation, so the best split is 50/50. A 60/40 split has a Sharpe ratio 2% lower than the best one, a 70/30 split 7% lower, and a 90/10 split 22% lower. Being ten points off costs almost nothing, and only a large error costs much. The same fact lets 1/N do well throughout this project: its weights are wrong, and they are not wrong enough to matter.

A third investor holds only the factor and changes how much of it she holds: half the usual position in the stormiest months, more than usual in the calmest, so that the risk she carries is the same from month to month. In this market the factor's expected return does not change with its volatility, so she keeps the return and sheds the risk. The study runs no test of the difference between her Sharpe ratio and that of holding the factor fixed (+0.010 on the same simulated months). Predictable volatility pays in the size of the whole position. None of the paper's strategies can collect this gain, because all of them are fully invested at every date and decide only how to divide the money. The second study in this series, volatility-managed portfolios, is about the strategy that does.

The paper's conclusion therefore depends on neither assumption of notebook 04. Fat tails of the same variance leave the means exactly as noisy as under normal shocks (notebook 05); volatility clustering moves the best weights, and no test of the resulting change in Sharpe ratio is run (this notebook).

**What this notebook does not settle.**

- The clustering here is symmetric: a large gain raises next month's volatility exactly as much as a large loss of the same size, because the GARCH recursion uses the squared shock and the square has no sign. In real markets a loss raises volatility more than a gain does (the leverage effect), so turbulent periods follow falls more than rises; this market has no such asymmetry, and building one would need a different recursion, which this study does not run.
- In this market the correlations between assets move for one reason only: when the factor's volatility rises relative to the assets' own volatility, more of each asset's movement is the common movement, so the correlations rise. In real markets correlations also change for reasons that have nothing to do with the factor's volatility, for example when investors sell many assets at once in a crisis. The portfolios that notebooks 08 and 09 read from risk-models-for-index-tracking are built on the industries' co-movement as measured from their returns, with no model of why it moves.
- The GARCH parameters, alpha 0.10 and beta 0.85, were fixed before the run and no others were tried, so the result holds for clustering of textbook strength and says nothing about stronger or weaker clustering; a sweep of parameters after the result would be tuning, and is not run.
- Every number comes from one draw of each market, as in notebook 05, so a difference of about 0.005 between two cells is of the size that a change of seed alone produces.
"""),
]

# ---------------------------------------------------------------------------
# 07: the replication extended to the latest month
# ---------------------------------------------------------------------------

NB07 = [
    md("""
# 07. The same test on twenty-one more years of data

**Terms used in this notebook.**

| Term | Meaning |
|---|---|
| Risk-free rate | the return on a one-month US Treasury bill, the closest thing to a return with no risk |
| Excess return | a return minus the risk-free rate over the same month |
| Sharpe ratio | the average monthly excess return divided by the standard deviation of the excess return; the reward earned per unit of risk taken |
| Certainty-equivalent return (CEQ) | the average return minus half the variance (times a risk aversion of one); the sure monthly return an investor would accept in place of the risky one |
| Turnover | the fraction of the portfolio bought and sold at a rebalance, summed over the assets; a turnover of 0.02 means that 2% of the portfolio changes hands in the month |
| Rolling estimation window | the M months of past returns a strategy sees when it forms its weights, 120 here, moved forward one month at a time |
| Backtesting | moving the rolling estimation window forward one month at a time, forming the weights, and recording the return of the month after the window; one such run is a backtest |
| Out-of-sample | measured on months the strategy had not seen when it formed its weights |
| In-sample | measured on the same months that were used to form the weights |
| Estimation error | the difference between a mean or covariance estimated from a window and its true value |
| Tolerance | the accepted range within which a computed number counts as matching the published one, 0.03 for a Sharpe ratio and 25% for turnover |
| Gated | said of a cell the tolerance applies to |
| Verdict | pass or MISS for a gated cell |
| Vintage | the version of Ken French's files on the download date, named by the release of the CRSP database they were built from (202607 is the July 2026 release) |
| Provenance | the record of what was downloaded, when, with its checksum and vintage |
| Factor | a return series that moves many assets at once, for example the return of the whole market; the Fama-French factors SMB and HML are the returns of small firms over large ones and of cheap firms over expensive ones |
| Upper bound | the Sharpe ratio a mean-variance investor would earn with no estimation error, from a strategy estimated on the whole sample and judged on the same sample |
| Standard error | the uncertainty of an estimate; for an average over M months it is the standard deviation of the months divided by the square root of M |
| P-value | the probability of a difference at least as large as the one observed if the two strategies were equally good; below 0.05 the difference is unlikely to be chance |
| Jobson-Korkie | the standard test of whether two Sharpe ratios measured on the same months differ; its result is reported as a p-value |
| Delta method | a standard way to obtain a standard error for a quantity built from means and variances, used for the CEQ |
| Sub-period | a slice of the out-of-sample months of one backtest; the weights at each date are the same whichever period they are reported in |
| Bayes-Stein | the strategy of Jorion (1986) that pulls each estimated mean towards one common value; this pulling is called shrinkage |
| Minimum variance | the strategy that holds the fully invested portfolio with the lowest variance and uses no expected returns |
| Tangency portfolio | the mix of risky assets with the highest Sharpe ratio when the true means and covariances are known |
| Critical window | the window length at which sample-based mean-variance starts to beat 1/N on average |

**What this notebook does.** The paper's sample ends in November 2004. French's files run to the present, so the nine strategies of notebooks 02 and 03 can be run through the same backtest on every month from July 1963 to August 2026, the end of the study's sample, and the measures reported for three periods: the paper's own out-of-sample period (1973-07 to 2004-11, which reproduces notebooks 02 and 03), the months since the paper (from 2004-12, every one of them out of sample for a window that began 120 months earlier), and the whole period. No published number exists for the new months, so four expectations were written in `constants.py` before the run, each reported as a count.

**Why it comes seventh.** A replication that matches the paper's numbers on the paper's sample shows that the code is right. It does not show that the paper's conclusion holds beyond its sample, and the twenty-one years since 2004 include 2008 and 2020. Notebooks 04 to 06 say what to expect. The formula puts the critical window for the US calibration in the thousands of months, and the new period adds about 260. The simulations say the ranking does not depend on normal returns or on independent months. The expectation is therefore no change, and this notebook checks it on the data.

**What I expect to see, written before the run.** First, count first: every dataset has a return for every month from 1963-07 to 2026-08, the four datasets end in the same month, and the number of months is printed and recorded. Second, the paper's reading of Table 3 holds on the whole period: each short-sale-constrained strategy has a higher out-of-sample Sharpe ratio than its unconstrained version on every dataset, twelve comparisons. Third, sample-based mean-variance is below 1/N on every dataset in the new period and in the whole period, eight cells. Fourth, the number of cells in the new period in which a strategy beats 1/N with a Jobson-Korkie p-value below 0.05 (two-sided, the study's convention throughout) is reported; on about 260 months the standard error of one Sharpe ratio is about 0.06, so few or none are expected, and none would be claimed as a finding. Running time: about four minutes.
"""),
    md("""
## Modules

The modules of notebooks 02 and 03, unchanged except that `backtest` gains `subperiod`, which restricts a finished backtest to a range of out-of-sample months.
"""),
    code("""
import os
os.makedirs("src/bp", exist_ok=True)
open("src/bp/__init__.py", "w").close()
"""),
    writefile("constants.py"),
    writefile("french_loader.py"),
    writefile("dgu_published.py"),
    writefile("datasets.py"),
    writefile("rules.py"),
    writefile("backtest.py"),
    writefile("compare.py"),
    md("""
## Count first: the extended sample on today's vintage

The datasets are built with no end date, so they run to the last month every file carries. The first cell asserts the counts in expectation 1 and prints them, and records the vintage.
"""),
    code("""
import sys
sys.path.insert(0, "src")
import numpy as np
import pandas as pd
from bp import constants as C
from bp import french_loader as fl
from bp import datasets as D
from bp import rules as S
from bp import backtest as B
from bp import compare as CMP
from bp import dgu_published as P

pd.set_option("display.width", 180)
pd.set_option("display.max_rows", 200)
pd.set_option("display.max_columns", 30)
pd.set_option("display.float_format", lambda v: f"{v:,.4f}")

data = D.build_all(start=C.DGU_SAMPLE_START, end=None)
ends = {name: R.index[-1] for name, R in data.items()}
lengths = {name: len(R) for name, R in data.items()}
assert len(set(ends.values())) == 1, f"the datasets end in different months: {ends}"
assert len(set(lengths.values())) == 1, f"the datasets have different lengths: {lengths}"
for name, R in data.items():
    full = pd.period_range(R.index[0], R.index[-1], freq="M")
    assert len(R) == len(full), f"{name}: {len(full) - len(R)} months missing inside the sample"
    assert not R.isna().any().any()
    assert R.shape[1] == C.DGU_DATASETS[name]["N"]
LAST = next(iter(ends.values()))
T = next(iter(lengths.values()))
records = [fl.download(key) for key in ("factors3", "momentum", "ind10", "size_bm25")]
fl.write_provenance(records)
print(f"sample {C.DGU_SAMPLE_START} to {LAST}: {T} months per dataset, {T - C.DGU_ESTIMATION_WINDOW} out of sample")
print(f"paper's out-of-sample period: {pd.Period(C.DGU_SAMPLE_START, 'M') + C.DGU_ESTIMATION_WINDOW} to {C.DGU_SAMPLE_END}, {C.DGU_EXPECTED_OOS} months")
new_months = (LAST - pd.Period(C.EXTENDED_NEW_PERIOD_START, "M")).n + 1
print(f"new period: {C.EXTENDED_NEW_PERIOD_START} to {LAST}, {new_months} months")
print("vintage:", "; ".join(sorted({r["vintage_line"] for r in records})), "(provenance written to", C.PROVENANCE_FILE + ")")
"""),
    md("""
## Run the nine strategies once, over the whole sample

One backtest per strategy and dataset; the three periods are slices of the same out-of-sample series, so the paper's period reproduces notebooks 02 and 03 exactly.
"""),
    code("""
import time
ORDER = list(C.DGU_RULES)
PERIODS = {
    "paper (1973-07 to 2004-11)": (str(pd.Period(C.DGU_SAMPLE_START, "M") + C.DGU_ESTIMATION_WINDOW), C.DGU_SAMPLE_END),
    f"new ({C.EXTENDED_NEW_PERIOD_START} to {LAST})": (C.EXTENDED_NEW_PERIOD_START, str(LAST)),
    f"whole (1973-07 to {LAST})": (None, None),
}
runs, results, in_sample = {}, {}, {}
t0 = time.time()
for name, R in data.items():
    rules = dict(S.RULES)
    rules["vw"] = S.vw(list(R.columns).index("Mkt-RF"))
    bts = {k: B.rolling(R, rules[k], name=k) for k in ORDER}
    runs[name] = bts
    in_sample[name] = S.in_sample_sharpe(R.to_numpy())
    for period, (lo, hi) in PERIODS.items():
        results[(period, name)] = B.evaluate({k: B.subperiod(bt, lo, hi) for k, bt in bts.items()})
    print(f"{name:12s} done, {len(bts['ew'].oos)} out-of-sample months, {time.time() - t0:.0f}s so far")
"""),
    md("""
## The paper's period, on today's vintage

The first slice is the replication of notebooks 02 and 03 rerun on whatever vintage French serves today, with the same tolerances and the same gates. French revises history, so the pass count can move between vintages; this cell is the replication's own measure of how much the data have moved between vintages.
"""),
    code("""
def table(measure, period):
    return pd.DataFrame({name: results[(period, name)][measure] for name in data}).loc[ORDER]

paper_period = list(PERIODS)[0]
res_paper = {name: results[(paper_period, name)] for name in data}
ins_paper = {name: S.in_sample_sharpe(R.loc[:pd.Period(C.DGU_SAMPLE_END, "M")].to_numpy()) for name, R in data.items()}
sh = CMP.sharpe_table(res_paper, ins_paper)
gated = sh[sh["verdict"].isin(["pass", "MISS"])]
turn = CMP.turnover_table(res_paper)
tg = turn[turn["verdict"].isin(["pass", "MISS"])]
print(f"paper's period on this vintage: gated Sharpe cells {len(gated)}, pass {int((gated['verdict'] == 'pass').sum())}, MISS {int((gated['verdict'] == 'MISS').sum())}; "
      f"gated turnover cells {len(tg)}, pass {int((tg['verdict'] == 'pass').sum())}, MISS {int((tg['verdict'] == 'MISS').sum())}")
print("Sharpe cells outside the band:")
print(gated[gated["verdict"] == "MISS"].to_string() if (gated["verdict"] == "MISS").any() else "  none")
print("turnover cells outside the band:")
print(tg[tg["verdict"] == "MISS"].to_string() if (tg["verdict"] == "MISS").any() else "  none")
"""),
    md("""
## Sharpe ratios by period

Monthly out-of-sample Sharpe ratios, one table per period, strategies in rows and datasets in columns.
"""),
    code("""
for period in PERIODS:
    print(period)
    print(table("sharpe", period).round(4).to_string())
    print()
"""),
    md("""
## Expectations 2 and 3: the paper's two readings, on the new data
"""),
    code("""
whole = list(PERIODS)[2]
new = list(PERIODS)[1]
pairs = [("mv-c", "mv"), ("bs-c", "bs"), ("min-c", "min")]
rows = []
for name in data:
    sr = results[(whole, name)]["sharpe"]
    for c, u in pairs:
        rows.append({"dataset": name, "constrained": c, "unconstrained": u, "constrained Sharpe": sr[c], "unconstrained Sharpe": sr[u], "constrained higher": bool(sr[c] > sr[u])})
e2 = pd.DataFrame(rows).set_index(["dataset", "constrained"])
print(f"expectation 2, not tested: constrained minus unconstrained is positive in {int(e2['constrained higher'].sum())} of {len(e2)} comparisons on the whole period, and no test of these differences is run")
print(e2.to_string())
print()
rows = []
for period in (new, whole):
    for name in data:
        sr = results[(period, name)]["sharpe"]
        rows.append({"period": period, "dataset": name, "mean-variance": sr["mv"], "1/N": sr["ew"], "1/N higher": bool(sr["ew"] > sr["mv"])})
e3 = pd.DataFrame(rows).set_index(["period", "dataset"])
print(f"expectation 3: 1/N minus sample-based mean-variance is positive in {int(e3['1/N higher'].sum())} of {len(e3)} cells; in the new period no difference is detected at the 5% level, and the whole period is not tested")
e3
"""),
    md("""
## Expectation 4: who beats 1/N in the new period, and whether the data can tell

Every strategy against 1/N on the months since the paper: the difference in Sharpe ratio and the Jobson-Korkie p-value. A strategy counts as beating 1/N only if the difference is positive and the p-value below 0.05.
"""),
    code("""
rows = []
for name in data:
    fr = results[(new, name)]
    for rule in ORDER:
        if rule == "ew":
            continue
        rows.append({"dataset": name, "rule": rule, "Sharpe": fr.loc[rule, "sharpe"], "1/N": fr.loc["ew", "sharpe"],
                     "difference": fr.loc[rule, "sharpe"] - fr.loc["ew", "sharpe"], "p-value": fr.loc[rule, "sharpe_p"],
                     "beats 1/N at 5%": bool(fr.loc[rule, "sharpe"] > fr.loc["ew", "sharpe"] and fr.loc[rule, "sharpe_p"] < 0.05)})
e4 = pd.DataFrame(rows).set_index(["dataset", "rule"])
print(f"expectation 4: {int(e4['beats 1/N at 5%'].sum())} of {len(e4)} cells beat 1/N at the 5% level in the new period; "
      f"{int((e4['p-value'] < 0.05).sum())} cells differ from 1/N at the 5% level in either direction")
e4
"""),
    md("""
## Certainty-equivalent returns and turnover by period

CEQ with gamma = 1, and turnover: 1/N's own monthly turnover, every other strategy relative to 1/N, as in the paper's Table 5.
"""),
    code("""
for period in PERIODS:
    print(period, ": CEQ")
    print(table("ceq", period).round(4).to_string())
    print()
"""),
    code("""
for period in PERIODS:
    t = table("turnover_rel", period)
    t.loc["ew"] = table("turnover", period).loc["ew"]
    print(period, ": turnover (1/N absolute, others relative to 1/N)")
    print(t.round(2).to_string())
    print()
"""),
    md("""
## The in-sample upper bound on the whole sample

Sample-based mean-variance estimated once on all the months, the Sharpe ratio a mean-variance investor would earn with no estimation error, beside the out-of-sample figure on the whole period. The study runs no test of the difference between the two columns.
"""),
    code("""
pd.DataFrame({"in sample, whole sample": pd.Series(in_sample), "out of sample, whole period": table("sharpe", whole).loc["mv"],
              "1/N, whole period": table("sharpe", whole).loc["ew"]})
"""),
    md("""
## Save

The Sharpe ratios, certainty-equivalent returns and turnover of the nine strategies in the three periods, and the comparison of every strategy with 1/N in the new period, are written to `outputs/`, with the vintage in the file name, so that the write-up and the dashboard read the same numbers this notebook prints.
"""),
    code("""
vintage = records[0]["vintage_line"].split("using the ")[1].split(" ")[0]
os.makedirs(C.OUTPUT_DIR, exist_ok=True)
pd.concat({period: table("sharpe", period) for period in PERIODS}, names=["period", "rule"]).to_csv(f"{C.OUTPUT_DIR}/extended_sample_sharpe_{vintage}.csv", float_format="%.6f")
pd.concat({period: table("ceq", period) for period in PERIODS}, names=["period", "rule"]).to_csv(f"{C.OUTPUT_DIR}/extended_sample_ceq_{vintage}.csv", float_format="%.6f")
turnover_tables = {}
for period in PERIODS:
    t = table("turnover_rel", period)
    t.loc["ew"] = table("turnover", period).loc["ew"]
    turnover_tables[period] = t
pd.concat(turnover_tables, names=["period", "rule"]).to_csv(f"{C.OUTPUT_DIR}/extended_sample_turnover_{vintage}.csv", float_format="%.6f")
e4.to_csv(f"{C.OUTPUT_DIR}/extended_sample_vs_1N_{vintage}.csv", float_format="%.6f")
print("written:", sorted(f for f in os.listdir(C.OUTPUT_DIR) if f.startswith("extended_sample")))
"""),
    md("""
## What this notebook established, and what could be wrong

| Expectation | Result | Verdict |
|---|---|---|
| 1. Count first | 758 months from 1963-07 to 2026-08 on every dataset, 638 out of sample, 261 since the paper; the paper's period on this vintage: 29 of 30 gated Sharpe cells and 30 of 30 turnover cells inside the tolerances | holds |
| 2. Each short-sale-constrained strategy beats its unconstrained version over the whole period, 12 comparisons | the constrained strategy's Sharpe ratio is the higher in 11 of 12, the exception minimum variance on FF-1-factor; no test of these differences is run | not tested |
| 3. 1/N above sample-based mean-variance on every dataset, new period and whole period, 8 cells | new period: no difference detected on any dataset on the two-sided Jobson-Korkie test (p = 0.11 to 0.72); whole period: no test | not met as a test |
| 4. Cells in the new period in which a strategy beats 1/N at the 5% level | 1 of 32, the market itself on MKT/SMB/HML; no optimising strategy | reported |

Expectation 1 holds. On the 202608 vintage every dataset runs without a gap from 1963-07 to 2026-08: 758 months, 638 of them out of sample, 261 since the paper. The paper's own period, rerun on this vintage, gives 29 of 30 gated Sharpe cells and 30 of 30 turnover cells inside the tolerances, the same counts as notebooks 02 and 03 found on the 202607 vintage, with the same single miss, minimum variance on FF-4-factor. One month of revisions changed no verdict.

Expectation 2 cannot be checked as a test: over the whole period the constrained strategy's Sharpe ratio is the higher in 11 of the 12 comparisons, the exception minimum variance on FF-1-factor (0.236 unconstrained, 0.166 constrained), and the study runs no test of these differences. Expectation 3: in the new period no difference between 1/N and sample-based mean-variance is detected at the 5% level on the two-sided Jobson-Korkie test on any dataset (p = 0.11 to 0.72); the test has too little power to detect differences of the size measured, since on the standard errors recovered from the p-values each would need to be about 0.15 to 0.17 to be statistically significant. The whole period has no test. Expectation 4: one of 32 cells beats 1/N at the 5% level in the new period, and it is the market itself, vw, on MKT/SMB/HML. No optimising strategy's Sharpe ratio is above 1/N's by a margin that is statistically significant at the 5% level on the two-sided Jobson-Korkie test, on any dataset in the 261 new months. No difference between mv-c or bs-c and 1/N is detected on any dataset (differences -0.017 to +0.076, two-sided p = 0.11 to 0.98), nor between the unconstrained mean-variance strategy and 1/N on Industry (0.042 and 0.191, p = 0.11).

The new period adds one thing the paper's period did not show. Minimum variance and its constrained versions, the best of the optimising strategies in the paper, are below 1/N in the new period on the two datasets whose assets include the factor portfolios: on MKT/SMB/HML they earn -0.015, -0.009 and 0.042 against 1/N's 0.113, and on FF-4-factor -0.034 and 0.038 against 0.148, each below 1/N by a margin that is statistically significant at the 5% level on the two-sided Jobson-Korkie test (p = 0.00002, 0.00003, 0.0001, 0.036 and 0.038). Minimum variance ignores expected returns and holds the lowest-variance assets; on MKT/SMB/HML it held, on average over the new period, 50% in SMB, 42% in HML and 9% in the market. SMB and HML earned 3.3% and 6.0% a year in the paper's period and -0.5% and -0.3% a year from 2004 to 2026, while the market earned 10.1%. A strategy that ignores means pays nothing for estimation error in the means; what it earns depends on the low-variance assets it holds, and the study does not test their returns after 2004. 1/N, which also ignores means, held a third in each; its Sharpe ratio is 0.235 in the paper's period and 0.113 in the new one, and the study runs no test of the change. The market alone has 0.191 in the new period. Which of the two strategies does better depends on which assets pay, and neither strategy can know that in advance.

The in-sample upper bound on the whole sample is 0.19 to 0.42 across the datasets and out-of-sample mean-variance -0.01 to 0.13; the study runs no test of that difference, or of its change since the paper's period.

**What this notebook does not settle.**

- The new period is 261 months, a short sample for comparing Sharpe ratios: in the new-period table one of the 32 strategy-dataset cells is above 1/N at the 5% level on the two-sided Jobson-Korkie test, the paper's market portfolio (vw) on MKT/SMB/HML, which is not an optimising strategy, five cells are below it at that level, and the other 26 have p-values above 0.05, so most differences are not statistically significant at that level, where on the standard errors recovered from the p-values a difference would need to be about 0.02 to 0.18 in Sharpe ratio to be. The standard error of each cell's paired difference, recovered from its p-value, runs from 0.011 to 0.093 across the 32 cells, median 0.040 (`extended_sample_vs_1N`). Of the six cells below 0.05, the three minimum-variance strategies on MKT/SMB/HML (minimum variance and its two constrained versions, p-values 0.00002, 0.00003 and 0.0001) stay below 0.05/32 = 0.0016, a Bonferroni correction for the 32 comparisons read at once, and the other three, the unconstrained and the constrained minimum-variance strategy on FF-4-factor and the market portfolio (vw) on MKT/SMB/HML (0.036, 0.038 and 0.043), do not; the cells are not independent either, since minimum variance and its constrained version hold nearly the same weights.
- The three periods were fixed before the run: the paper's own period, the months since, and the whole. A sub-period chosen after looking at the results could be made to favour almost any strategy, and none was chosen.
- The data vintage. French rebuilds his files every month from the latest CRSP database, and each rebuild revises some past returns slightly. This notebook ran on the 202608 vintage and notebooks 02 and 03 on the 202607 vintage, so the numbers for the paper's period differ in the third or fourth decimal between them; the provenance file written by each run records which vintage it used.
"""),
]


# ---------------------------------------------------------------------------
# 08 and 09: the two naive portfolios under the index mandate
# ---------------------------------------------------------------------------

SETUP_0809 = """
import os
import sys
import json
import time
if not (os.path.isdir("src/bp/source") and os.path.isdir("results/202608/source")):
    raise SystemExit("This notebook runs from the root of a checkout of this repository, which holds the modules and tables copied from risk-models-for-index-tracking.")
sys.path.insert(0, "src")
import numpy as np
import pandas as pd
from bp import constants as C
from bp import french_loader as fl
from bp import naive as N
from bp.source import attribution as A
from bp.source import covariance as CV
from bp.source import evaluation as E
from bp.source import optimiser as O
from bp.source import paired as PT

pd.set_option("display.width", 250)
pd.set_option("display.max_rows", 120)
pd.set_option("display.max_columns", 40)

records = [fl.download(key) for key in ("ind49", "factors3", "factors5", "momentum", "ind49_daily", "factors3_daily", "factors5_daily", "momentum_daily")]
fl.write_provenance(records)
vintage = records[0]["vintage_line"].split("using the ")[1].split(" ")[0]
assert len({r["vintage_line"].split("using the ")[1].split(" ")[0] for r in records}) == 1, "the eight files are of one vintage"
committed = {r["filename"]: r["zip_sha256"] for r in json.load(open("results/202608/provenance_french.json"))}
same = all(committed.get(r["filename"]) == r["zip_sha256"] for r in records)
print("vintage:", vintage, "| the eight files", "are the committed ones" if same else "differ from the committed ones", "| provenance written to", C.PROVENANCE_FILE)


def source_table(stem):
    name = [k for k in C.SOURCE_TABLES if k.startswith(stem + "_")][0]
    return pd.read_csv(C.SOURCE_TABLES_DIR + name), name


def out(stem):
    os.makedirs(C.OUTPUT_DIR, exist_ok=True)
    return f"{C.OUTPUT_DIR}/{stem}_{vintage}.csv"


P = CV.Panels()
weights, returns_m = P.weights, P.returns_m
months = pd.period_range(C.COV_EVAL_START, P.last, freq="M")
assert len(months) == 566 and str(months[0]) == "1979-07" and str(months[-1]) == C.EXT_SAMPLE_END
industries = [c.strip() for c in weights.columns]
tilt_mask, _ = O.masks(weights.columns)
_, mandate_mask = O.masks(weights.columns, exclude=C.MANDATE_EXCLUSIONS)
FACTORS = list(C.ATTRIBUTION_FACTORS)
TARGETED = list(C.FO_TARGET_FACTORS)
S = np.array([C.FO_TARGET_SIGN[f] for f in FACTORS])
bench_ex = P.bench_m.loc[months].to_numpy()
COSTS = [int(round(c * 1e4)) for c in C.EXT_COST_LEVELS]

t0 = time.time()
Sigma, betas = {}, {}
for m in months:
    Sigma[m], _, _ = CV.estimate("sample", "daily_3y", m, P)
    X = CV.daily_window(P.excess_d, m, C.FO_BETA_WINDOW_YEARS)
    _, betas[m] = CV.factor_cov(X.to_numpy(), P.factors_d.loc[X.index, FACTORS].to_numpy())
IDX = N.resample_indices(len(months))
print(f"{len(months)} months, {months[0]} to {months[-1]}: the sample covariance and the betas on three years of daily returns in {time.time() - t0:.0f}s")
"""

PATHS_TABLE = """
| Label | What the optimiser used |
|---|---|
| sample, daily 3y | the sample covariance of the last three years of daily returns, scaled to a month |
| ledoit_wolf, daily 3y | the same, shrunk towards a matrix with the same variance for every industry and no correlation, by the method of Ledoit and Wolf (2004b) |
| factor, daily 3y | the covariance implied by a regression of each industry on the six factors over the same three years |
| pca, daily 3y | the covariance implied by the first five principal components of the same three years |
| sample, monthly 120 | the sample covariance of the last 120 monthly returns |
| robust, all five | no single estimator: the weights whose largest forecast tracking error across the five estimates above is smallest |
| RiskMetrics, daily 5y | J.P. Morgan's 1996 RiskMetrics covariance on five years of daily returns, each day's weight halving every year of trading days |
"""

NB08 = [
    md("""
# 08. The naive industry tilt: the mandate's industry tilt held with no optimiser

**Terms used in this notebook.**

| Term | Meaning |
|---|---|
| Market capitalisation | the number of a firm's shares times their price, the firm's size in money |
| Cap-weighted | weighted by market capitalisation |
| Benchmark | the index the portfolio tracks: French's 49 industries, each held in proportion to its market capitalisation at the start of the month |
| Active weight | the portfolio's weight in an industry minus the benchmark's weight in it |
| Active return | the portfolio's return minus the benchmark's return in the same month |
| Covariance matrix | the table of all variances and covariances of the 49 industries' returns |
| Tracking error | the standard deviation of the monthly active return times the square root of 12, a figure per year; realised when measured on the active returns afterwards, forecast when computed from a covariance matrix before the month |
| Basis point | one hundredth of a percentage point; 100 basis points a year of tracking error is 1% a year |
| Industry tilt | Coal, Oil and Util (utilities) held at no more than half their benchmark weight |
| Turnover cap | an upper limit on the one-way turnover of a rebalance, 2% a month here |
| Mandate | the rules the optimised portfolios obey in this notebook: long-only, each industry outside the industry tilt within 2 percentage points of its benchmark weight, the turnover cap and the industry tilt; risk-models-for-index-tracking calls this setting the industry tilt alone, and labels it "C3 tilt only" in its tables |
| Naive industry tilt | the portfolio this notebook builds: Coal, Oil and Util at exactly half their benchmark weight, and the weight this removes added to the other 46 industries in proportion to their benchmark weights; it uses no estimate of risk |
| Covariance estimator | a method for estimating the covariance matrix from past returns |
| Shrinkage | pulling an estimate part of the way towards a simpler target, which trades a little bias for less estimation error |
| Factor | a return series that moves many assets at once; the six here are the market (Mkt-RF), size (SMB), value (HML), profitability (RMW), investment (CMA) and momentum (Mom) |
| Principal component | a combination of the industries chosen to explain as much of their total variance as one combination can |
| Optimiser | the routine of risk-models-for-index-tracking that holds, each month, the long-only portfolio with the smallest forecast tracking error under the mandate |
| Path | the month-by-month sequence of portfolios of one method, each formed on the data before its month |
| Optimised path | the path the optimiser holds with one covariance estimator |
| One-way turnover | half the sum over industries of the absolute changes in weight at a rebalance; the fraction of the portfolio sold, which is also the fraction bought |
| Drifted weights | the previous month's weights after that month's returns have moved them |
| Index turnover | the one-way turnover the benchmark itself needs from its drifted weights to its new weights |
| Cost level | the cost charged per unit of one-way turnover, 50 or 100 basis points here, applied after the fact |
| Net active return | the active return per year less 12 times the mean one-way turnover times the cost level |
| Information ratio | the active return per year divided by the realised tracking error |
| Standard error | the standard deviation an estimate would show across repeated samples of the same length |
| Block bootstrap | resampling the months in blocks of 12 consecutive months, circular, so that a block may run past the last month into the first; each resample keeps the months of a block together |
| Draw | one resample of the months, 2,000 here |
| Seed | the number that starts the random number generator, fixed in `constants.py` so that every run draws the same resamples |
| Paired test | a test of the difference between two figures measured on the same months; here the test of Ledoit and Wolf (2011) on the variances of two active returns, with a block bootstrap, copied unchanged in `src/bp/source/paired.py` |
| p-value | the probability, if the two tracking errors were equal, of a difference at least as far from zero as the one measured |
| Holm's correction | the adjustment of Holm (1979) to the p-values of a family of comparisons tested together; a difference is statistically significant at the 5 per cent level when its adjusted p-value is below 0.05 |
| Detectable difference | the difference the paired test would find with probability 0.8 at the 5 per cent level, given its standard error |
| Excess return | a return minus the risk-free rate, the return on a one-month US Treasury bill |
| Beta | how much a return moves with another on average; the realised beta is the slope of the portfolio's monthly excess return on the benchmark's |
| Active exposure | the portfolio's beta to a factor minus the benchmark's beta to it, with each industry's betas from a regression on the six factors over the three years of daily returns before the month |
| Attribution | the split of each month's active return into the active exposures times the factors' returns, and a residual |
| Spread | the cap-weighted return of the 46 industries outside the industry tilt minus the cap-weighted return of Coal, Oil and Util |
| t-ratio | a mean divided by its standard error |
| Tolerance | the accepted range within which a computed number counts as matching the published one |
| Vintage | the version of Ken French's files on the download date, named by the release of the CRSP database they were built from |
| Provenance | the record of what was downloaded, when, with its checksum and vintage |

**What this notebook does.** An index fund under the mandate holds Coal, Oil and Util at no more than half their benchmark weight and has to put the weight it removes somewhere. Risk-models-for-index-tracking puts it where an optimiser says, using a covariance estimator. This notebook puts it in the simplest place that obeys the industry tilt, the other 46 industries in proportion to their benchmark weights, and measures what the optimiser's work saves: the naive industry tilt's realised tracking error beside each of the seven optimised paths, month by month from 1979-07 to 2026-08, with the paired test and Holm's correction across the seven, and the naive industry tilt's turnover, costs, information ratio, realised beta and attribution beside theirs.

**Where the optimised paths come from.** The seven paths, their monthly active returns and their measures are read from tables of risk-models-for-index-tracking at commit 5b48342, copied unchanged into `results/202608/source/`, and the code that built them is copied unchanged into `src/bp/source/`, each file with a first line that names its source file and the commit. `tests/test_source_copies.py` checks every copy. Before any figure of the naive industry tilt is computed, section 1 rebuilds one optimised path from the copied code and requires it to reproduce the recorded tracking error within a tolerance of 0.1 basis point a year.

The seven optimised paths, by their labels in the copied tables. Each holds the mandate, and is labelled "| C3 tilt only" in the tables below.
""" + PATHS_TABLE + """
**How the naive industry tilt is run.** Each month the naive industry tilt takes that month's benchmark weights, halves Coal, Oil and Util, and scales the other 46 up by one common factor so that the weights sum to one. It starts as the benchmark in 1979-07, as the optimised paths do, rebalances to these weights every month, and its turnover is measured against its own drifted weights. It is not held to the turnover cap, and the months in which it trades more than the cap allows are counted. The construction is `naive_tilt` in `src/bp/naive.py`.

Running time: about half a minute, most of it rebuilding the optimised path in section 1.
"""),
    writefile("constants.py"),
    writefile("naive.py"),
    code(SETUP_0809),
    md("""
## 1. One optimised path rebuilt from the copied code

The path of the sample covariance on three years of daily returns is rebuilt month by month with the copied optimiser and compared with the realised tracking error and the monthly active returns recorded in the copied tables. The notebook stops here unless the difference is inside the tolerance.
"""),
    code("""
rolling, rolling_name = source_table("rolling_evaluation")
tilt_rows = rolling[rolling["set"] == "C3 tilt only"].set_index("variant").loc[list(C.NAIVE_PATHS)]
active_paths, _ = source_table("active_returns")
active_paths.index = pd.PeriodIndex(active_paths["month"], freq="M")
label = f"{C.NAIVE_REPRODUCED} | C3 tilt only"
t0 = time.time()
rebuilt = E.run_path(months, Sigma, weights, returns_m, C.CONSTRAINT_SET_TILT_ONLY, tilt_mask, None)
te_rebuilt = E.realised_tracking_error(rebuilt["active_return"])
te_recorded = float(tilt_rows.loc[C.NAIVE_REPRODUCED, "realised TE"])
reproduction = pd.DataFrame([{
    "path": label, "committed table": rolling_name, "rebuilt realised TE (bp)": 1e4 * te_rebuilt,
    "committed realised TE (bp)": 1e4 * te_recorded, "difference (bp)": 1e4 * (te_rebuilt - te_recorded),
    "largest monthly active return difference": float(np.abs(rebuilt["active_return"].to_numpy() - active_paths.loc[months, label].to_numpy()).max()),
    "band (bp)": 1e4 * C.ATTRIBUTION_REPRODUCTION_TOL}])
reproduction["passes"] = reproduction["difference (bp)"].abs() <= reproduction["band (bp)"]
reproduction.to_csv(out("naive_tilt_reproduction"), index=False, float_format="%.8f")
print(f"rebuilt in {time.time() - t0:.0f}s")
print(reproduction.T.to_string())
assert reproduction["passes"].all(), "the rebuilt path does not reproduce the recorded tracking error, so no figure of the naive tilt is computed"
"""),
    md("""
## 2. The naive industry tilt, month by month

The cell runs the naive industry tilt over the 566 months and checks each month's weights: they sum to one, none is negative, Coal, Oil and Util are at half their benchmark weight, and each of the other 46 industries is within the mandate's 2 percentage points of its benchmark weight, a bound the naive industry tilt is not built to respect and meets in every month.
"""),
    code("""
tilt = N.run_path(lambda m, b: N.naive_tilt(b, tilt_mask), months, weights, returns_m, betas, FACTORS, S)
W = np.vstack(tilt["weights"].to_numpy())
B = weights.loc[months].to_numpy()
assert np.abs(W.sum(axis=1) - 1.0).max() < 1e-12 and (W >= 0).all()
assert np.abs(W[:, tilt_mask] - C.TILT_MAX_SHARE_OF_BENCHMARK * B[:, tilt_mask]).max() < 1e-15
assert np.abs(W - B)[:, ~tilt_mask].max() <= C.ACTIVE_WEIGHT_BOUND
tilt.drop(columns="weights").to_csv(out("naive_tilt_monthly"), float_format="%.10f")
pd.DataFrame(W, index=tilt.index, columns=industries).to_csv(out("naive_tilt_weights"), float_format="%.10f")
row = N.measures(tilt["active_return"], tilt["turnover"], bench_ex, tilt["objective"], tilt)
row.update({"months above the turnover cap": int((tilt["turnover"] > C.TURNOVER_CAP_MONTHLY_ONE_WAY).sum()),
            "first month turnover": float(tilt["turnover"].iloc[0]), "largest monthly turnover": float(tilt["turnover"].max()),
            "month of the largest turnover": str(tilt["turnover"].idxmax()), "mean benchmark turnover": float(tilt["benchmark_turnover"].mean()),
            "largest active weight over the months": float(tilt["largest active weight"].max()),
            "mean effective number": float(tilt["effective_number"].mean()), "mean industries held": float(tilt["held"].mean())})
measures = pd.DataFrame([row], index=pd.Index(["naive tilt"], name="portfolio"))
measures.to_csv(out("naive_tilt_measures"), float_format="%.10f")
print(f"largest active weight of the 46 industries outside the tilt: {np.abs(W - B)[:, ~tilt_mask].max():.4f}")
print(f"weight removed from Coal, Oil and Util: {tilt['removed weight'].min():.4f} to {tilt['removed weight'].max():.4f}")
print(f"index turnover from the naive path's records: {row['mean benchmark turnover']:.8f}, recorded with the optimised paths: {float(tilt_rows['benchmark turnover'].iloc[0]):.8f}")
print(measures.T.to_string())
"""),
    md("""
## 3. Tracking error: the naive industry tilt against each optimised path

The paired test compares the naive industry tilt's realised tracking error with each optimised path's on the same 566 months, with blocks of 12 months, 2,000 draws and the seed of `constants.py`, and Holm's correction across the seven comparisons. The interval is the test's 95 per cent interval on the difference.
"""),
    code("""
SETTINGS = dict(block=C.EVAL_BOOTSTRAP_BLOCK_MONTHS, draws=C.EVAL_BOOTSTRAP_DRAWS, level=C.EVAL_BOOTSTRAP_LEVEL, periods=C.PAIRED_PERIODS)
r1 = tilt["active_return"].to_numpy()
rows = []
for v in C.NAIVE_PATHS:
    s2 = active_paths.loc[months, f"{v} | C3 tilt only"].to_numpy(dtype=float)
    t = PT.test(r1, s2, seed=C.EVAL_BOOTSTRAP_SEED, **SETTINGS)
    rows.append({"path": f"{v} | C3 tilt only", "naive tilt (bp)": 1e4 * t["sd1"], "path (bp)": 1e4 * t["sd2"],
                 "path, committed table (bp)": 1e4 * float(tilt_rows.loc[v, "realised TE"]),
                 "difference (bp)": 1e4 * t["difference"], "standard error (bp)": 1e4 * t["se"], "critical value": t["critical"],
                 "lower (bp)": 1e4 * t["lower"], "upper (bp)": 1e4 * t["upper"],
                 "detectable difference (bp)": 1e4 * PT.detectable_difference(t["se"], t["critical"], C.PAIRED_DETECTABLE_POWER),
                 "correlation": t["correlation"], "p-value": t["p_value"]})
paired = pd.DataFrame(rows)
paired["Holm p-value"] = PT.holm(paired["p-value"].to_numpy())
paired.to_csv(out("naive_tilt_paired_tests"), index=False, float_format="%.8f")
print(paired[["path", "naive tilt (bp)", "path (bp)", "difference (bp)", "lower (bp)", "upper (bp)", "correlation", "Holm p-value"]].to_string(index=False, float_format=lambda x: f"{x:.4f}"))
print(f"statistically significant at the 5 per cent level after Holm's correction: {int((paired['Holm p-value'] < C.NAIVE_SIGNIFICANCE).sum())} of {len(paired)}")
"""),
    md("""
## 4. Turnover, costs and net active return

The naive industry tilt's active return, turnover and net active return at the two cost levels, beside the seven optimised paths' recorded figures, all in basis points a year except turnover, which is the mean one-way turnover a month.
"""),
    code("""
costs = pd.DataFrame({"realised TE (bp)": 1e4 * tilt_rows["realised TE"], "active return (gross) (bp)": 1e4 * tilt_rows["active return (gross)"],
                      "turnover (one-way)": tilt_rows["turnover (one-way)"],
                      "net active return at 50 bp (bp)": 1e4 * tilt_rows["net active return at 50 bp"],
                      "net active return at 100 bp (bp)": 1e4 * tilt_rows["net active return at 100 bp"]})
costs.index = [f"{v} | C3 tilt only" for v in costs.index]
nv = measures.loc["naive tilt"]
costs.loc["naive tilt"] = [1e4 * nv["realised TE"], 1e4 * nv["active return (gross)"], nv["turnover (one-way)"],
                           1e4 * nv["net active return at 50 bp"], 1e4 * nv["net active return at 100 bp"]]
costs.to_csv(out("naive_tilt_returns_and_costs"), float_format="%.6f")
print(costs.to_string(float_format=lambda x: f"{x:.4f}"))
print(f"months in which the naive tilt trades more than the cap: {int(nv['months above the turnover cap'])} of {len(months)}; "
      f"first month {nv['first month turnover']:.4f}, largest {nv['largest monthly turnover']:.4f} in {nv['month of the largest turnover']}")
"""),
    md("""
## 5. Information ratios and realised betas

Each information ratio is given before costs and at the two cost levels, with its standard error from the same 2,000 block bootstrap resamples of the months; the cost is held at the full-sample figure in every resample. The differences between the naive industry tilt's ratios and the paths' are tested in section 7. The realised beta is the slope of each portfolio's monthly excess return on the benchmark's.
"""),
    code("""
def cost_of(table, label):
    return {bp: float(table.loc[label, f"cost at {bp} bp"]) for bp in COSTS}


ir_rows = [{"portfolio": "naive tilt", **N.information_ratios(r1, cost_of(measures, "naive tilt"), IDX)}]
for v in C.NAIVE_PATHS:
    ir_rows.append({"portfolio": f"{v} | C3 tilt only", **N.information_ratios(active_paths.loc[months, f"{v} | C3 tilt only"], cost_of(tilt_rows, v), IDX)})
information_ratios = pd.DataFrame(ir_rows).set_index("portfolio")
information_ratios.to_csv(out("naive_tilt_information_ratios"), float_format="%.8f")
beta_rows = [{"portfolio": "naive tilt", "realised beta": N.realised_beta(r1, bench_ex)}]
beta_rows += [{"portfolio": f"{v} | C3 tilt only", "realised beta": N.realised_beta(active_paths.loc[months, f"{v} | C3 tilt only"], bench_ex)} for v in C.NAIVE_PATHS]
realised_betas = pd.DataFrame(beta_rows)
realised_betas.to_csv(out("naive_tilt_realised_betas"), index=False, float_format="%.8f")
print(information_ratios.to_string(float_format=lambda x: f"{x:.4f}"))
print(realised_betas.to_string(index=False, float_format=lambda x: f"{x:.4f}"))
"""),
    md("""
## 6. Attribution to the six factors

The copied attribution splits each month's active return of the naive industry tilt into its six active exposures times the factors' returns, and a residual, with the betas of section 2. Each contribution is a figure per year with its standard error. The second table sets the naive industry tilt's contributions beside the seven optimised paths' recorded ones, in basis points a year.
"""),
    code("""
att = A.attribute(pd.DataFrame(W, index=months, columns=weights.columns), weights.loc[months], betas, P.factors_m, tilt["active_return"])
assert float(att["identity error"].abs().max()) <= C.ATTRIBUTION_IDENTITY_MAX_ABS_ERROR
att.to_csv(out("naive_tilt_attribution_monthly"), float_format="%.10f")
summary = A.summarise(att)
summary["portfolio"] = "naive tilt"
summary["targeted total (per year)"] = sum(summary[f"contribution {f} (per year)"] for f in TARGETED)
attribution = pd.DataFrame([summary]).set_index("portfolio")
attribution.to_csv(out("naive_tilt_attribution_summary"), float_format="%.10f")
print(attribution.T.to_string(float_format=lambda x: f"{x:.6f}"))
recorded, _ = source_table("attribution_summary")
recorded = recorded[recorded["set"] == "C3 tilt only"].set_index("variant").loc[list(C.NAIVE_PATHS)]
cols = [f"contribution {f} (per year)" for f in FACTORS] + ["factor total (per year)", "residual (per year)", "active return (per year)"]
beside = pd.concat([attribution[cols], recorded[cols].rename(index=lambda v: f"{v} | C3 tilt only")])
print((1e4 * beside).rename(columns=lambda c: c.replace(" (per year)", "")).to_string(float_format=lambda x: f"{x:.1f}"))
"""),
    md("""
## 7. The information ratios compared, and the active return split

Section 7 reads the active return in two ways. The first tests each difference between the naive industry tilt's information ratio and a path's, before costs and at each cost level. The two ratios are measured on the same months, so the difference is computed on each of the 2,000 resamples of section 5, with the cost held at its full-sample figure. Its paired standard error is the standard deviation of the resampled differences, and its interval and p-value follow the rule of notebook 09, with Holm's correction across the seven paths at each cost level. The second rebuilds the naive industry tilt's active return from the spread: each month the active return equals the weight removed from Coal, Oil and Util times the spread, and the cell checks the identity and reports the spread's mean and standard deviation per year, its t-ratio with the months taken as independent, and its share of positive months.
"""),
    code("""
# The paired test of the information ratios.
naive_costs = cost_of(measures, "naive tilt")
rows = []
for label, col, bp in (("gross", "information ratio (gross)", None), ("at 50 bp", "information ratio at 50 bp", 50),
                       ("at 100 bp", "information ratio at 100 bp", 100)):
    naive_star = N.information_ratio_star(r1, 0.0 if bp is None else naive_costs[bp], IDX)
    block = []
    for v in C.NAIVE_PATHS:
        path = f"{v} | C3 tilt only"
        d_star = naive_star - N.information_ratio_star(active_paths.loc[months, path], 0.0 if bp is None else cost_of(tilt_rows, v)[bp], IDX)
        lo, hi, p = N.bootstrap_difference(d_star)
        d = information_ratios.loc["naive tilt", col] - information_ratios.loc[path, col]
        block.append({"naive portfolio": "naive tilt", "path": path, "ratio": label, "naive": information_ratios.loc["naive tilt", col],
                      "path value": information_ratios.loc[path, col], "difference": d, "paired standard error": float(d_star.std(ddof=1)),
                      "lower": lo, "upper": hi, "p-value": p})
    block = pd.DataFrame(block)
    block["Holm p-value"] = PT.holm(block["p-value"].to_numpy())
    rows.append(block)
ir_differences = pd.concat(rows, ignore_index=True)
ir_differences.to_csv(out("naive_tilt_information_ratio_differences"), index=False, float_format="%.8f")
print(ir_differences.to_string(index=False, float_format=lambda x: f"{x:.4f}"))
print(ir_differences.assign(alone=ir_differences["p-value"] < C.NAIVE_SIGNIFICANCE, holm=ir_differences["Holm p-value"] < C.NAIVE_SIGNIFICANCE)
      .groupby("ratio", sort=False)[["alone", "holm"]].sum().to_string())

# The split of the naive tilt's active return.

Wm, Rm = weights.loc[months].copy(), returns_m.loc[months].copy()
Wm.columns = Rm.columns = industries
tilted = list(C.TILT_INDUSTRIES)
rest = [c for c in industries if c not in tilted]
spread = (Wm[rest] * Rm[rest]).sum(axis=1) / Wm[rest].sum(axis=1) - (Wm[tilted] * Rm[tilted]).sum(axis=1) / Wm[tilted].sum(axis=1)
removed = (1.0 - C.TILT_MAX_SHARE_OF_BENCHMARK) * Wm[tilted].sum(axis=1).to_numpy()
identity_error = float(np.abs(removed * spread.to_numpy() - r1).max())
assert identity_error < 1e-9
spread_table = pd.DataFrame([{"months": len(spread), "mean per year": 12 * spread.mean(), "standard deviation per year": spread.std(ddof=1) * np.sqrt(12),
                              "t-ratio": spread.mean() / (spread.std(ddof=1) / np.sqrt(len(spread))), "share of positive months": float((spread > 0).mean()),
                              "largest identity error": identity_error}])
spread_table.to_csv(out("naive_tilt_spread"), index=False, float_format="%.8f")
print(spread_table.to_string(index=False))
"""),
    md("""
## What this notebook establishes, and what it does not settle

The naive industry tilt realises 105.6 basis points a year of tracking error from 1979-07 to 2026-08. The seven optimised paths realise 79.7 to 90.9, so the naive industry tilt realises 14.7 to 25.9 basis points a year more than each of them, each difference statistically significant at the 5 per cent level on the paired test after Holm's correction across the seven, with adjusted p-values of 0.0035 to 0.0115. The estimates run from 14.7 basis points against the sample covariance on 120 months (95 per cent interval 6.9 to 22.4) to 25.9 against RiskMetrics (13.0 to 38.9). The monthly active returns of the naive industry tilt and of each path are correlated at 0.76 to 0.86.

The naive industry tilt trades less. Its mean one-way turnover is 0.42% a month against 0.81% to 1.50% for the paths. It moves 11.7% of the portfolio in its first month, when it leaves the benchmark. It exceeds the turnover cap of 2% a month in 28 of the 566 months. The optimised paths exceed it only in the 2 or 3 months in which no portfolio could meet the cap and the industry tilt together. Its realised beta is 1.017 and the paths' 1.007 to 1.010; the study runs no test of the differences in beta.

Over the sample the naive industry tilt's active return is +13.5 basis points a year before costs and the paths' +1.8 to +6.9, and +8.5 and -14.0 to -2.8 after a cost of 100 basis points per unit of turnover; the study runs no test of these differences. On the paired test of section 7, no difference in information ratio is detected at the 5 per cent level before costs: naive minus path, the differences are 0.05 to 0.11 with paired standard errors of 0.08 to 0.11 and 95 per cent intervals within -0.16 to +0.30. The split of section 7 writes the naive industry tilt's active return in terms of the spread:

- The naive industry tilt's active return is, month by month, the weight removed from Coal, Oil and Util times the spread. The spread averaged +1.22% a year over the 566 months, with a standard deviation of 15.28% a year and a t-ratio of 0.55. How much the spread earned is a property of the period, and its mean is not statistically significant at the 5 per cent level (t = 0.55, months taken as independent).

The naive industry tilt's mean active exposures to value, profitability, investment and momentum are all below zero, -0.024, -0.013, -0.013 and -0.005: moving weight from Coal, Oil and Util to the other 46 industries lowers the portfolio's betas to all four.

**What this notebook does not settle.**

- The naive industry tilt is one construction of an industry tilt with no estimate of risk. Spreading the removed weight in another way, over a chosen set of industries close to the tilted ones for example, would realise a different tracking error, and none is run here.
- The figures are those of one sample and one vintage, 202608. A later vintage reproduces the comparisons, and not every digit, because French revises history.
- The optimised paths are read from risk-models-for-index-tracking at commit 5b48342 and one of them is rebuilt here. The others are taken as recorded, and their checks are in that repository.
"""),
]

NB09 = [
    md("""
# 09. The factor-tilted index: the factor tilt's direction with no optimiser

**Terms used in this notebook.**

| Term | Meaning |
|---|---|
| Market capitalisation | the number of a firm's shares times their price, the firm's size in money |
| Cap-weighted | weighted by market capitalisation |
| Benchmark | the index the portfolio tracks: French's 49 industries, each held in proportion to its market capitalisation at the start of the month |
| Active weight | the portfolio's weight in an industry minus the benchmark's weight in it |
| Active return | the portfolio's return minus the benchmark's return in the same month |
| Covariance matrix | the table of all variances and covariances of the 49 industries' returns |
| Tracking error | the standard deviation of the monthly active return times the square root of 12, a figure per year; realised when measured on the active returns afterwards, forecast when computed from a covariance matrix before the month |
| Basis point | one hundredth of a percentage point; 100 basis points a year of tracking error is 1% a year |
| Industry tilt | Coal, Oil and Util (utilities) held at no more than half their benchmark weight |
| Turnover cap | an upper limit on the one-way turnover of a rebalance, 2% a month here |
| Excess return | a return minus the risk-free rate, the return on a one-month US Treasury bill |
| Factor | a return series that moves many assets at once; the six here are the market (Mkt-RF), size (SMB), value (HML), profitability (RMW), investment (CMA) and momentum (Mom) |
| Beta | how much a return moves with another on average; each industry's betas to the six factors come from a regression over the three years of daily returns before the month, and the realised beta of a portfolio is the slope of its monthly excess return on the benchmark's |
| Mandate | the rules the optimised portfolios obey in this notebook: long-only, each industry outside the industry tilt within 2 percentage points of its benchmark weight, the turnover cap, the industry tilt, tobacco and weapons (Smoke and Guns) excluded, and a beta of one to the benchmark; risk-models-for-index-tracking calls this set "C3" |
| Active exposure | the portfolio's beta to a factor minus the benchmark's beta to it |
| Forecast exposure | the sum of the portfolio's active exposures to value, profitability, investment and momentum as the optimiser computes it: the sum over industries of the active weights times each industry's betas to the four factors, from the three years of daily returns before the month |
| Risk budget | the largest forecast tracking error the optimiser may take while it makes the forecast exposure as large as it can, 100 basis points a year for the seven paths compared here |
| Factor tilt | the second setting, in which the mandate also excludes tobacco and weapons and holds the portfolio's beta at one, and the optimiser makes the forecast exposure as large as it can within the risk budget |
| Targeted factors | value, profitability, investment and momentum, the four factors whose active exposures the forecast exposure adds up |
| Realised exposure | the sum of the slopes on the four targeted factors when the portfolio's monthly active returns are regressed, with an intercept, on the six factors' monthly returns |
| Exposure per basis point | the mean forecast exposure over the months, or the realised exposure, divided by the realised tracking error in basis points: what each basis point of tracking error bought |
| Covariance estimator | a method for estimating the covariance matrix from past returns |
| Shrinkage | pulling an estimate part of the way towards a simpler target, which trades a little bias for less estimation error |
| Principal component | a combination of the industries chosen to explain as much of their total variance as one combination can |
| Optimiser | the routine of risk-models-for-index-tracking that holds, each month, the long-only portfolio with the largest forecast exposure under the mandate and the risk budget |
| Path | the month-by-month sequence of portfolios of one method, each formed on the data before its month |
| Optimised path | the path the optimiser holds with one covariance estimator |
| Score | an industry's betas to the four targeted factors, added up |
| Factor-tilted index | the portfolio this notebook builds: the benchmark with the industry tilt and the exclusions, each other industry's weight then raised or lowered with its score as far as the bound on each active weight and the floor at zero allow; it uses no estimate of risk and no risk budget |
| One-way turnover | half the sum over industries of the absolute changes in weight at a rebalance; the fraction of the portfolio sold, which is also the fraction bought |
| Drifted weights | the previous month's weights after that month's returns have moved them |
| Cost level | the cost charged per unit of one-way turnover, 50 or 100 basis points here, applied after the fact |
| Net active return | the active return per year less 12 times the mean one-way turnover times the cost level |
| Information ratio | the active return per year divided by the realised tracking error |
| Standard error | the standard deviation an estimate would show across repeated samples of the same length |
| Block bootstrap | resampling the months in blocks of 12 consecutive months, circular, so that a block may run past the last month into the first; each resample keeps the months of a block together |
| Draw | one resample of the months, 2,000 here |
| Seed | the number that starts the random number generator, fixed in `constants.py` so that every run draws the same resamples |
| p-value | the probability, if the two exposures per basis point were equal, of a difference at least as far from zero as the one measured |
| Holm's correction | the adjustment of Holm (1979) to the p-values of a family of comparisons tested together; a difference is statistically significant at the 5 per cent level when its adjusted p-value is below 0.05 |
| Attribution | the split of each month's active return into the active exposures times the factors' returns, and a residual |
| Tolerance | the accepted range within which a computed number counts as matching the published one |
| Vintage | the version of Ken French's files on the download date, named by the release of the CRSP database they were built from |
| Provenance | the record of what was downloaded, when, with its checksum and vintage |

**What this notebook does.** Under the factor tilt of risk-models-for-index-tracking an optimiser spends a risk budget of forecast tracking error on exposure to the four targeted factors. The factor-tilted index moves the benchmark in the same direction with no estimate of risk: each industry's weight goes up or down with its score, as far as the mandate's bound on each active weight and the floor at zero allow. This notebook measures what the optimiser's work buys: the factor-tilted index's forecast exposure per basis point of realised tracking error beside each of the seven optimised paths at a risk budget of 100 basis points a year, month by month from 1979-07 to 2026-08, with a paired block bootstrap and Holm's correction across the seven, and the factor-tilted index's tracking error, turnover, costs, information ratio, realised beta and attribution beside theirs.

**Where the optimised paths come from.** The seven paths, their monthly records and their measures are read from tables of risk-models-for-index-tracking at commit 5b48342, copied unchanged into `results/202608/source/`, and the code that built them is copied unchanged into `src/bp/source/`, each file with a first line that names its source file and the commit. `tests/test_source_copies.py` checks every copy. Before any figure of the factor-tilted index is computed, section 1 rebuilds one optimised path from the copied code and requires it to reproduce the recorded tracking error within a tolerance of 0.1 basis point a year.

The seven optimised paths, by their labels in the copied tables. Each holds the mandate at a risk budget of 100 basis points a year, and is labelled "| 100" in the tables below.
""" + PATHS_TABLE + """
**How the factor-tilted index is built.** Each month:

1. Start from the month's benchmark weights. Hold Coal, Oil and Util at half their benchmark weight, set Smoke and Guns to zero, and add the weight this removes to the other 44 industries in proportion to their benchmark weights. Call these weights w0.
2. Compute each of the 44 industries' score from that month's betas and centre it on its mean weighted by w0, so that the centred scores z sum to zero under w0.
3. Set the weight of each of the 44 to w0 times (1 + k z), with one k for all 44: the largest value at which every active weight of the 44 stays within 2 percentage points and no weight falls below zero.

The weights still sum to one, because the centred scores sum to zero under w0. An industry whose score is above the w0-weighted mean gets more weight than w0 gives it, and one below gets less. The factor-tilted index starts as the benchmark in 1979-07, as the optimised paths do, rebalances to these weights every month, and its turnover is measured against its own drifted weights. It is not held to the turnover cap or to a beta of one, and its months above the cap and its realised beta are reported. The construction is `tilted_index` in `src/bp/naive.py`.

Running time: about half a minute, most of it rebuilding the optimised path in section 1.
"""),
    writefile("constants.py"),
    writefile("naive.py"),
    code(SETUP_0809),
    md("""
## 1. One optimised path rebuilt from the copied code

The path of the sample covariance on three years of daily returns at the risk budget of 100 basis points is rebuilt month by month with the copied optimiser and compared with the realised tracking error, the monthly active returns and the monthly forecast exposure recorded in the copied tables. The notebook stops here unless the difference is inside the tolerance.
"""),
    code("""
fo_eval, fo_eval_name = source_table("factor_objective_evaluation")
fo_eval = fo_eval.set_index(fo_eval.columns[0])
fo_month, _ = source_table("factor_objective_monthly")
fo_month["month"] = pd.PeriodIndex(fo_month["month"], freq="M")
MAIN = int(round(1e4 * C.FO_BUDGET_MAIN))
label = f"{C.NAIVE_REPRODUCED} | {MAIN}"
MANDATE = C.CONSTRAINT_SETS[C.FO_CONSTRAINT_SET]
t0 = time.time()
rebuilt = E.run_factor_path(months, Sigma, betas, weights, returns_m, MANDATE, S, C.FO_BUDGET_MAIN, tilt_mask, mandate_mask)
te_rebuilt = E.realised_tracking_error(rebuilt["active_return"])
te_recorded = float(fo_eval.loc[label, "realised TE"])
recorded = fo_month[fo_month["path"] == label].set_index("month").loc[months]
reproduction = pd.DataFrame([{
    "path": label, "committed table": fo_eval_name, "rebuilt realised TE (bp)": 1e4 * te_rebuilt,
    "committed realised TE (bp)": 1e4 * te_recorded, "difference (bp)": 1e4 * (te_rebuilt - te_recorded),
    "largest monthly active return difference": float(np.abs(rebuilt["active_return"].to_numpy() - recorded["active_return"].to_numpy()).max()),
    "largest monthly objective difference": float(np.abs(rebuilt["objective"].to_numpy() - recorded["objective"].to_numpy()).max()),
    "band (bp)": 1e4 * C.ATTRIBUTION_REPRODUCTION_TOL}])
reproduction["passes"] = reproduction["difference (bp)"].abs() <= reproduction["band (bp)"]
reproduction.to_csv(out("tilted_index_reproduction"), index=False, float_format="%.8f")
print(f"rebuilt in {time.time() - t0:.0f}s")
print(reproduction.T.to_string())
assert reproduction["passes"].all(), "the rebuilt path does not reproduce the recorded tracking error, so no figure of the tilted index is computed"
"""),
    md("""
## 2. The factor-tilted index, month by month

The cell runs the factor-tilted index over the 566 months and checks each month's weights: they sum to one, none is negative, Coal, Oil and Util are at half their benchmark weight, Smoke and Guns are at zero, and each of the other 44 industries is within 2 percentage points of its benchmark weight. It also reports k: its range over the months, and which limit set it, the bound on an active weight or the floor at zero, at which industry.
"""),
    code("""
score = {m: betas[m] @ S for m in months}
index_path = N.run_path(lambda m, b: N.tilted_index(b, tilt_mask, mandate_mask, score[m], industries),
                        months, weights, returns_m, betas, FACTORS, S)
W = np.vstack(index_path["weights"].to_numpy())
B = weights.loc[months].to_numpy()
free = ~(tilt_mask | mandate_mask)
assert np.abs(W.sum(axis=1) - 1.0).max() < 1e-12 and (W >= -1e-15).all()
assert np.abs(W[:, tilt_mask] - C.TILT_MAX_SHARE_OF_BENCHMARK * B[:, tilt_mask]).max() < 1e-15 and (W[:, mandate_mask] == 0).all()
assert np.abs(W - B)[:, free].max() <= C.ACTIVE_WEIGHT_BOUND + 1e-12
index_path.drop(columns="weights").to_csv(out("tilted_index_monthly"), float_format="%.10f")
pd.DataFrame(W, index=index_path.index, columns=industries).to_csv(out("tilted_index_weights"), float_format="%.10f")
k = index_path["k"]
k_summary = pd.DataFrame([{"k smallest": float(k.min()), "month of the smallest": str(k.idxmin()), "k largest": float(k.max()),
                           "month of the largest": str(k.idxmax()), "k median": float(k.median()),
                           "months set by the floor": int((index_path["k set by"] == "floor").sum()),
                           "months set by the bound": int((index_path["k set by"] == "bound").sum()),
                           "largest active weight of w0": float(index_path["largest active weight of w0"].max())}])
k_summary.to_csv(out("tilted_index_k"), index=False, float_format="%.8f")
k_set_at = index_path["k set at"].value_counts().rename("months")
k_set_at.to_csv(out("tilted_index_k_set_at"))
floor_months = index_path.index[index_path["k set by"] == "floor"]
print(k_summary.T.to_string())
print(k_set_at.to_string())
print("months set by the floor:", ", ".join(sorted(set(index_path.loc[floor_months, "k set at"]))), f"{floor_months.min()} to {floor_months.max()}")
row = N.measures(index_path["active_return"], index_path["turnover"], bench_ex, index_path["objective"], index_path)
row.update({"months above the turnover cap": int((index_path["turnover"] > C.TURNOVER_CAP_MONTHLY_ONE_WAY).sum()),
            "first month turnover": float(index_path["turnover"].iloc[0]), "largest monthly turnover": float(index_path["turnover"].max()),
            "month of the largest turnover": str(index_path["turnover"].idxmax()), "mean benchmark turnover": float(index_path["benchmark_turnover"].mean()),
            "largest active weight over the months": float(index_path["largest active weight"].max()),
            "mean effective number": float(index_path["effective_number"].mean()), "mean industries held": float(index_path["held"].mean())})
measures = pd.DataFrame([row], index=pd.Index(["tilted index"], name="portfolio"))
measures.to_csv(out("tilted_index_measures"), float_format="%.10f")
print(measures.T.to_string())
"""),
    md("""
## 3. Forecast exposure per basis point: the factor-tilted index against each optimised path

For each path the cell draws the same 2,000 block bootstrap resamples of the months for the factor-tilted index and the path together, computes the difference in forecast exposure per basis point on each, and reports the 95 per cent percentile interval and a two-sided p-value: twice the smaller of the shares of resampled differences at or below zero and at or above zero, each counted as (count + 1) / (2,000 + 1). Holm's correction is applied across the seven.
"""),
    code("""
o2, a2 = index_path["objective"].to_numpy(), index_path["active_return"].to_numpy()
index_epb = float(N.exposure_per_bp(o2, a2))
index_star = N.exposure_per_bp(o2[IDX], a2[IDX])
rows = []
for v in C.NAIVE_PATHS:
    rec = fo_month[fo_month["path"] == f"{v} | {MAIN}"].set_index("month").loc[months]
    op, ap = rec["objective"].to_numpy(dtype=float), rec["active_return"].to_numpy(dtype=float)
    path_epb = float(N.exposure_per_bp(op, ap))
    lo, hi, p = N.bootstrap_difference(index_star - N.exposure_per_bp(op[IDX], ap[IDX]))
    rows.append({"path": f"{v} | {MAIN}", "tilted index": index_epb, "path value": path_epb,
                 "path, committed table": float(fo_eval.loc[f"{v} | {MAIN}", "exposure per bp of realised TE"]),
                 "difference": index_epb - path_epb, "lower": lo, "upper": hi, "p-value": p})
bootstrap = pd.DataFrame(rows)
bootstrap["Holm p-value"] = PT.holm(bootstrap["p-value"].to_numpy())
bootstrap.to_csv(out("tilted_index_bootstrap"), index=False, float_format="%.10f")
print(bootstrap.to_string(index=False, float_format=lambda x: f"{x:.6f}"))
print(f"statistically significant at the 5 per cent level after Holm's correction: {int((bootstrap['Holm p-value'] < C.NAIVE_SIGNIFICANCE).sum())} of {len(bootstrap)}")
"""),
    md("""
## 4. Tracking error, returns, costs and exposures beside the paths

The factor-tilted index's measures beside the seven optimised paths' recorded measures at the risk budget of 100 basis points, as fractions per year, with turnover the mean one-way turnover a month. The second table gives the paths of the five estimators other than RiskMetrics, the only ones run at the risk budgets of 75 and 150 basis points, as recorded, for the exposure per basis point at a smaller and a larger risk budget.
"""),
    code("""
cols = ["realised TE", "active return (gross)", "turnover (one-way)", "net active return at 50 bp", "net active return at 100 bp",
        "mean objective", "exposure per bp of realised TE"] + [f"mean exposure {f}" for f in TARGETED]
beside = fo_eval.loc[[f"{v} | {MAIN}" for v in C.NAIVE_PATHS], cols].copy()
beside.loc["tilted index"] = [measures.loc["tilted index", c] for c in cols]
beside.to_csv(out("tilted_index_beside_paths"), float_format="%.8f")
print(beside.to_string(float_format=lambda x: f"{x:.6f}"))
OTHER = [int(round(1e4 * b)) for b in C.FO_BUDGETS_ANNUAL if b != C.FO_BUDGET_MAIN]
budgets = fo_eval.loc[[f"{v} | {b}" for b in OTHER for v in C.NAIVE_PATHS[:5]], ["realised TE", "exposure per bp of realised TE"]]
budgets.to_csv(out("tilted_index_budgets_75_and_150"), float_format="%.8f")
print(budgets.to_string(float_format=lambda x: f"{x:.6f}"))
print(f"months in which the tilted index trades more than the cap: {int(measures.loc['tilted index', 'months above the turnover cap'])} of {len(months)}")
"""),
    md("""
## 5. Information ratios and realised betas

Each information ratio is given before costs and at the two cost levels, with its standard error from the same 2,000 block bootstrap resamples of the months; the cost is held at the full-sample figure in every resample. The differences between the factor-tilted index's ratios and the paths' are tested in section 7.
"""),
    code("""
def cost_of(table, label):
    return {bp: float(table.loc[label, f"cost at {bp} bp"]) for bp in COSTS}


ir_rows = [{"portfolio": "tilted index", **N.information_ratios(a2, cost_of(measures, "tilted index"), IDX)}]
for v in C.NAIVE_PATHS:
    rec = fo_month[fo_month["path"] == f"{v} | {MAIN}"].set_index("month").loc[months]
    ir_rows.append({"portfolio": f"{v} | {MAIN}", **N.information_ratios(rec["active_return"], cost_of(fo_eval, f"{v} | {MAIN}"), IDX)})
information_ratios = pd.DataFrame(ir_rows).set_index("portfolio")
information_ratios.to_csv(out("tilted_index_information_ratios"), float_format="%.8f")
beta_rows = [{"portfolio": "tilted index", "realised beta": N.realised_beta(a2, bench_ex)}]
beta_rows += [{"portfolio": f"{v} | {MAIN}", "realised beta": N.realised_beta(fo_month[fo_month["path"] == f"{v} | {MAIN}"].set_index("month").loc[months, "active_return"], bench_ex)}
              for v in C.NAIVE_PATHS]
realised_betas = pd.DataFrame(beta_rows)
realised_betas.to_csv(out("tilted_index_realised_betas"), index=False, float_format="%.8f")
print(information_ratios.to_string(float_format=lambda x: f"{x:.4f}"))
print(realised_betas.to_string(index=False, float_format=lambda x: f"{x:.4f}"))
"""),
    md("""
## 6. Attribution to the six factors

The copied attribution splits each month's active return of the factor-tilted index into its six active exposures times the factors' returns, and a residual. Each contribution is a figure per year with its standard error. The second table sets the factor-tilted index's contributions beside the seven optimised paths' recorded ones at the risk budget of 100 basis points, in basis points a year.
"""),
    code("""
att = A.attribute(pd.DataFrame(W, index=months, columns=weights.columns), weights.loc[months], betas, P.factors_m, index_path["active_return"])
assert float(att["identity error"].abs().max()) <= C.ATTRIBUTION_IDENTITY_MAX_ABS_ERROR
att.to_csv(out("tilted_index_attribution_monthly"), float_format="%.10f")
summary = A.summarise(att)
summary["portfolio"] = "tilted index"
summary["targeted total (per year)"] = sum(summary[f"contribution {f} (per year)"] for f in TARGETED)
attribution = pd.DataFrame([summary]).set_index("portfolio")
attribution.to_csv(out("tilted_index_attribution_summary"), float_format="%.10f")
print(attribution.T.to_string(float_format=lambda x: f"{x:.6f}"))
recorded, _ = source_table("factor_objective_attribution")
recorded = recorded.set_index("path").loc[[f"{v} | {MAIN}" for v in C.NAIVE_PATHS]]
cols = [f"contribution {f} (per year)" for f in FACTORS] + ["factor total (per year)", "targeted total (per year)", "residual (per year)", "active return (per year)"]
beside = pd.concat([attribution[cols], recorded[cols]])
print((1e4 * beside).rename(columns=lambda c: c.replace(" (per year)", "")).to_string(float_format=lambda x: f"{x:.1f}"))
"""),
    md("""
## 7. The information ratios compared, and the realised exposure

Section 7 reads the returns in two ways. The first tests each difference between the factor-tilted index's information ratio and a path's, before costs and at each cost level. The two ratios are measured on the same months, so the difference is computed on each of the 2,000 resamples of section 5, with the cost held at its full-sample figure. Its paired standard error is the standard deviation of the resampled differences, and its interval and p-value follow the rule of section 3, with Holm's correction across the seven paths at each cost level.

The second measures the factor exposure each portfolio realised. The exposure of sections 3 and 4 is the forecast exposure: each month, the active weights times each industry's betas from the three years of daily returns before the month. The realised exposure is measured after the fact: each portfolio's 566 monthly active returns are regressed, with an intercept, on the six factors' monthly returns, and the slopes on the four targeted factors are added up. Divided by the realised tracking error in basis points, it gives the realised exposure per basis point. Each path's difference from the factor-tilted index is tested on the same 2,000 resamples, with the regression run again on each, by the rule of section 3 and Holm's correction across the seven. The same resamples give the factor-tilted index's own realised exposure per basis point its 95 per cent interval and p-value, by the same rule.
"""),
    code("""
# The paired test of the information ratios.
index_costs = cost_of(measures, "tilted index")
rows = []
for label, col, bp in (("gross", "information ratio (gross)", None), ("at 50 bp", "information ratio at 50 bp", 50),
                       ("at 100 bp", "information ratio at 100 bp", 100)):
    index_ir_star = N.information_ratio_star(a2, 0.0 if bp is None else index_costs[bp], IDX)
    block = []
    for v in C.NAIVE_PATHS:
        path = f"{v} | {MAIN}"
        rec = fo_month[fo_month["path"] == path].set_index("month").loc[months]
        d_star = index_ir_star - N.information_ratio_star(rec["active_return"], 0.0 if bp is None else cost_of(fo_eval, path)[bp], IDX)
        lo, hi, p = N.bootstrap_difference(d_star)
        d = information_ratios.loc["tilted index", col] - information_ratios.loc[path, col]
        block.append({"naive portfolio": "tilted index", "path": path, "ratio": label, "naive": information_ratios.loc["tilted index", col],
                      "path value": information_ratios.loc[path, col], "difference": d, "paired standard error": float(d_star.std(ddof=1)),
                      "lower": lo, "upper": hi, "p-value": p})
    block = pd.DataFrame(block)
    block["Holm p-value"] = PT.holm(block["p-value"].to_numpy())
    rows.append(block)
ir_differences = pd.concat(rows, ignore_index=True)
ir_differences.to_csv(out("tilted_index_information_ratio_differences"), index=False, float_format="%.8f")
print(ir_differences.to_string(index=False, float_format=lambda x: f"{x:.4f}"))
print(ir_differences.assign(alone=ir_differences["p-value"] < C.NAIVE_SIGNIFICANCE, holm=ir_differences["Holm p-value"] < C.NAIVE_SIGNIFICANCE)
      .groupby("ratio", sort=False)[["alone", "holm"]].sum().to_string())

# The realised exposure to the targeted factors.
design = N.factor_design(P.factors_m.loc[months, FACTORS])
targeted_cols = [1 + FACTORS.index(f) for f in TARGETED]
index_rx = N.realised_exposure(a2, design, targeted_cols)
index_rx_epb = N.realised_exposure_per_bp(a2, design, targeted_cols)
index_rx_star = N.realised_exposure_per_bp(a2, design, targeted_cols, IDX)
rows = [{"portfolio": "tilted index", "forecast exposure": float(o2.mean()), "realised exposure": index_rx,
         "realised TE (bp)": 1e4 * E.realised_tracking_error(a2), "forecast exposure per bp": index_epb, "realised exposure per bp": index_rx_epb,
         "realised over forecast": index_rx / float(o2.mean())}]
for v in C.NAIVE_PATHS:
    path = f"{v} | {MAIN}"
    rec = fo_month[fo_month["path"] == path].set_index("month").loc[months]
    op, ap = rec["objective"].to_numpy(dtype=float), rec["active_return"].to_numpy(dtype=float)
    rx = N.realised_exposure(ap, design, targeted_cols)
    rx_epb = N.realised_exposure_per_bp(ap, design, targeted_cols)
    lo, hi, p = N.bootstrap_difference(index_rx_star - N.realised_exposure_per_bp(ap, design, targeted_cols, IDX))
    rows.append({"portfolio": path, "forecast exposure": float(op.mean()), "realised exposure": rx, "realised TE (bp)": 1e4 * E.realised_tracking_error(ap),
                 "forecast exposure per bp": float(N.exposure_per_bp(op, ap)), "realised exposure per bp": rx_epb, "realised over forecast": rx / float(op.mean()),
                 "difference": index_rx_epb - rx_epb, "lower": lo, "upper": hi, "p-value": p})
realised = pd.DataFrame(rows).set_index("portfolio")
realised["forecast multiple of the tilted index"] = realised["forecast exposure per bp"] / index_epb
realised["realised multiple of the tilted index"] = realised["realised exposure per bp"] / index_rx_epb
realised.loc[realised.index[1:], "Holm p-value"] = PT.holm(realised["p-value"].iloc[1:].to_numpy())
realised.to_csv(out("tilted_index_realised_exposure"), float_format="%.10f")
print(realised.T.to_string(float_format=lambda x: f"{x:.6f}"))
print(f"statistically significant at the 5 per cent level after Holm's correction: {int((realised['Holm p-value'] < C.NAIVE_SIGNIFICANCE).sum())} of {len(C.NAIVE_PATHS)}")

# The tilted index's own realised exposure per basis point on the same resamples: its 95 per cent percentile interval and its
# two-sided p-value against zero, by the rule of bootstrap_difference.
own_lo, own_hi, own_p = N.bootstrap_difference(index_rx_star)
own = pd.DataFrame([{"portfolio": "tilted index", "realised exposure per bp": index_rx_epb, "lower": own_lo, "upper": own_hi, "p-value": own_p,
                     "resamples at or below zero": int((index_rx_star <= 0).sum()), "draws": len(index_rx_star)}])
own.to_csv(out("tilted_index_realised_exposure_interval"), index=False, float_format="%.10f")
print(own.T.to_string())
print("the tilted index's own realised exposure per basis point is", "" if own_p < C.NAIVE_SIGNIFICANCE else "not", "statistically significant at the 5 per cent level")
"""),
    md("""
## What this notebook establishes, and what it does not settle

The factor-tilted index has a mean forecast exposure of 0.022 at a realised tracking error of 119.3 basis points a year, a forecast exposure per basis point of 0.000185. The seven optimised paths at the risk budget of 100 basis points have 0.000824 to 0.000979 per basis point, 4.5 to 5.3 times as much, and the factor-tilted index's exposure per basis point is lower than each path's, each difference statistically significant at the 5 per cent level on the paired block bootstrap after Holm's correction across the seven, with adjusted p-values of 0.007. The factor-tilted index's realised tracking error lies inside the paths' range, 115.6 to 150.1 basis points a year, so the comparison is made at a tracking error of the same size. The paths of the five estimators other than RiskMetrics have 0.000478 to 0.000633 per basis point at the risk budget of 75 basis points and 0.001015 to 0.001073 at 150; no test against the factor-tilted index is run at these risk budgets.

The forecast exposure is the quantity the optimiser makes as large as it can, computed with the same estimated betas. Measured on the returns in section 7, the paths' realised exposure is 0.044 to 0.078 and their mean forecast exposure 0.095 to 0.140, and the factor-tilted index's 0.042 and 0.022; the study runs no test of these differences. On realised exposure per basis point no difference between the paths and the factor-tilted index (0.000351) is detected at the 5 per cent level after Holm's correction, with adjusted p-values of 1.000 (factor-tilted index minus path -0.000022 to -0.000170, 95 per cent intervals within -0.000595 to +0.000219). The factor-tilted index's own realised exposure per basis point has a 95 per cent interval of -0.000081 to +0.000644 on the same resamples, and 120 of the 2,000 are at or below zero, so it is not statistically significant at the 5 per cent level (p-value 0.121). In the attribution the paths' residual is -28.4 to -37.4 basis points a year (standard errors 15.1 to 19.1, months taken as independent) and the factor-tilted index's -1.4 (14.8); the study runs no test of the difference.

The factor-tilted index's exposure is small partly because of its form. One k scales all 44 industries, and the change in an industry's active weight is its weight times k times its centred score, so the largest industries reach the bound of 2 percentage points first and set k for all the others: k is set by the bound in 549 of the 566 months, most often at Banks (184 months) and Softw, computer software (138), and by the floor at zero in the other 17, all at Gold, from 1981-04 to 1984-01. Its median over the months is 0.206. This is a limit of the construction, and no other construction of a factor-tilted index is run here.

The factor-tilted index trades less than the paths: 0.77% of the portfolio a month against 1.78% to 2.00%, and more than the cap of 2% a month in 38 of the 566 months, 14% of it in its first month. Its realised beta is 1.004 and the paths' 0.999 to 1.012; the study runs no test of the differences in beta.

Over the sample the factor-tilted index's active return is +16.4 basis points a year before costs and the paths' +2.3 to +15.5, and +7.2 and -20.0 to -5.9 after a cost of 100 basis points per unit of turnover; the study runs no test of these differences. On the paired test of section 7, no difference in information ratio is detected at the 5 per cent level after Holm's correction at any cost: before costs, index minus path, the differences are 0.02 to 0.12 with paired standard errors of 0.12 to 0.15 and 95 per cent intervals within -0.21 to +0.38.

**What this notebook does not settle.**

- The factor-tilted index is one way to move the benchmark towards the targeted factors with no estimate of risk. A construction that scaled each industry's active weight by its score, or that capped k industry by industry, would have a different exposure, and none is run here.
- The figures are those of one sample and one vintage, 202608. A later vintage reproduces the comparisons, and not every digit, because French revises history.
- The optimised paths are read from risk-models-for-index-tracking at commit 5b48342 and one of them is rebuilt here. The others are taken as recorded, and their checks are in that repository.
"""),
]

if __name__ == "__main__":
    for name, cells in [("01_french_loader.ipynb", NB01), ("02_1N_vs_mean_variance.ipynb", NB02), ("03_shrinkage_and_constraints.ipynb", NB03), ("04_critical_window_and_simulation.ipynb", NB04), ("05_fat_tails.ipynb", NB05), ("06_volatility_clustering.ipynb", NB06), ("07_extended_sample.ipynb", NB07), ("08_naive_tilt.ipynb", NB08), ("09_tilted_index.ipynb", NB09)]:
        p = write(name, cells)
        print("wrote", p.relative_to(ROOT))

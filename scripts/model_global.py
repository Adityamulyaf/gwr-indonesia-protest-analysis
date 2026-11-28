"""Tahap 7: global (non-spatial) OLS on log(laju + 1), diagnostics, residual Moran's I.

Run from the repo root: python -m scripts.model_global
"""
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import statsmodels.api as sm
from esda.moran import Moran
from scipy import stats
from statsmodels.stats.diagnostic import het_breuschpagan

from src.protest_analysis.config import LABELS, SEED, X
from src.protest_analysis.spatial.weights import knn_weights

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "results/tables"


def standardize(frame):
    return (frame - frame.mean()) / frame.std(ddof=0)


def main():
    g = gpd.read_file(ROOT / "data/processed/analysis_kabkota.gpkg", layer="kabkota")
    y = g.log_laju
    rows, models = [], {}
    # Raw-scale coefficients for interpretation; standardized for comparison with GWR.
    for scale, design in [("asli", g[X]), ("standar", standardize(g[X]))]:
        fit = sm.OLS(y, sm.add_constant(design)).fit()
        robust = fit.get_robustcov_results(cov_type="HC3")
        models[scale] = fit
        for i, name in enumerate(["const"] + X):
            rows.append({"skala": scale, "variabel": name, "koef": fit.params.iloc[i],
                         "se_ols": fit.bse.iloc[i], "p_ols": fit.pvalues.iloc[i],
                         "se_hc3": robust.bse[i], "p_hc3": robust.pvalues[i]})
    coef = pd.DataFrame(rows)
    coef.round(4).to_csv(TABLES / "07_ols_coefficients.csv", index=False)

    fit = models["standar"]
    w = knn_weights(g)
    np.random.seed(SEED)
    moran = Moran(fit.resid.values, w, permutations=999)
    bp = het_breuschpagan(fit.resid, fit.model.exog)
    jb = stats.jarque_bera(fit.resid)
    n, k = len(y), fit.df_model + 1
    rss = (fit.resid ** 2).sum()
    aicc = n * np.log(rss / n) + n * np.log(2 * np.pi) + n + 2 * n * (k + 1) / (n - k - 2)
    diag = {"n": n, "R2": fit.rsquared, "R2_adj": fit.rsquared_adj, "AIC": fit.aic, "AICc": aicc,
            "F": fit.fvalue, "p_F": fit.f_pvalue,
            "Breusch-Pagan LM": bp[0], "p_BP": bp[1],
            "Jarque-Bera": jb.statistic, "p_JB": jb.pvalue,
            "Moran I residual (KNN8)": moran.I, "p_Moran_residual": moran.p_sim,
            "kondisi_number": np.linalg.cond(fit.model.exog)}
    pd.Series(diag).round(4).to_csv(TABLES / "07_ols_diagnostics.csv", header=["nilai"])
    out = g[["bps_kabkota", "nama_bps"]].assign(pred=fit.fittedvalues, resid=fit.resid)
    out.to_csv(TABLES / "07_ols_residuals.csv", index=False)
    print(coef[coef.skala == "asli"].round(4).to_string(index=False))
    print(pd.Series(diag).round(4).to_string())


if __name__ == "__main__":
    main()

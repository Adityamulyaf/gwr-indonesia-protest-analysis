"""Tahap 9: robustness checks for the OLS vs GWR comparison.

1. Negative binomial global model on counts with log(population) offset.
2. KNN k=6 weights for Moran's I (Y, OLS residuals, GWR residuals).
3. Alternative Y allocation policies (conservative, ambiguity_resolved, permissive)
   and Protests only (without Violent demonstration), all with the enhanced policy otherwise.

Run from the repo root: python -m scripts.robustness
"""
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import statsmodels.api as sm
from esda.moran import Moran
from mgwr.gwr import GWR
from mgwr.sel_bw import Sel_BW

from scripts.model_gwr import aicc
from src.protest_analysis.config import LABELS, SEED, X
from src.protest_analysis.spatial.weights import knn_weights

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "results/tables"
NAMES = ["const"] + X


def moran(values, w):
    np.random.seed(SEED)
    m = Moran(np.asarray(values).ravel(), w, permutations=999)
    return m.I, m.p_sim


def fit_pair(y, Xs, coords):
    design = np.column_stack([np.ones(len(y)), Xs])
    ols = sm.OLS(y, design).fit()
    rob = ols.get_robustcov_results(cov_type="HC3")
    bw = Sel_BW(coords, y, Xs, kernel="bisquare", fixed=False, spherical=True).search(criterion="AICc")
    gwr = GWR(coords, y, Xs, bw, kernel="bisquare", fixed=False, spherical=True).fit()
    return ols, rob, bw, gwr


def main():
    g = gpd.read_file(ROOT / "data/processed/analysis_kabkota.gpkg", layer="kabkota")
    Xs = ((g[X] - g[X].mean()) / g[X].std(ddof=0)).values
    coords = np.array([p.coords[0] for p in g.to_crs(6933).representative_point().to_crs(4326)])

    # 1. Negative binomial (counts, offset log population), standardized X
    nb = sm.NegativeBinomial(g.y_enhanced.values, sm.add_constant(Xs), offset=g.log_penduduk.values) \
        .fit(method="bfgs", maxiter=2000, disp=0)
    ols_main = sm.OLS(g.log_laju.values, sm.add_constant(Xs)).fit().get_robustcov_results(cov_type="HC3")
    rows = []
    for i, name in enumerate(NAMES):
        rows.append({"variabel": name, "koef_ols_std": ols_main.params[i], "p_ols_hc3": ols_main.pvalues[i],
                     "koef_negbin_std": nb.params[i], "irr_negbin": np.exp(nb.params[i]), "p_negbin": nb.pvalues[i]})
    negbin = pd.DataFrame(rows)
    negbin.round(4).to_csv(TABLES / "09_negbin_vs_ols.csv", index=False)
    pd.Series({"alpha": nb.params[-1], "p_alpha": nb.pvalues[-1], "AIC": nb.aic, "converged": nb.mle_retvals["converged"]}) \
        .to_csv(TABLES / "09_negbin_meta.csv", header=["nilai"])

    # 2 & 3. Policies x weights
    results, local_sig = [], []
    for policy in ["enhanced", "conservative", "ambiguity_resolved", "permissive", "protests_only"]:
        y = np.log1p(g[f"y_{policy}"] / g.penduduk * 1e5).values.reshape(-1, 1)
        ols, rob, bw, gwr = fit_pair(y, Xs, coords)
        rss_ols = float((ols.resid ** 2).sum())
        for k in (8, 6):
            w = knn_weights(g, k=k)
            iy, py = moran(y, w)
            io, po = moran(ols.resid, w)
            ig, pg = moran(gwr.resid_response, w)
            results.append({"kebijakan_Y": policy, "bobot": f"KNN k={k}", "total_Y": int(g[f"y_{policy}"].sum()),
                            "moran_Y": iy, "p_Y": py, "R2_ols": ols.rsquared, "AICc_ols": aicc(rss_ols, len(y), len(NAMES)),
                            "moran_resid_ols": io, "p_resid_ols": po, "bw_gwr": bw, "R2_gwr": gwr.R2,
                            "AICc_gwr": gwr.aicc, "moran_resid_gwr": ig, "p_resid_gwr": pg})
        tf = gwr.filter_tvals()
        for i, name in enumerate(NAMES):
            local_sig.append({"kebijakan_Y": policy, "variabel": name,
                              "ols_koef": rob.params[i], "ols_p_hc3": rob.pvalues[i],
                              "gwr_median": float(np.median(gwr.params[:, i])),
                              "gwr_n_sig_pos": int(((tf[:, i] != 0) & (gwr.params[:, i] > 0)).sum()),
                              "gwr_n_sig_neg": int(((tf[:, i] != 0) & (gwr.params[:, i] < 0)).sum())})
        print(f"selesai: {policy}", flush=True)
    pd.DataFrame(results).round(4).to_csv(TABLES / "09_robustness_models.csv", index=False)
    pd.DataFrame(local_sig).round(4).to_csv(TABLES / "09_robustness_coefficients.csv", index=False)

    print(negbin.round(3).to_string(index=False))
    print(pd.DataFrame(results).round(3).to_string(index=False))
    print(pd.DataFrame(local_sig).round(3).to_string(index=False))


if __name__ == "__main__":
    main()

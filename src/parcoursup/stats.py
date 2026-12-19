"""Petits outils statistiques, écrits à la main pour qu'on puisse les lire et les expliquer."""

import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu, norm, spearmanr


def wilson(succes, effectif, niveau=0.95):
  """Intervalle de confiance de Wilson pour une proportion.

  Plus fiable que l'intervalle « p ± 1,96 × écart-type » quand l'effectif est petit
  ou que la proportion est proche de 0 ou de 1.
  """
  succes = np.asarray(succes, dtype=float)
  effectif = np.asarray(effectif, dtype=float)
  z = norm.ppf(0.5 + niveau / 2)
  with np.errstate(invalid="ignore", divide="ignore"):
    p = succes / effectif
    centre = (p + z**2 / (2 * effectif)) / (1 + z**2 / effectif)
    demi = z * np.sqrt(p * (1 - p) / effectif + z**2 / (4 * effectif**2)) / (1 + z**2 / effectif)
  return centre - demi, centre + demi


def taux_avec_ic(df, par, cible):
  """Taux de `cible` (colonne booléenne) par groupe, avec effectif et intervalle de Wilson."""
  t = df.groupby(par, observed=True)[cible].agg(succes="sum", effectif="size").reset_index()
  t["taux"] = t["succes"] / t["effectif"]
  t["ic_bas"], t["ic_haut"] = wilson(t["succes"], t["effectif"])
  return t


def auc(positifs, negatifs):
  """Probabilité qu'un individu tiré chez les positifs ait une valeur plus haute qu'un individu tiré chez les négatifs.

  0,5 = la variable ne sépare pas les deux groupes ; 1 = séparation parfaite.
  Calculée à partir de la statistique U de Mann-Whitney.
  """
  positifs = pd.Series(positifs).dropna()
  negatifs = pd.Series(negatifs).dropna()
  u = mannwhitneyu(positifs, negatifs).statistic
  return u / (len(positifs) * len(negatifs))


def spearman(x, y):
  """Coefficient de Spearman et p-value, en ignorant les paires incomplètes."""
  d = pd.DataFrame({"x": x, "y": y}).dropna()
  rho, p = spearmanr(d["x"], d["y"])
  return rho, p, len(d)

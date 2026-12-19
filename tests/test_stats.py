import numpy as np
import pandas as pd
import pytest

from parcoursup.stats import auc, spearman, taux_avec_ic, wilson


def test_wilson_valeur_connue():
  # 50 succès sur 100 : intervalle symétrique autour de 0,5, d'environ ± 0,097
  bas, haut = wilson(50, 100)
  assert bas == pytest.approx(0.4038, abs=1e-3)
  assert haut == pytest.approx(0.5962, abs=1e-3)


def test_wilson_reste_entre_0_et_1():
  # Contrairement à l'intervalle naïf, Wilson ne sort jamais de [0, 1]
  bas, haut = wilson(np.array([0, 10]), np.array([10, 10]))
  assert (bas >= 0).all() and (haut <= 1).all()
  assert bas[0] == pytest.approx(0) and haut[1] == pytest.approx(1)


def test_taux_avec_ic():
  df = pd.DataFrame({"groupe": ["a"] * 4 + ["b"] * 2, "classe": [True, True, False, False, True, True]})
  t = taux_avec_ic(df, "groupe", "classe").set_index("groupe")
  assert t.loc["a", "taux"] == 0.5 and t.loc["a", "effectif"] == 4
  assert t.loc["b", "taux"] == 1.0
  assert (t["ic_bas"] <= t["taux"]).all() and (t["taux"] <= t["ic_haut"]).all()


def test_auc_cas_extremes():
  assert auc([3, 4, 5], [0, 1, 2]) == 1.0  # séparation parfaite
  assert auc([0, 1, 2], [3, 4, 5]) == 0.0
  assert auc([1, 2, 3], [1, 2, 3]) == 0.5  # aucune séparation


def test_spearman_ignore_les_valeurs_manquantes():
  rho, _, n = spearman([1, 2, 3, np.nan, 5], [10, 20, 30, 40, np.nan])
  assert n == 3
  assert rho == pytest.approx(1.0)

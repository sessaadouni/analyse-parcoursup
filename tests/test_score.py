import numpy as np
import pandas as pd
import pytest

from parcoursup.score import Matiere, construire_features, evaluer_classement, notes_corrigees, score_pondere


def notes_exemple():
  return pd.DataFrame(
    {
      "uid": ["A", "A", "A", "B", "B"],
      "matiere": ["Maths"] * 5,
      "niveau": ["Première", "Terminale", "Terminale", "Terminale", "Terminale"],
      "periode": [1, 1, 2, 1, 3],
      "note": [10.0, 14.0, 16.0, 12.0, 20.0],
      "moy_classe": [10.0, 12.0, 12.0, 8.0, 8.0],
      "hors_bornes": [False] * 5,
    }
  )


def test_features_moyenne_des_niveaux():
  f = construire_features(notes_exemple(), ["A", "B", "C"], [Matiere("maths", "Maths", poids=1)])
  assert f.loc["A", "maths"] == pytest.approx((10 + 15) / 2)  # Première 10, Terminale (14+16)/2
  assert f.loc["B", "maths"] == pytest.approx(12)  # le T3 de Terminale est ignoré
  assert np.isnan(f.loc["C", "maths"])


def test_correction_partielle():
  n = notes_corrigees(notes_exemple(), Matiere("maths", "Maths", poids=1, correction=0.5))
  reference = notes_exemple()["moy_classe"].mean()  # 10
  ligne = n.iloc[1]  # note 14, classe à 12
  assert ligne["note_corrigee"] == pytest.approx(14 - 0.5 * (12 - reference))


def test_score_ne_penalise_pas_une_matiere_absente():
  f = pd.DataFrame({"maths": [12.0, 12.0], "nsi": [np.nan, 18.0]}, index=["A", "B"])
  matieres = [Matiere("maths", "Maths", poids=2), Matiere("nsi", "NSI", poids=1)]
  s = score_pondere(f, matieres)
  assert s["A"] == pytest.approx(12)  # pas de NSI : pas de zéro
  assert s["B"] == pytest.approx((2 * 12 + 18) / 3)


def test_evaluation_parfaite():
  score = pd.Series([4, 3, 2, 1], index=list("abcd"))
  statut = pd.Series(["classé", "classé", "non classé", "non classé"], index=list("abcd"))
  rang = pd.Series([1, 2, np.nan, np.nan], index=list("abcd"))
  r = evaluer_classement(score, statut, rang, k=2)
  assert r["AUC"] == 1 and r["Spearman"] == pytest.approx(1) and r["top-2"] == 1

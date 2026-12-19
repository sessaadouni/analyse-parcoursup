import numpy as np
import pandas as pd
import pytest

from parcoursup.donnees import ajouter_versions_normalisees, moyennes_par_candidat


@pytest.fixture
def notes():
  # Trois notes : une normale, une sans infos de classe, une avec étendue nulle
  return pd.DataFrame(
    {
      "uid": ["RT-1", "RT-1", "RT-2"],
      "matiere": ["Mathématiques Spécialité"] * 3,
      "niveau": ["Terminale"] * 3,
      "periode": [1, 2, 1],
      "note": [14.0, 12.0, 10.0],
      "moy_classe": [10.0, np.nan, 10.0],
      "min_classe": [6.0, np.nan, 10.0],
      "max_classe": [18.0, np.nan, 10.0],
      "hors_bornes": [False, False, False],
      "etendue_nulle": [False, False, True],
    }
  )


def test_versions_normalisees(notes):
  n = ajouter_versions_normalisees(notes)
  # Première note : (14 - 10) = 4 ; 4 / (18 - 6) = 1/3 ; (14 - 6) / 12 = 2/3
  assert n.loc[0, "centree"] == pytest.approx(4)
  assert n.loc[0, "etendue"] == pytest.approx(1 / 3)
  assert n.loc[0, "position"] == pytest.approx(2 / 3)
  # Sans infos de classe ou avec étendue nulle : pas de version normalisée
  assert n.loc[[1, 2], ["centree", "etendue", "position"]].isna().all().all()


def test_versions_ne_modifie_pas_l_original(notes):
  ajouter_versions_normalisees(notes)
  assert "centree" not in notes.columns


def test_moyennes_par_candidat(notes):
  m = moyennes_par_candidat(notes, "Mathématiques Spécialité")
  assert m.loc["RT-1", "note"] == pytest.approx(13)  # moyenne de T1 et T2
  assert m.loc["RT-2", "note"] == pytest.approx(10)


def test_moyennes_exclut_les_notes_hors_bornes(notes):
  notes.loc[0, "hors_bornes"] = True
  m = moyennes_par_candidat(notes, "Mathématiques Spécialité")
  assert m.loc["RT-1", "note"] == pytest.approx(12)

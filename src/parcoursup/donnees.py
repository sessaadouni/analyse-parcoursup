"""Chargement des tables nettoyées et calculs simples sur les notes."""

from pathlib import Path

import numpy as np
import pandas as pd

from . import config

TABLES = {
  "candidats": "candidats.csv",
  "notes": "notes.csv",
  "epreuves": "epreuves_bac.csv",
  "rangs_classe": "rangs_classe_sd.csv",
}


def charger_tables(dossier=None):
  """Charge les tables produites par le notebook 02 dans un dictionnaire."""
  dossier = Path(dossier) if dossier else config.PROCESSED
  manquantes = [f for f in TABLES.values() if not (dossier / f).exists()]
  if manquantes:
    raise FileNotFoundError(f"Tables absentes de {dossier} : {manquantes}. Exécuter d'abord le notebook 02_nettoyage.")
  return {
    nom: pd.read_csv(dossier / fichier, dtype={"departement": "string"}, low_memory=False)
    for nom, fichier in TABLES.items()
  }


def ajouter_versions_normalisees(notes):
  """Ajoute trois versions d'une note, calculables quand les infos de classe sont complètes.

  - centree  : note - moyenne de la classe (écart en points)
  - etendue  : (note - moyenne) / (plus haute - plus basse) ; c'est la normalisation de l'exemple SD
  - position : (note - plus basse) / (plus haute - plus basse), entre 0 et 1
  """
  notes = notes.copy()
  utilisable = (
    notes["note"].notna()
    & notes[["moy_classe", "min_classe", "max_classe"]].notna().all(axis=1)
    & ~notes["hors_bornes"]
    & ~notes["etendue_nulle"]
  )
  etendue = notes["max_classe"] - notes["min_classe"]
  notes["centree"] = np.where(utilisable, notes["note"] - notes["moy_classe"], np.nan)
  notes["etendue"] = np.where(utilisable, (notes["note"] - notes["moy_classe"]) / etendue, np.nan)
  notes["position"] = np.where(utilisable, (notes["note"] - notes["min_classe"]) / etendue, np.nan)
  return notes


def moyennes_par_candidat(notes, matiere, niveau="Terminale", periodes=(1, 2), colonnes=("note",)):
  """Moyenne, par candidat, des périodes choisies d'une matière.

  Par défaut : trimestres 1 et 2 de Terminale, les seuls connus de tous les jurys.
  Les notes signalées hors_bornes sont exclues.
  """
  choix = notes[
    (notes["matiere"] == matiere)
    & (notes["niveau"] == niveau)
    & notes["periode"].isin(periodes)
    & ~notes["hors_bornes"]
  ]
  return choix.groupby("uid")[list(colonnes)].mean()

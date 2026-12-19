"""Construction et évaluation d'un score de candidat.

Une `Matiere` décrit comment une matière entre dans le score : où trouver ses notes,
son poids « à dire d'expert », et la correction appliquée selon le niveau de la classe.
"""

from dataclasses import dataclass, replace

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from .stats import auc


@dataclass(frozen=True)
class Matiere:
  cle: str  # nom court, utilisé comme nom de colonne
  nom: str  # libellé ParcourSup de la matière
  poids: float  # poids « à dire d'expert » dans la moyenne
  niveaux: tuple = ("Première", "Terminale")
  correction: float = 0.0  # part de l'écart à la moyenne des classes retirée à la note (0 = aucune)


# Poids « à dire d'expert », repris de la matrice COEF de l'exemple SD et adaptés aux matières disponibles.
# Les options (maths expertes, complémentaires) ne comptent que pour ceux qui les suivent.
MATIERES = {
  "général": (
    Matiere("maths_spe", "Mathématiques Spécialité", 13),
    Matiere("maths_exp", "Mathématiques Expertes", 6, ("Terminale",)),
    Matiere("maths_comp", "Mathématiques Complémentaires", 9, ("Terminale",)),
    Matiere("ens_sci", "Enseignement scientifique", 4),
    Matiere("nsi", "Numérique et Sciences Informatiques", 6),
    Matiere("lva", "Langue vivante A", 4),
    Matiere("francais", "Français", 9, ("Première",)),
  ),
  "technologique": (
    Matiere("maths", "Mathématiques", 13),
    Matiere("pcm", "Physique-Chimie et Mathématiques", 4),
    Matiere("lva", "Langue vivante A", 4),
    Matiere("francais", "Français", 9, ("Première",)),
  ),
}


def avec_corrections(matieres, corrections):
  """Copie des matières avec la correction de classe calibrée (0 pour celles qui n'en ont pas)."""
  return [replace(m, correction=corrections.get(m.cle, 0.0)) for m in matieres]


def poids_egaux(matieres):
  """Même poids pour toutes les matières, sans correction : la référence la plus simple."""
  return [replace(m, poids=1.0, correction=0.0) for m in matieres]


# Les trimestres connus de tous les jurys : toute l'année de Première, T1 et T2 de Terminale
PERIODES = {"Première": (1, 2, 3), "Terminale": (1, 2)}


def notes_corrigees(notes, matiere):
  """Note corrigée : note - correction × (moyenne de la classe - moyenne de toutes les classes).

  correction = 0 : note brute ; correction = 1 : on retire tout l'écart de niveau entre classes.
  Sans infos de classe, la note est gardée telle quelle.
  """
  n = notes[(notes["matiere"] == matiere.nom) & notes["note"].notna() & ~notes["hors_bornes"]].copy()
  if matiere.correction == 0 or n.empty:
    n["note_corrigee"] = n["note"]
    return n
  reference = n["moy_classe"].mean()
  ecart = (n["moy_classe"] - reference).fillna(0)
  n["note_corrigee"] = (n["note"] - matiere.correction * ecart).clip(0, 20)
  return n


def construire_features(notes, uids, matieres):
  """Une ligne par candidat, une colonne par matière.

  Valeur = moyenne des niveaux disponibles (chaque niveau compte pareil), chaque niveau
  étant la moyenne de ses trimestres. Vide si le candidat n'a aucune note dans la matière.
  """
  features = pd.DataFrame(index=pd.Index(uids, name="uid"))
  for m in matieres:
    n = notes_corrigees(notes, m)
    par_niveau = []
    for niveau in m.niveaux:
      choix = n[(n["niveau"] == niveau) & n["periode"].isin(PERIODES[niveau])]
      par_niveau.append(choix.groupby("uid")["note_corrigee"].mean().rename(niveau))
    tableau = pd.concat(par_niveau, axis=1)
    features[m.cle] = tableau.mean(axis=1).reindex(features.index)
  return features


def score_pondere(features, matieres):
  """Moyenne pondérée des matières disponibles : une matière absente ne compte pas comme un zéro,
  son poids est simplement réparti sur les autres."""
  poids = pd.Series({m.cle: m.poids for m in matieres})
  valeurs = features[poids.index]
  poids_presents = valeurs.notna().mul(poids, axis=1)
  total = poids_presents.sum(axis=1)
  return (valeurs.fillna(0).mul(poids, axis=1).sum(axis=1) / total).where(total > 0)


def evaluer_classement(score, statut, rang, k=100):
  """Compare un score au classement du jury.

  - AUC : un classé tiré au hasard a-t-il un meilleur score qu'un non-classé ?
  - Spearman : parmi les classés, l'ordre du score suit-il l'ordre du jury ?
  - top-k : sur les k meilleurs scores, quelle part fait partie des k premiers du jury ?
  """
  d = pd.DataFrame({"score": score, "statut": statut, "rang": rang}).dropna(subset=["score"])
  classes = d[d["statut"] == "classé"]
  non_classes = d[d["statut"] == "non classé"]
  k = min(k, len(classes))
  meilleurs = set(d.nlargest(k, "score").index)
  premiers_jury = set(classes.nsmallest(k, "rang").index)
  return {
    "AUC": auc(classes["score"], non_classes["score"]),
    "Spearman": spearmanr(classes["score"], -classes["rang"]).statistic,
    f"top-{k}": len(meilleurs & premiers_jury) / k if k else np.nan,
    "candidats notés": len(d),
  }

"""Constantes du projet, regroupées en un seul endroit.

Si un fichier change de nom ou si un nouveau codage apparaît, c'est ici qu'on le corrige,
et tous les notebooks en profitent.
"""

from pathlib import Path

# ---------------------------------------------------------------------------
# Chemins (relatifs au dossier notebooks/)
# ---------------------------------------------------------------------------
RACINE = Path(__file__).resolve().parents[2]

# Auteurs du rapport (page de titre du rapport complet) : ajouter ici les autres membres du groupe
AUTEURS = ["Sidi ESSAADOUNI", "Beifang CHEN"]
# Enseignant référent de la SAE, affiché sous les auteurs (laisser vide pour ne rien afficher)
ENCADRANT = "David HEBERT"

# Remerciements, affichés sur la page de titre (laisser vide pour ne rien afficher)
REMERCIEMENTS = "Nous remercions David HEBERT pour son soutien et son accompagnement tout au long de cette SAE."
RAW = RACINE / "data" / "raw"
INTERIM = RACINE / "data" / "interim"
PROCESSED = RACINE / "data" / "processed"

FICHIERS = {
  "RT": "RT_Anonyme.xlsx",
  "GEII": "GEII_Anonyme.xlsx",
  "INFO": "INFO_Anonyme.xlsx",
  "SD": "PS_SD.xlsx",
}
FORMAT_2023 = ["RT", "GEII", "INFO"]  # export ParcourSup 2023, extrait après le bac
FORMAT_2022 = ["SD"]  # export ParcourSup 2022, extrait avant le classement

# ---------------------------------------------------------------------------
# Codes ParcourSup
# ---------------------------------------------------------------------------
# Chaque formation a ses propres codes de groupe ; vérifiés par croisement avec la série (notebook 01)
GROUPES = {
  10600: "général",
  142310: "technologique",  # RT
  7414: "général",
  142308: "technologique",  # GEII
  7415: "général",
  142309: "technologique",  # INFO
  150235: "général",
  150236: "technologique",  # SD
}
ACADEMIE_CRETEIL = ["77", "93", "94"]

# ---------------------------------------------------------------------------
# Dictionnaires de correspondance (valeur d'origine -> valeur harmonisée)
# ---------------------------------------------------------------------------
SEXE = {"Masculin": "M", "M.": "M", "M": "M", "Féminin": "F", "Mme": "F", "F": "F"}

BOURSIER = {
  "Non boursier": "non",
  "Boursier de l'enseignement scolaire": "secondaire",
  "Boursier du secondaire": "secondaire",
  "Boursier de l'enseignement supérieur": "supérieur",
}

SERIE = {
  "Générale": "Générale",
  "Série Générale": "Générale",
  "STI2D": "STI2D",
  "Sciences et Technologies de l'Industrie et du Développement Durable": "STI2D",
  "STMG": "STMG",
  "Sciences et Technologies du Management et de la Gestion": "STMG",
  "S": "S (ancien bac)",
  "Scientifique": "S (ancien bac)",
  "Economique et social": "ES (ancien bac)",
  "Economique et sociale Franco-Allemande": "ES (ancien bac)",
  "Professionnelle": "Professionnelle",
  "Sciences et technologie de laboratoire": "STL",
  "Sciences et technologies de la santé et du social": "ST2S",
}
# Libellés supplémentaires rencontrés seulement dans l'historique de scolarité
SERIE_SCOLARITE = {
  **SERIE,
  "Littéraire": "L (ancien bac)",
  "DAEU": "DAEU",
  "Professionnelle Agricole": "Professionnelle",
}

PERIODICITE = {"Premier trimestre": "trimestres", "Premier semestre": "semestres", "Annuel": "annuel"}

SAISIE = {"Certifiée": "certifiée", "Non certifiée": "non certifiée", "ETA": "certifiée", "CAN": "non certifiée"}

# Fiche Avenir (SD) : échelles ordinales
ECHELLE_AVENIR = {"Peu démontrée": 1, "Assez satisfaisante": 2, "Satisfaisante": 3, "Très satisfaisante": 4}
NIVEAU_CLASSE = {"Faible": 1, "Moyen": 2, "Assez bon": 3, "Bon": 4, "Très bon": 5}

# Matières : orthographe corrigée, et matières écartées
CORRECTIONS_MATIERES = {"Systemes d''information et numerique": "Systèmes d'information et numérique"}
MATIERES_ECARTEES = ["Appréciation du conseil de classe"]  # + toutes les « DNL ... »

# Épreuves de français : noms différents selon le format
EPREUVES_FRANCAIS = {
  "Français écrit": "Français écrit (anticipé)",
  "Ecrit de Français (épreuve anticipée)": "Français écrit (anticipé)",
  "Français oral": "Français oral (anticipé)",
  "Oral de Français (épreuve anticipée)": "Français oral (anticipé)",
}

# Épreuves du bac 2023 arrivées APRÈS les classements des jurys (fin mai) :
# résultats de juin et moyennes annuelles de Terminale. Les épreuves de spécialité (mars 2023)
# et tout ce qui date de la Première étaient, elles, intégrées aux dossiers ParcourSup.
EPREUVES_POSTERIEURES_EXACTES = [
  "Moyenne générale",
  "Epreuve orale terminale dite Grand Oral",
  "Moyenne annuelle en terminale",
]
EPREUVES_POSTERIEURES_MOTIFS = ["Contrôle continu de terminale", "épreuve ponctuelle de terminale"]

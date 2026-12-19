# Données

Contenu non versionné (données personnelles pseudonymisées).

| Dossier | Contenu | Produit par |
|---|---|---|
| `raw/` | exports ParcourSup d'origine, non modifiés | ajout manuel |
| `interim/` | cache des fichiers Excel | notebook 01 |
| `processed/` | `candidats.csv`, `notes.csv`, `epreuves_bac.csv`, `rangs_classe_sd.csv`, `journal_nettoyage.csv`, `parametres_score.json`, `classement_propose.csv` | notebooks 02, 04, 05 |

Fichiers attendus dans `raw/` :

- `RT_Anonyme.xlsx`
- `GEII_Anonyme.xlsx`
- `INFO_Anonyme.xlsx`
- `PS_SD.xlsx`

Les noms sont définis dans `src/parcoursup/config.py`.

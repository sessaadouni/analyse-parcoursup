"""Thème Plotly commun à tous les notebooks, pour que les graphiques forment un ensemble cohérent.

Règle suivie : une couleur désigne toujours la même chose dans tout le projet
(RT est toujours bleu, un candidat classé toujours violet, etc.).
"""

import plotly.graph_objects as go
import plotly.io as pio

TEXTE = "#191919"
TEXTE_SECONDAIRE = "#666666"
GRILLE = "#ececec"

# Couleurs par entité : palette catégorielle validée (lisible par les daltoniens)
COULEURS_FILIERE = {"RT": "#257de0", "GEII": "#f47230", "INFO": "#00b894", "SD": "#f2a600"}
COULEURS_STATUT = {
  "classé": "#6a4ce2",
  "non classé": "#b3b3b3",  # gris : groupe de référence
  "vœu non confirmé": "#dcdcdc",
  "confirmé, rang inconnu": "#8a8a8a",
}
COULEURS_VERSION = {"brute": "#ee7fac", "centrée": "#008a17", "étendue (exemple SD)": "#6a4ce2", "position": "#ec4647"}
COULEURS_MODELE = {
  "M0 · moyenne simple": "#b3b3b3",  # gris : référence
  "M1 · poids de référence": "#ee7fac",
  "M2 · poids de référence + correction": "#008a17",
  "M3 · poids appris": "#6a4ce2",
  "M4 · boosting (témoin)": "#ec4647",
}
ORDRE_FILIERES = ["RT", "GEII", "INFO", "SD"]


def configurer():
  """Active le thème du projet et un affichage qui marche dans Jupyter ET dans l'export HTML."""
  pio.templates["sae"] = go.layout.Template(
    layout=dict(
      font=dict(family="Inter, Segoe UI, Helvetica, Arial, sans-serif", size=13, color=TEXTE),
      title=dict(x=0, xanchor="left", y=0.965, yanchor="top", font=dict(size=17)),
      paper_bgcolor="white",
      plot_bgcolor="white",
      colorway=list(COULEURS_FILIERE.values()),
      xaxis=dict(
        gridcolor=GRILLE, zeroline=False, linecolor="#cccccc", ticks="", title=dict(font=dict(color=TEXTE_SECONDAIRE))
      ),
      yaxis=dict(
        gridcolor=GRILLE, zeroline=False, linecolor="#cccccc", ticks="", title=dict(font=dict(color=TEXTE_SECONDAIRE))
      ),
      legend=dict(
        orientation="h", yanchor="bottom", y=1.01, xanchor="left", x=0, title=dict(text=""), traceorder="normal"
      ),
      hoverlabel=dict(bgcolor="white", font=dict(color=TEXTE)),
      margin=dict(l=60, r=30, t=125, b=60),
      bargap=0.25,
    )
  )
  pio.templates.default = "plotly_white+sae"
  # "plotly_mimetype" pour JupyterLab, "notebook" pour que l'export HTML contienne Plotly (lisible hors ligne)
  pio.renderers.default = "plotly_mimetype+notebook"


def titre(fig, texte, sous_titre=None):
  """Titre + sous-titre gris : le titre dit ce qu'on voit, le sous-titre comment le lire."""
  if sous_titre:
    texte = f"{texte}<br><span style='font-size:13px;color:{TEXTE_SECONDAIRE}'>{sous_titre}</span>"
  fig.update_layout(title=dict(text=texte))
  return fig


def menu_deroulant(fig, groupes, libelles, y=1.18, x=1.0):
  """Ajoute un menu déroulant qui affiche un groupe de traces à la fois.

  `groupes` : liste de listes d'indices de traces ; `libelles` : nom de chaque choix.
  Fonctionne dans le HTML exporté, sans Python derrière.
  """
  n = len(fig.data)
  boutons = []
  for indices, libelle in zip(groupes, libelles, strict=True):
    visible = [i in indices for i in range(n)]
    boutons.append(dict(label=libelle, method="update", args=[{"visible": visible}]))
  fig.update_layout(
    updatemenus=[
      dict(
        buttons=boutons,
        direction="down",
        x=x,
        xanchor="right",
        y=y,
        yanchor="top",
        bgcolor="white",
        bordercolor="#cccccc",
        font=dict(size=12),
      )
    ]
  )
  for i in range(n):
    fig.data[i].visible = i in groupes[0]
  return fig

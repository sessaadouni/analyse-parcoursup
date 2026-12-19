"""Exécute les notebooks dans l'ordre et produit des exports HTML soignés.

Usage, depuis la racine du projet :
  python outils/exporter.py                    # exécute puis exporte tous les notebooks
  python outils/exporter.py --sans-execution   # exporte sans réexécuter
  python outils/exporter.py 03                 # seulement les notebooks dont le nom commence par 03
  python outils/exporter.py --rapport-seul     # assemble le rapport complet à partir des notebooks déjà exécutés

Sorties dans rapport/ :
  <nom>.html                 version complète : le code est présent mais replié (bouton « Afficher le code »)
  <nom>_public.html          version grand public : sans code ni cellules techniques
  rapport_complet.ipynb      les cinq notebooks réunis en un seul, avec une page de titre (livrable du sujet)
  rapport_complet.html       et ses deux exports HTML
  rapport_complet_public.html
"""

import argparse
import asyncio
import sys
import warnings
from pathlib import Path

import nbformat
from nbconvert import HTMLExporter
from nbconvert.preprocessors import ExecutePreprocessor, TagRemovePreprocessor

RACINE = Path(__file__).resolve().parents[1]
DOSSIER_NOTEBOOKS = RACINE / "notebooks"
SORTIE = RACINE / "rapport"
sys.path.insert(0, str(RACINE / "src"))
from parcoursup import config  # noqa: E402

# Windows : la boucle asyncio par défaut n'est pas compatible avec Jupyter (avertissement zmq)
if sys.platform == "win32":
  with warnings.catch_warnings():
    warnings.simplefilter("ignore", DeprecationWarning)
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

CSS = """
:root { --accent: #257de0; --texte: #191919; --texte2: #5c5c5c; --bord: #e6e8eb; --fond-code: #f6f7f9; }
body { background: #ffffff; }
.jp-Notebook { max-width: 1060px; margin: 0 auto; padding: 36px 28px 96px; }
.jp-InputPrompt, .jp-OutputPrompt { display: none !important; }
.jp-RenderedHTMLCommon { font-family: Inter, "Segoe UI", Helvetica, Arial, sans-serif; font-size: 16px; line-height: 1.68; color: var(--texte); }
.jp-RenderedHTMLCommon p, .jp-RenderedHTMLCommon li { max-width: 78ch; }
.jp-RenderedHTMLCommon h1 { font-size: 2.05em; font-weight: 650; letter-spacing: -0.01em; border-bottom: 3px solid var(--accent); padding-bottom: .35em; margin: .2em 0 .6em; }
.jp-RenderedHTMLCommon h2 { font-size: 1.5em; font-weight: 620; margin-top: 2.4em; padding-top: .8em; border-top: 1px solid var(--bord); }
.jp-RenderedHTMLCommon h3 { font-size: 1.17em; font-weight: 600; margin-top: 1.8em; color: #262626; }
.jp-RenderedHTMLCommon a.anchor-link { display: none; }
.jp-RenderedHTMLCommon code { background: #f1f3f6; border-radius: 4px; padding: .08em .35em; font-size: .88em; }
.jp-RenderedHTMLCommon blockquote { border-left: 4px solid var(--accent); background: #f5f9ff; margin: 1em 0; padding: .6em 1em; color: #2b2b2b; }
.jp-RenderedHTMLCommon table { border-collapse: collapse; font-size: 13.5px; margin: 1.1em 0; border: none; }
.jp-RenderedHTMLCommon th { background: #f3f6fa; font-weight: 600; text-align: left; }
.jp-RenderedHTMLCommon td, .jp-RenderedHTMLCommon th { border: none; border-bottom: 1px solid var(--bord); padding: 6px 11px; }
.jp-RenderedHTMLCommon tbody tr:nth-child(even) { background: #fafbfc; }
.jp-RenderedHTMLCommon tbody tr:hover { background: #eef5fe; }
.jp-InputArea-editor { background: var(--fond-code) !important; border: 1px solid var(--bord) !important; border-radius: 8px; }
.jp-InputArea-editor pre { font-size: 12.8px; line-height: 1.5; }
.jp-OutputArea-output pre { font-size: 12.8px; }
.jp-Cell { padding: 2px 0; }
.code-replie { display: none !important; }
.bascule-code { margin: 6px 0 4px; font: 12px Inter, "Segoe UI", Arial, sans-serif; color: var(--texte2); background: #fff;
  border: 1px solid var(--bord); border-radius: 999px; padding: 3px 12px; cursor: pointer; }
.bascule-code:hover { border-color: var(--accent); color: var(--accent); }
#barre-code { position: fixed; right: 22px; bottom: 22px; z-index: 50; }
#barre-code button { font: 13px Inter, "Segoe UI", Arial, sans-serif; background: var(--texte); color: #fff; border: none;
  border-radius: 999px; padding: 9px 16px; cursor: pointer; box-shadow: 0 2px 8px rgba(0,0,0,.15); }
#sommaire { position: fixed; top: 36px; left: 24px; width: 240px; max-height: calc(100vh - 72px); overflow-y: auto;
  font: 13px/1.45 Inter, "Segoe UI", Arial, sans-serif; }
#sommaire .titre-sommaire { font-weight: 650; text-transform: uppercase; letter-spacing: .06em; font-size: 11px; color: var(--texte2); margin-bottom: 8px; }
#sommaire a { display: block; color: var(--texte2); text-decoration: none; padding: 3px 0 3px 10px; border-left: 2px solid var(--bord); }
#sommaire a.niveau-1 { font-weight: 650; color: var(--texte); border-left-color: var(--texte); margin-top: 10px; }
#sommaire a.niveau-3 { padding-left: 22px; font-size: 12px; }
.page-titre { padding: 40px 0 10px; }
.page-titre .surtitre { text-transform: uppercase; letter-spacing: .08em; font-size: 12px; color: var(--texte2); }
#sommaire a:hover, #sommaire a.actif { color: var(--accent); border-left-color: var(--accent); }
#bouton-sommaire { display: none; position: fixed; left: 22px; bottom: 22px; z-index: 61; font: 13px Inter, "Segoe UI", Arial, sans-serif;
  background: #fff; color: var(--texte); border: 1px solid var(--bord); border-radius: 999px; padding: 9px 16px; cursor: pointer;
  box-shadow: 0 2px 8px rgba(0,0,0,.12); }
#bouton-sommaire:hover { border-color: var(--accent); color: var(--accent); }
/* Écran étroit : le sommaire devient un panneau qu'on ouvre avec le bouton « Sommaire » */
@media (max-width: 1640px) {
  #sommaire { top: 0; left: 0; width: 300px; height: 100vh; max-height: 100vh; padding: 28px 20px 80px; background: #fff; z-index: 60;
    box-shadow: 2px 0 16px rgba(0,0,0,.14); transform: translateX(-105%); transition: transform .2s ease; }
  #sommaire.ouvert { transform: none; }
  #bouton-sommaire { display: block; }
}
@media print { #sommaire, #barre-code, #bouton-sommaire, .bascule-code { display: none !important; } .code-replie { display: none !important; } }
"""

JS = """
document.addEventListener("DOMContentLoaded", function () {
  // 1. Code repliable : un bouton au-dessus de chaque cellule de code
  var cellules = document.querySelectorAll(".jp-CodeCell .jp-Cell-inputWrapper");
  cellules.forEach(function (bloc) {
    bloc.classList.add("code-replie");
    var bouton = document.createElement("button");
    bouton.className = "bascule-code";
    bouton.textContent = "Afficher le code";
    bouton.addEventListener("click", function () {
      var replie = bloc.classList.toggle("code-replie");
      bouton.textContent = replie ? "Afficher le code" : "Masquer le code";
    });
    bloc.parentNode.insertBefore(bouton, bloc);
  });
  if (cellules.length) {
    var barre = document.createElement("div");
    barre.id = "barre-code";
    var tout = document.createElement("button");
    tout.textContent = "Afficher tout le code";
    var visible = false;
    tout.addEventListener("click", function () {
      visible = !visible;
      cellules.forEach(function (bloc) { bloc.classList.toggle("code-replie", !visible); });
      document.querySelectorAll(".bascule-code").forEach(function (b) { b.textContent = visible ? "Masquer le code" : "Afficher le code"; });
      tout.textContent = visible ? "Masquer tout le code" : "Afficher tout le code";
    });
    barre.appendChild(tout);
    document.body.appendChild(barre);
  }

  // 2. Sommaire latéral construit à partir des titres
  var plusieursParties = document.querySelectorAll(".jp-MarkdownCell h1[id]").length > 1;
  var selecteur = plusieursParties ? ".jp-MarkdownCell h1[id], .jp-MarkdownCell h2[id]" : ".jp-MarkdownCell h2[id], .jp-MarkdownCell h3[id]";
  var titres = document.querySelectorAll(selecteur);
  if (titres.length > 2) {
    var nav = document.createElement("nav");
    nav.id = "sommaire";
    nav.innerHTML = '<div class="titre-sommaire">Sommaire</div>';
    var liens = [];
    titres.forEach(function (t) {
      var a = document.createElement("a");
      a.href = "#" + t.id;
      a.textContent = t.textContent.replace("¶", "").trim();
      a.className = { H1: "niveau-1", H2: "niveau-2", H3: "niveau-3" }[t.tagName];
      nav.appendChild(a);
      liens.push([t, a]);
    });
    document.body.appendChild(nav);

    // Bouton « Sommaire » : visible seulement sur écran étroit (voir le CSS)
    var bouton = document.createElement("button");
    bouton.id = "bouton-sommaire";
    bouton.textContent = "Sommaire";
    bouton.addEventListener("click", function () { nav.classList.toggle("ouvert"); });
    document.body.appendChild(bouton);
    nav.addEventListener("click", function (e) { if (e.target.tagName === "A") nav.classList.remove("ouvert"); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") nav.classList.remove("ouvert"); });

    window.addEventListener("scroll", function () {
      var courant = null;
      liens.forEach(function (paire) { if (paire[0].getBoundingClientRect().top < 140) courant = paire[1]; });
      liens.forEach(function (paire) { paire[1].classList.toggle("actif", paire[1] === courant); });
    });
  }
});
"""


def verifier_donnees(notebooks):
  """Arrête tout de suite, avec un message clair, s'il manque des données."""
  manquants = [f for f in config.FICHIERS.values() if not (config.RAW / f).exists()]
  if manquants and any(n.name[:2] in ("01", "02") for n in notebooks):
    sys.exit(
      f"Fichiers absents de {config.RAW} : {', '.join(manquants)}\nLes placer dans data/raw/ (voir data/README.md)."
    )
  if any(n.name[:2] >= "03" for n in notebooks) and not any(n.name[:2] == "02" for n in notebooks):
    if not (config.PROCESSED / "candidats.csv").exists():
      sys.exit("Tables nettoyées absentes : exécuter d'abord le notebook 02 (python outils/exporter.py 02).")


def executer(chemin):
  nb = nbformat.read(chemin, as_version=4)
  ExecutePreprocessor(timeout=1800, kernel_name="python3").preprocess(nb, {"metadata": {"path": str(chemin.parent)}})
  nbformat.write(nb, chemin)
  return nb


def exporter(nb, nom, public):
  exporteur = HTMLExporter(template_name="lab")
  exporteur.exclude_input_prompt = True
  exporteur.exclude_output_prompt = True
  if public:
    exporteur.exclude_input = True
    exporteur.register_preprocessor(TagRemovePreprocessor(remove_cell_tags={"technique"}), enabled=True)
  html, _ = exporteur.from_notebook_node(nb)
  html = html.replace("</head>", f"<style>{CSS}</style>\n</head>", 1)
  html = html.replace("</body>", f"<script>{JS}</script>\n</body>", 1)
  fichier = SORTIE / f"{nom}{'_public' if public else ''}.html"
  fichier.write_text(html, encoding="utf-8")
  return fichier


PAGE_DE_TITRE = """
<div class="page-titre">
<div class="surtitre">BUT · SAE Passerelle · IUT de Villetaneuse</div>
</div>

# Qui est classé, et pourquoi ? Analyse des candidatures ParcourSup

**{auteurs}**

{encadrant}

{remerciements}

## Présentation de la SAE

Chaque année, des milliers de lycéens et d'étudiants demandent les BUT de l'IUT de Villetaneuse sur ParcourSup. Pour chaque formation, un jury examine les dossiers et les classe. Cette SAE part des exports ParcourSup, pseudonymisés, de quatre formations : Réseaux et télécommunications (RT), Génie électrique et informatique industrielle (GEII) et Informatique (INFO) pour la campagne 2023, Science des données (SD) pour la campagne 2022.

L'exemple d'analyse des données SD et la matrice de coefficients fournis par l'enseignant servent de point de départ et de référence.

Le sujet demande d'étudier ces données avec des méthodes statistiques, de répondre à au moins trois questions de corrélation, et de proposer un classement des candidats en détaillant tout ce qui y mène.

## Démarche

Le rapport suit la démarche standard d'un projet de données en entreprise (CRISP-DM), en cinq parties.

| Partie | Question | Ce qu'on y trouve |
|---|---|---|
| 1. Comprendre | Que contiennent les fichiers ? | structure des quatre exports, deux formats différents, pièges repérés |
| 2. Nettoyer | Comment obtenir des tables fiables ? | tables longues, contrôles, journal de toutes les corrections |
| 3. Explorer | Que montrent les données ? | profils, taux de classement, effet de la classe, six hypothèses |
| 4. Modéliser | Les hypothèses tiennent-elles ? Quel score ? | tests statistiques, régressions, comparaison de cinq modèles |
| 5. Classer | Quel classement proposer ? | classement, comparaison avec le jury, équité, robustesse, conclusions |

## Comment lire ce rapport

Le code est présent mais replié : le bouton « Afficher le code » au-dessus de chaque cellule le fait apparaître. Les graphiques sont interactifs (survol, zoom, menus déroulants) et fonctionnent sans connexion. Une version sans code existe aussi (`rapport_complet_public.html`).

Les données sont personnelles, même pseudonymisées : elles ne figurent pas dans ce rapport au-delà du strict nécessaire, et ne sont pas publiées.
"""


def est_bibliotheque_plotly(sortie):
  return sortie.get("output_type") == "display_data" and "window.PlotlyConfig" in sortie.get("data", {}).get(
    "text/html", ""
  )


def rapport_complet(notebooks):
  """Réunit les notebooks exécutés en un seul, précédé d'une page de titre."""
  encadrant = f"Enseignant référent : {config.ENCADRANT}" if config.ENCADRANT else ""
  remerciements = f"*{config.REMERCIEMENTS}*" if config.REMERCIEMENTS else ""
  page = PAGE_DE_TITRE.format(
    auteurs=" · ".join(config.AUTEURS), encadrant=encadrant, remerciements=remerciements
  ).strip()
  cellules = [nbformat.v4.new_markdown_cell(page)]
  bibliotheque_vue = False
  for numero, chemin in enumerate(notebooks, start=1):
    nb = nbformat.read(chemin, as_version=4)
    titre_vu = False
    for cellule in nb.cells:
      cellule = nbformat.from_dict(cellule)
      if cellule.cell_type == "markdown" and cellule.source.startswith("# ") and not titre_vu:
        cellule.source = f"# Partie {numero} · " + cellule.source[2:]
        titre_vu = True
      if cellule.cell_type == "code":
        # Plotly.js (≈ 5 Mo) n'est utile qu'une fois : on retire les copies suivantes
        garder = []
        for sortie in cellule.outputs:
          if est_bibliotheque_plotly(sortie):
            if bibliotheque_vue:
              continue
            bibliotheque_vue = True
          garder.append(sortie)
        cellule.outputs = garder
      cellules.append(cellule)
  nb = nbformat.v4.new_notebook(cells=cellules, metadata=nbformat.read(notebooks[0], as_version=4).metadata)
  nbformat.write(nb, SORTIE / "rapport_complet.ipynb")
  print("→ rapport complet")
  print(f"  rapport/rapport_complet.ipynb  ({(SORTIE / 'rapport_complet.ipynb').stat().st_size / 1e6:.1f} Mo)")
  for public in (False, True):
    fichier = exporter(nb, "rapport_complet", public)
    print(f"  {fichier.relative_to(RACINE)}  ({fichier.stat().st_size / 1e6:.1f} Mo)")


def main():
  parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  parser.add_argument("filtre", nargs="?", default="", help="préfixe des notebooks à traiter (ex. 03)")
  parser.add_argument("--sans-execution", action="store_true", help="exporter sans réexécuter les notebooks")
  parser.add_argument("--rapport-seul", action="store_true", help="assembler seulement le rapport complet")
  args = parser.parse_args()

  SORTIE.mkdir(exist_ok=True)
  notebooks = sorted(DOSSIER_NOTEBOOKS.glob(f"{args.filtre}*.ipynb"))
  notebooks = [n for n in notebooks if n.name[:2].isdigit()]
  if not notebooks:
    sys.exit("Aucun notebook trouvé.")

  if args.rapport_seul:
    rapport_complet(notebooks)
    return

  if not args.sans_execution:
    verifier_donnees(notebooks)

  for chemin in notebooks:
    print(f"→ {chemin.name}")
    if args.sans_execution:
      nb = nbformat.read(chemin, as_version=4)
    else:
      print("  exécution…")
      nb = executer(chemin)
    for public in (False, True):
      fichier = exporter(nb, chemin.stem, public)
      print(f"  {fichier.relative_to(RACINE)}  ({fichier.stat().st_size / 1e6:.1f} Mo)")

  # Le rapport complet n'a de sens qu'avec les cinq notebooks
  if not args.filtre:
    rapport_complet(notebooks)


if __name__ == "__main__":
  main()

"""Tests v3 — Undo (15 traits) / Enregistrer PNG / ergonomie tactile."""
import pathlib
import re

import pytest

APP_DIR = pathlib.Path(__file__).resolve().parent.parent / "app"
INDEX = APP_DIR / "index.html"
SCRIPT = APP_DIR / "script.js"
STYLES = APP_DIR / "styles.css"


@pytest.fixture(scope="module")
def html() -> str:
    return INDEX.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def js() -> str:
    return SCRIPT.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def css() -> str:
    return STYLES.read_text(encoding="utf-8")


# ---------- Boutons présents dans la barre d'outils ----------

def test_bouton_annuler_present(html):
    """Le bouton « Annuler » existe dans le HTML."""
    assert 'id="btn-annuler"' in html
    assert "Annuler" in html


def test_bouton_enregistrer_present(html):
    """Le bouton « Enregistrer » existe dans le HTML."""
    assert 'id="btn-enregistrer"' in html
    assert "Enregistrer" in html


def test_boutons_dans_section_actions(html):
    """Les deux boutons sont dans la section « Actions » de la boîte à outils."""
    match = re.search(r'<div class="actions".*?</div>', html, re.DOTALL)
    assert match, "Section .actions introuvable dans le HTML"
    bloc = match.group(0)
    assert 'id="btn-annuler"' in bloc
    assert 'id="btn-enregistrer"' in bloc


def test_boutons_cables_dans_js(js):
    """Le JS branche les clics des deux boutons."""
    assert "btn-annuler" in js
    assert "btn-enregistrer" in js
    assert "btnAnnuler.addEventListener" in js
    assert "btnEnregistrer.addEventListener" in js


# ---------- Historique Undo : 15 traits max ----------

def test_historique_15_traits(js):
    """La constante limite l'historique à 15 traits."""
    assert "MAX_TRAITS_UNDO = 15" in js


def test_historique_ecarte_ancien(js):
    """Au-delà de 15 snapshots, l'ancien est écarté (shift)."""
    assert "historique.pile.length > historique.max" in js
    assert "historique.pile.shift()" in js


def test_snapshot_avant_trait(js):
    """Un snapshot du canvas est pris avant chaque nouveau trait."""
    assert "pousserInstantane()" in js
    # Appelé dans demarrerDessin
    match = re.search(
        r"function demarrerDessin\(event\) \{.*?\}", js, re.DOTALL
    )
    assert match, "demarrerDessin introuvable"
    assert "pousserInstantane()" in match.group(0)


def test_undo_restore_snapshot(js):
    """L'undo restaure le dernier snapshot du canvas."""
    assert "historique.pile.pop()" in js
    assert "drawImage" in js


def test_undo_pile_dataurl(js):
    """Les snapshots sont des dataURL PNG du canvas."""
    assert "toDataURL" in js
    assert "image/png" in js


# ---------- Téléchargement PNG ----------

def test_enregistrer_to_dataurl(js):
    """Enregistrer utilise canvas.toDataURL pour générer le PNG."""
    match = re.search(r"function enregistrerPng\(\) \{.*?\n  \}", js, re.DOTALL)
    assert match, "enregistrerPng introuvable dans script.js"
    assert "toDataURL" in match.group(0)


def test_enregistrer_lien_download(js):
    """Le téléchargement est déclenché via <a download>."""
    assert "lien.download" in js or ".download = " in js
    assert 'lien.click()' in js or "click()" in js


def test_enregistrer_nom_fichier_png(js):
    """Le fichier téléchargé est un .png."""
    assert ".png" in js


# ---------- Ergonomie tactile : touch-action ----------

def test_touch_action_css(css):
    """touch-action: none est appliqué aux canvas dans le CSS."""
    assert "touch-action: none" in css


def test_touch_action_attribut_html(html):
    """touch-action='none' est aussi présent en attribut sur les canvas."""
    assert 'id="canvas-dessin"' in html
    assert re.search(r'<canvas[^>]*touch-action="none"', html), (
        "Au moins un canvas doit porter touch-action=\"none\""
    )
    # Le canvas de dessin spécifiquement
    match = re.search(r'<canvas[^>]*id="canvas-dessin"[^>]*>', html)
    assert match, "canvas-dessin introuvable"
    assert "touch-action=\"none\"" in match.group(0)


# ---------- Taille des nouveaux boutons >= 48px ----------

def test_boutons_nouveaux_48px(css):
    """.btn-action (classe commune à Annuler/Enregistrer) a min 48px."""
    match = re.search(r"\.btn-action\s*\{([^}]+)\}", css, re.DOTALL)
    assert match, "Bloc CSS .btn-action introuvable"
    bloc = match.group(1)
    assert "min-width: 48px" in bloc or "min-width:48px" in bloc
    assert "min-height: 48px" in bloc or "min-height:48px" in bloc


def test_bouton_annuler_styled(css):
    """Le bouton Annuler a son propre style (fond actif)."""
    assert ".btn-annuler" in css


def test_bouton_enregistrer_styled(css):
    """Le bouton Enregistrer a son propre style."""
    assert ".btn-enregistrer" in css


# ---------- Aucun doublon de fichiers ----------

def test_pas_de_fichiers_en_doublon():
    """Aucun fichier CSS/JS en double (-v2, -new, .bak, etc.) dans app/."""
    doublons = [
        f.name
        for f in APP_DIR.iterdir()
        if f.is_file()
        and re.search(r"(-v\d+|-new|-old|\.bak|_copy)", f.name)
    ]
    assert not doublons, f"Fichiers en doublon trouvés : {doublons}"


def test_un_seul_css_un_seul_script_principale():
    """Le HTML référence un seul stylesheet et un seul script.js."""
    html = INDEX.read_text(encoding="utf-8")
    sheets = re.findall(r'<link[^>]*rel="stylesheet"[^>]*>', html)
    assert len(sheets) == 1, f"Plusieurs stylesheets : {sheets}"
    scripts = re.findall(r'script\.js', html)
    assert len(scripts) == 1, "script.js chargé plusieurs fois"

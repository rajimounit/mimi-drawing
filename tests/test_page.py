"""Tests de structure pour la page Mimi Dessine v2."""
import pathlib

import pytest

APP_DIR = pathlib.Path(__file__).resolve().parent.parent / "app"
INDEX = APP_DIR / "index.html"
SCRIPT = APP_DIR / "script.js"
MODELES = APP_DIR / "modeles.js"
SOURCES = APP_DIR / "sources.js"


@pytest.fixture(scope="module")
def html() -> str:
    return INDEX.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def js() -> str:
    return SCRIPT.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def modeles_js() -> str:
    return MODELES.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def sources_js() -> str:
    return SOURCES.read_text(encoding="utf-8")


# ---------- V1 : fichiers et base ----------

def test_index_html_existe():
    assert INDEX.is_file()


def test_canvas_dessin_present(html):
    assert 'id="canvas-dessin"' in html
    assert "canvas" in html.lower()


def test_canvas_guide_present(html):
    assert 'id="canvas-guide"' in html


def test_palette_couleurs(html):
    assert 'id="palette-couleurs"' in html


def test_boutons_gomme_et_effacer(html):
    assert 'id="btn-gomme"' in html
    assert 'id="btn-effacer"' in html


def test_boutons_taille(html):
    assert html.count("btn-taille") >= 3


def test_trois_tailles_min_moyen_epais(js):
    assert "fin" in js
    assert "moyen" in js
    assert "epais" in js


def test_exercices_guides(html):
    for forme in ("cercle", "carré", "étoile", "maison"):
        assert forme in html, f"Exercice '{forme}' introuvable"


def test_scripts_embarques_pas_de_cdn(html):
    """Aucun CDN ni URL externe : tous les script/link sont relatifs."""
    import re
    for tag in re.finditer(r'<script[^>]*src=["\']([^"\']+)["\']', html):
        src = tag.group(1)
        assert not src.startswith(("http://", "https://", "//")), f"URL externe détectée : {src}"
    for tag in re.finditer(r'<link[^>]*href=["\']([^"\']+)["\']', html):
        href = tag.group(1)
        assert not href.startswith(("http://", "https://", "//")), f"URL externe détectée : {href}"


def test_sans_internet_api_native(js):
    """Le code n'appelle pas fetch/XHR/WebSocket (aucune dépendance réseau)."""
    assert "fetch(" not in js
    assert "XMLHttpRequest" not in js
    assert "WebSocket" not in js
    assert "import(" not in js


def test_panneau_aide_sources(html):
    """Le bouton Aide (>=48px via CSS) ouvre le panneau Aide & Sources."""
    assert 'id="btn-aide"' in html
    assert 'id="panneau-aide"' in html
    assert 'id="btn-fermer-aide"' in html
    assert "Aide & Sources" in html or "Aide &amp; Sources" in html


def test_fondements_pedagogiques(html):
    """Le panneau Aide cite les fondements pédagogiques."""
    for mot in ("Kellogg", "Lowenfeld", "Bruner", "Vygotsky", "Sweller"):
        assert mot in html, f"Fondement '{mot}' absent du panneau Aide"


# ---------- V2 : bandeau non bloquant ----------

def test_bandeau_toast_non_bloquant(html):
    """Le message Bravo est un bandeau toast, pas une modale."""
    assert 'id="bandeau-complete"' in html
    assert 'id="btn-fermer-bandeau"' in html
    assert 'id="bandeau-texte"' in html
    # Pas de classe "modal"
    assert "modal" not in html.lower()


def test_bandeau_bouton_fermer_48px(html):
    """Le bouton fermer du bandeau a >= 48px (min-width/min-height dans CSS)."""
    css = (APP_DIR / "styles.css").read_text(encoding="utf-8")
    # Vérifier que .btn-fermer-bandeau a min-width: 48px
    assert "btn-fermer-bandeau" in css
    # Le CSS utilise min-width: 48px pour ce bouton
    import re
    match = re.search(r'\.btn-fermer-bandeau\s*\{([^}]+)\}', css, re.DOTALL)
    assert match, "Bloc CSS .btn-fermer-bandeau introuvable"
    bloc = match.group(1)
    assert "min-width: 48px" in bloc or "min-width:48px" in bloc
    assert "min-height: 48px" in bloc or "min-height:48px" in bloc


def test_bandeau_pas_de_verrou_canvas(js):
    """Après Bravo, le canvas reste utilisable (pas de verrou)."""
    # Pas de canvasDessin.disabled
    assert "canvasDessin.disabled" not in js
    assert "canvasDessin.disabled = true" not in js
    # Pas de pointerEvents = 'none' sur le canvas
    assert "pointerEvents = 'none'" not in js


def test_bandeau_reset_sur_effacer(js):
    """Le bandeau est réinitialisé sur Effacer tout."""
    assert "completAnnonce" in js
    # effacerTout reset completAnnonce
    assert "etat.completAnnonce = false" in js


def test_bandeau_un_seul_clic(js):
    """Le bandeau ne se déclenche qu'une seule fois (completAnnonce guard)."""
    assert "if (etat.completAnnonce) return" in js


# ---------- V2 : modes ----------

def test_selecteur_mode(html):
    """Un sélecteur de mode permet de choisir entre les deux modes."""
    assert 'id="btn-mode-coloriage"' in html
    assert 'id="btn-mode-pasapass"' in html
    assert "Coloriage &amp; Tracés" in html
    assert "Apprendre pas à pas" in html


def test_selecteur_age(html):
    """Un sélecteur d'âge permet de choisir entre 5 et 7 ans."""
    assert 'id="btn-age-5"' in html
    assert 'id="btn-age-7"' in html
    assert "5 ans" in html
    assert "7 ans" in html


def test_mode_5_ans_4_modeles(modeles_js):
    """Le mode 5 ans propose 4 modèles : Soleil, Maison, Bonhomme, Chat."""
    assert "soleil" in modeles_js
    assert "maison" in modeles_js
    assert "bonhomme" in modeles_js
    assert "chat" in modeles_js
    # Chaque modèle 5 ans a 3 ou 4 étapes
    # (vérification structurelle : les noms sont présents)


def test_mode_7_ans_4_modeles(modeles_js):
    """Le mode 7 ans propose 4 modèles : Fusée, Chat détaillé, Château, Papillon."""
    assert "fusee" in modeles_js
    assert "chat_detaille" in modeles_js
    assert "chateau" in modeles_js
    assert "papillon" in modeles_js


def test_navigation_pasapass(html):
    """Navigation Précédent/Suivant + pastilles."""
    assert 'id="btn-pasapass-prev"' in html
    assert 'id="btn-pasapass-next"' in html
    assert 'id="pasapass-pastilles"' in html


def test_boutons_56px_5ans():
    """Les boutons du mode 5 ans ont >= 56px."""
    css = (APP_DIR / "styles.css").read_text(encoding="utf-8")
    import re
    match = re.search(r'\.btn-modele-5\s*\{([^}]+)\}', css, re.DOTALL)
    assert match, "Bloc CSS .btn-modele-5 introuvable"
    bloc = match.group(1)
    assert "min-height: 56px" in bloc
    assert "min-width: 56px" in bloc


# ---------- V2 : sources embarquées ----------

def test_sources_js_embarque_articles(sources_js):
    """Les articles OpenAlex sont embarqués en dur dans sources.js."""
    import re as _re
    assert "OpenAlex" in sources_js
    assert "doi" in sources_js
    # Au moins 1 article DOI
    assert len(_re.findall(r'doi:\s*"', sources_js)) >= 1


def test_pas_de_fetch_sources(sources_js):
    """Aucun fetch au runtime dans sources.js."""
    assert "fetch(" not in sources_js
    assert "XMLHttpRequest" not in sources_js


def test_au_moins_un_article_dans_html(html):
    """L'index référence sources.js."""
    assert "sources.js" in html


# ---------- V2 : références à inputs/ interdites ----------

def test_aucune_reference_inputs_app():
    """Aucun fichier dans app/ ne référence inputs/ comme chemin de lecture."""
    for f in APP_DIR.iterdir():
        if f.is_file():
            content = f.read_text(encoding="utf-8", errors="replace")
            # Chercher les patterns de lecture de inputs/ (pas les mentions en commentaire)
            import re as _re
            # Pas de require/import/fetch de inputs/
            assert not _re.search(r'(require|import|fetch|load|read|open)\s*[\("\s]*inputs/', content), f"{f.name} référence inputs/"
            # Pas de chemin relatif vers inputs/
            assert "../inputs/" not in content, f"{f.name} référence ../inputs/"


def test_aucune_reference_inputs_tests():
    """Aucun fichier dans tests/ ne lit inputs/ au runtime."""
    import pathlib as pl
    import re as _re
    tests_dir = pl.Path(__file__).resolve().parent
    for f in tests_dir.iterdir():
        if f.is_file() and f.suffix == ".py":
            content = f.read_text(encoding="utf-8")
            # Pas de lecture de fichiers inputs/ (open, read, etc.)
            assert not _re.search(r'open\s*\(\s*["\'].*inputs/', content), f"{f.name} lit inputs/"

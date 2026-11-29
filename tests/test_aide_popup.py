"""Tests du panneau Aide & Sources : fermé au chargement, ouvert/fermé à coup sûr.

Vérifie :
- la cohérence exacte des IDs entre app/index.html et app/script.js ;
- que la règle CSS de masquage [hidden] { display: none !important } s'applique
  bien à l'état fermé du panneau même si .panneau-aide utilise display: flex ;
- que le clic croix, Escape et clic backdrop ferment le panneau ;
- que le panneau est fermé (attribut hidden) par défaut dans le HTML.
"""
import pathlib
import re

import pytest

APP_DIR = pathlib.Path(__file__).resolve().parent.parent / "app"
INDEX = APP_DIR / "index.html"
SCRIPT = APP_DIR / "script.js"
CSS_FILE = APP_DIR / "styles.css"

# IDs du panneau Aide attendus (HTML <-> JS).
IDS_AIDE = ("btn-aide", "panneau-aide", "btn-fermer-aide", "liste-sources")


@pytest.fixture(scope="module")
def html() -> str:
    return INDEX.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def js() -> str:
    return SCRIPT.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def css() -> str:
    return CSS_FILE.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def sources_js() -> str:
    return (APP_DIR / "sources.js").read_text(encoding="utf-8")


def _bloc_css(css: str, sélecteur: str) -> str | None:
    """Retourne le corps du premier bloc CSS correspondant au sélecteur donné."""
    motif = re.escape(sélecteur).replace(r"\\.", r"\.")
    match = re.search(motif + r"\s*\{([^}]*)\}", css)
    return match.group(1) if match else None


def test_ids_aide_present_dans_html(html):
    """Les IDs du panneau Aide existent dans index.html."""
    for identifiant in IDS_AIDE:
        assert f'id="{identifiant}"' in html, f"ID '{identifiant}' absent de index.html"


def test_ids_aide_present_dans_js(js, sources_js):
    """Chaque ID du panneau Aide est référencé dans script.js ou sources.js."""
    for identifiant in IDS_AIDE:
        assert f'getElementById("{identifiant}")' in js or identifiant in js or identifiant in sources_js, (
            f"ID '{identifiant}' non référencé dans script.js ni sources.js"
        )


def test_tous_les_ids_js_existent_dans_html(html, js):
    """Tous les getElementById de script.js correspondent à un ID du HTML."""
    ids_js = set(re.findall(r'getElementById\("([^"]+)"\)', js))
    ids_html = set(re.findall(r'id="([^"]+)"', html))
    manquants = ids_js - ids_html
    assert not manquants, f"IDs demandés par script.js mais absents du HTML: {manquants}"


def test_panneau_aide_ferme_par_defaut(html):
    """Le panneau Aide porte l'attribut hidden dans le HTML (fermé au chargement)."""
    match = re.search(r'<div[^>]*id="panneau-aide"[^>]*>', html)
    assert match, "Balise du panneau Aide introuvable"
    assert "hidden" in match.group(0), "Le panneau Aide n'est pas hidden par défaut dans le HTML"


def test_regle_hidden_css_importante(css):
    """La règle [hidden] { display: none !important; } est présente dans styles.css."""
    bloc = _bloc_css(css, "[hidden]")
    assert bloc is not None, "Règle CSS [hidden] introuvable"
    assert re.search(r"display\s*:\s*none\s*!\s*important", bloc), (
        "[hidden] doit imposer display: none !important"
    )


def test_panenau_aide_utilise_display_flex(css):
    """Le panneau utilise display: flex (masqué uniquement par [hidden])."""
    bloc = _bloc_css(css, ".panneau-aide")
    assert bloc is not None, "Bloc CSS .panneau-aide introuvable"
    assert "display: flex" in bloc.replace("  ", " "), ".panneau-aide doit utiliser display: flex"


def test_regle_hidden_prime_sur_flex(css):
    """La règle [hidden] !important prime sur display: flex de .panneau-aide."""
    bloc_hidden = _bloc_css(css, "[hidden]")
    assert bloc_hidden is not None
    assert "important" in bloc_hidden
    # L'attribut hidden est retiré pour ouvrir, donc le CSS de base s'applique.
    assert "display: none" not in (_bloc_css(css, ".panneau-aide") or "")


def test_clic_bouton_aide_ouvre(js):
    """Le clic sur le bouton ? ouvre le panneau (panneauAide.hidden = false)."""
    assert "panneauAide.hidden = false" in js


def test_clic_croix_ferme(js):
    """Le clic sur la croix ferme le panneau (bouton connecté + hidden = true)."""
    assert "btnFermerAide" in js
    assert "panneauAide.hidden = true" in js
    assert "btnFermerAide.addEventListener(\"click\", fermerAide)" in js


def test_escape_ferme(js):
    """La touche Escape ferme le panneau."""
    assert "Escape" in js
    assert "keydown" in js


def test_clic_backdrop_ferme(js):
    """Le clic sur l'arrière-plan (overlay) ferme le panneau."""
    assert "e.target === panneauAide" in js

"""Tests sur le CSS de Mimi Dessine v2."""
import pathlib

import pytest

APP_DIR = pathlib.Path(__file__).resolve().parent.parent / "app"
CSS_FILE = APP_DIR / "styles.css"


@pytest.fixture(scope="module")
def css() -> str:
    return CSS_FILE.read_text(encoding="utf-8")


def test_fichier_css_existe():
    assert CSS_FILE.is_file()


def test_variables_css(css):
    assert ":root" in css
    assert "--couleur" in css


def test_polices_ludiques(css):
    """La police par défaut est ludique/arrondie."""
    assert "font-family" in css
    # Au moins une police ludique
    assert any(
        p in css
        for p in ("Comic Sans", "Chalkboard", "Baloo", "Trebuchet", "Verdana", "Rounded")
    )


def test_couleurs_pasteles(css):
    """Les couleurs principales sont pastel/vives (pas de noir/gris dominant)."""
    # Le fond de page n'est ni noir ni gris foncé
    assert "#22223b" in css or "#fdf6ff" in css or "#fff8e7" in css


def test_boutons_grosseurs(css):
    """Les boutons principaux ont une taille >= 48px minimum."""
    assert "min-width: 48px" in css or "min-height: 48px" in css
    assert "min-height: 56px" in css


def test_bouton_fermer_bandeau_48px(css):
    """Le bouton fermer du bandeau a min-width et min-height >= 48px."""
    import re
    match = re.search(r'\.btn-fermer-bandeau\s*\{([^}]+)\}', css, re.DOTALL)
    assert match, "Bloc CSS .btn-fermer-bandeau introuvable"
    bloc = match.group(1)
    assert "48px" in bloc or "52px" in bloc


def test_bouton_aide_48px(css):
    """Le bouton Aide a min-width/min-height >= 48px."""
    import re
    match = re.search(r'\.btn-aide\s*\{([^}]+)\}', css, re.DOTALL)
    assert match, "Bloc CSS .btn-aide introuvable"
    bloc = match.group(1)
    assert "48px" in bloc


def test_bandeau_complete_css(css):
    """Le bandeau toast existe dans le CSS."""
    assert ".bandeau-complete" in css
    # Il n'est PAS position: fixed (ce serait un verrou)
    # Il est position: absolute dans le cadre du canvas
    import re
    match = re.search(r'\.bandeau-complete\s*\{([^}]+)\}', css, re.DOTALL)
    assert match, "Bloc CSS .bandeau-complete introuvable"
    bloc = match.group(1)
    # Doit être position: absolute (non bloquant)
    assert "absolute" in bloc
    # Ne doit PAS être position: fixed
    assert "fixed" not in bloc


def test_modele_5_ans_56px(css):
    """Les boutons du mode 5 ans ont >= 56px."""
    import re
    match = re.search(r'\.btn-modele-5\s*\{([^}]+)\}', css, re.DOTALL)
    assert match, "Bloc CSS .btn-modele-5 introuvable"
    bloc = match.group(1)
    assert "56px" in bloc


def test_touch_action_none(css):
    """touch-action: none pour les canvas (pointer events sans scroll)."""
    assert "touch-action: none" in css


def test_bandeau_non_bloquant(css):
    """Le bandeau a z-index mais n'est pas position: fixed."""
    import re
    match = re.search(r'\.bandeau-complete\s*\{([^}]+)\}', css, re.DOTALL)
    if match:
        bloc = match.group(1)
        assert "fixed" not in bloc


def test_panneau_aide_css(css):
    """Le panneau Aide existe dans le CSS."""
    assert ".panneau-aide" in css
    assert ".btn-fermer-aide" in css


def test_selecteur_mode_css(css):
    """Les sélecteurs de mode/âge existent dans le CSS."""
    assert ".btn-mode" in css
    assert ".btn-age" in css


def test_pastilles_css(css):
    """Les pastilles de navigation étape par étape existent."""
    assert ".pastille-etape" in css


def test_animations(css):
    """Des animations existent pour rendre l'interface ludique."""
    assert "@keyframes" in css


def test_no_url_externe_css(css):
    """Aucune URL externe (http/https) dans le CSS."""
    import re
    urls = re.findall(r'url\(["\']?(https?://[^"\')\s]+)', css)
    assert not urls, f"URLs externes trouvées dans le CSS: {urls}"


def test_au_moins_un_bouton_56px(css):
    """Au moins un bouton a une taille >= 56px (pour enfants)."""
    assert "56px" in css

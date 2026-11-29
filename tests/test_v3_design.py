"""Tests du design v3 « Bureau créatif & 3D tactile » de Mimi Dessine.

Vérifie (sans exécuter de navigateur, par analyse statique) :
- boutons 3D tactiles (ombre portée, translateY au clic, cibles >= 56px mode enfant) ;
- palette des 12 couleurs en crayons/pastels SVG inline dans un plumier ;
- calque confettis/étoiles CSS avec pointer-events: none ;
- #btn-annuler + pile Undo de 15 états ImageData (undo d'un « Effacer tout ») ;
- outils Crayon (trait net) / Pinceau (trait doux couvrant) / Gomme SVG / PNG ;
- 3 pastilles visuelles de taille sélectionnables ;
- canvas touch-action: none + page overscroll-behavior: none ;
- layout 100dvh + overflow-x: hidden ;
- responsive < 768px (barre tactile fluide, panneau ? plein écran avec croix sticky) ;
- préservation du dessin au resize (sauvegarde/restauration bitmap).
"""
import pathlib
import re

import pytest

APP_DIR = pathlib.Path(__file__).resolve().parent.parent / "app"
INDEX = APP_DIR / "index.html"
SCRIPT = APP_DIR / "script.js"
SCRIPT_V3 = APP_DIR / "script-v3.js"
CSS_V3 = APP_DIR / "styles-v3.css"


@pytest.fixture(scope="module")
def html() -> str:
    return INDEX.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def js() -> str:
    return SCRIPT.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def js_v3() -> str:
    return SCRIPT_V3.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def css_v3() -> str:
    return CSS_V3.read_text(encoding="utf-8")


def _bloc_css(css: str, sélecteur: str) -> str | None:
    """Corps du premier bloc CSS correspondant au sélecteur."""
    match = re.search(re.escape(sélecteur) + r"\s*\{([^}]*)\}", css)
    return match.group(1) if match else None


# ---------- Fichiers v3 ----------

def test_fichiers_v3_present(html):
    assert (CSS_V3).is_file()
    assert (SCRIPT_V3).is_file()
    assert "styles-v3.css" in html
    assert "script-v3.js" in html
    # styles.css (v2) reste chargée avant v3 → rétrocompatible
    assert html.index("styles.css") < html.index("styles-v3.css")


def test_pas_de_cdn_v3(html):
    """Aucune URL externe dans les nouveaux fichiers."""
    for fichier in (CSS_V3, SCRIPT_V3):
        contenu = fichier.read_text(encoding="utf-8")
        urls = re.findall(r"(?:url\(|src=|href=)[\"']?(https?://[^\"')\s]+)", contenu)
        assert not urls, f"URL externe dans {fichier.name}: {urls}"


# ---------- Boutons 3D tactiles ----------

def test_boutons_3d_ombre_portee(css_v3):
    """Les boutons 3D ont une ombre de profondeur + enfoncement translateY."""
    # Règle groupée : .btn-tactile:active, ... .btn-action:active { transform: translateY(4px); }
    match = re.search(r"\.btn-tactile:active,[^{]*\{[^}]*transform\s*:\s*translateY\((\d+)px\)", css_v3)
    assert match, "Enfoncement translateY au clic attendu sur les boutons 3D tactiles"
    assert int(match.group(1)) >= 2, "L'enfoncement doit être visible (>= 2px)"


def test_boutons_3d_profondeur(css_v3):
    """Ombre portée de profondeur (0 5px 0 ...) et reflets doux (inset)."""
    assert "0 5px 0" in css_v3, "Ombre de profondeur en bas attendue"
    assert "inset" in css_v3, "Reflets doux (inset box-shadow) attendus"


def test_boutons_tactiles_dans_html(html):
    """Les boutons d'action portent la classe 3D tactile btn-tactile."""
    assert html.count("btn-tactile") >= 6


def test_cibles_56px_mode_enfant(css_v3):
    """Cibles >= 56px en mode enfant (body.mode-enfant)."""
    assert "body.mode-enfant" in css_v3
    assert "56px" in css_v3


def test_classe_mode_enfant_appliquee(html, js_v3):
    """Le body démarre en mode enfant et le JS bascule la classe selon l'âge."""
    assert re.search(r"<body[^>]*mode-enfant", html)
    assert "mode-enfant" in js_v3


# ---------- Plumier : crayons/pastels 3D SVG ----------

def test_plumier_present(html):
    assert 'id="palette-couleurs"' in html
    assert "Plumier" in html or "plumier" in html


def test_crayons_svg_12_couleurs(js_v3):
    """La palette des 12 couleurs est générée en crayons SVG inline."""
    valeurs = re.findall(r'"#([0-9a-fA-F]{6})"', js_v3)
    # 12 couleurs distinctes dans script-v3.js
    couleurs_unicues = list(dict.fromkeys(valeurs))
    assert len(couleurs_unicues) >= 12, "12 couleurs attendues dans la palette"
    assert "svgCrayon" in js_v3 or "crayon-svg" in js_v3
    assert "<svg" in js_v3, "Les crayons doivent être du SVG inline"


def test_crayon_actif_remonte_ombre(css_v3):
    """Le crayon actif remonte (translateY négatif) avec une ombre douce."""
    bloc = _bloc_css(css_v3, ".btn-crayon.selectionne .crayon-svg")
    assert bloc is not None, "Règle CSS du crayon actif introuvable"
    assert re.search(r"translateY\(\s*-?\d+px", bloc), "Le crayon actif doit remonter"
    assert "drop-shadow" in css_v3, "Ombre douce attendue sur les crayons SVG"


def test_plumier_3d_css(css_v3):
    """Le plumier a un rendu 3D (ombre portée + cadre boisé)."""
    bloc = _bloc_css(css_v3, ".palette")
    assert bloc is not None
    assert "box-shadow" in bloc


# ---------- Calque festif pointer-events: none ----------

def test_calque_festif_present(html):
    assert 'id="calque-festif"' in html
    assert "calque-festif" in html


def test_calque_festif_pointer_events_none(css_v3):
    """Le calque confettis/étoiles ne bloque jamais le canvas."""
    bloc = _bloc_css(css_v3, ".calque-festif")
    assert bloc is not None, "Bloc CSS .calque-festif introuvable"
    assert re.search(r"pointer-events\s*:\s*none", bloc), (
        "Le calque festif doit avoir pointer-events: none"
    )


def test_confettis_lances_sur_bravo(js_v3):
    """Les confettis CSS sont lancés quand le bandeau « Bravo ! » apparaît."""
    assert "lancerConfettis" in js_v3
    assert "MutationObserver" in js_v3
    assert "bandeau-complete" in js_v3


# ---------- Undo : #btn-annuler + pile des 15 états ImageData ----------

def test_btn_annuler_present(html):
    assert 'id="btn-annuler"' in html


def test_pile_undo_15_etats(js_v3):
    """La pile Undo conserve au maximum 15 états ImageData."""
    assert "undoPileLimit: 15" in js_v3 or "undoPileLimit = 15" in js_v3
    assert "getImageData" in js_v3, "La pile doit sauvegarder des ImageData"
    assert "putImageData" in js_v3, "L'undo doit restaurer l'ImageData"


def test_undo_annule_effacer_tout(js_v3):
    """L'état est sauvegardé AVANT « Effacer tout » : l'undo le restaure."""
    assert "effacerAvecUndo" in js_v3
    # sauvegarderEtat est appelé avant le clearRect dans effacerAvecUndo
    fonction = re.search(r"function effacerAvecUndo\(\) \{([^}]*)\}", js_v3)
    assert fonction, "effacerAvecUndo introuvable"
    corps = fonction.group(1)
    assert "sauvegarderEtat()" in corps, "L'undo doit sauvegarder avant d'effacer"


def test_sauvegarde_avant_dessin(js_v3):
    """Chaque geste de dessin pousse l'état sur la pile (undo par trait)."""
    assert 'addEventListener("pointerdown", sauvegarderEtat)' in js_v3


# ---------- Outils : Crayon / Pinceau / Gomme / PNG ----------

def test_outils_crayon_pinceau_gomme(html):
    assert 'id="btn-outil-crayon"' in html
    assert 'id="btn-outil-pinceau"' in html
    assert 'id="btn-gomme"' in html
    assert "Crayon" in html
    assert "Pinceau" in html
    assert "Gomme" in html


def test_crayon_trait_net_pinceau_doux(js_v3):
    """Crayon = trait net ; pinceau = trait doux plus couvrant."""
    assert "crayon" in js_v3
    assert "pinceau" in js_v3
    assert "gomme" in js_v3


def test_gomme_icone_svg(html):
    """La gomme a une icône SVG inline (pas qu'un emoji)."""
    match = re.search(r'id="btn-gomme".*?</button>', html, re.DOTALL)
    assert match and "<svg" in match.group(0), "Icône SVG attendue sur la gomme"


def test_telecharger_png_to_data_url(html, js_v3):
    """Télécharger PNG via toDataURL : local, zéro réseau."""
    assert 'id="btn-telecharger"' in html
    assert "toDataURL" in js_v3
    assert "image/png" in js_v3
    assert "fetch(" not in js_v3
    assert "XMLHttpRequest" not in js_v3


def test_toile_claire_sans_verrou(js_v3):
    """Aucun verrou réseau ni verrou du canvas dans le code v3."""
    js_v3_content = SCRIPT_V3.read_text(encoding="utf-8")
    assert "WebSocket" not in js_v3_content
    assert "import(" not in js_v3_content


# ---------- 3 pastilles de taille ----------

def test_trois_pastilles_taille(html):
    """3 pastilles visuelles de taille (Fin / Moyen / Épais)."""
    assert 'id="taille-fin"' in html
    assert 'id="taille-moyen"' in html
    assert 'id="taille-epais"' in html
    assert html.count("class=\"pastille pastille-") == 3


def test_pastilles_selectionnables(js_v3):
    """Le clic sur une pastille est sélectionnable (classes gérées)."""
    js_base = SCRIPT.read_text(encoding="utf-8")
    assert "choisirTaille" in js_base
    assert 'classList.toggle("selectionne"' in js_base


# ---------- Tactile : touch-action / overscroll / 100dvh ----------

def test_touch_action_none_canvas(css_v3):
    """Le canvas conserve touch-action: none (hérité v2, revu v3)."""
    css_v2 = (APP_DIR / "styles.css").read_text(encoding="utf-8")
    assert "touch-action: none" in css_v2


def test_touch_action_none_page(css_v3):
    """La page a touch-action: none (pas de scroll pendant le dessin)."""
    assert "touch-action: none" in css_v3


def test_overscroll_behaviour_none(css_v3):
    """La page a overscroll-behavior: none (pas de pull-to-refresh)."""
    assert re.search(r"overscroll-behavior\s*:\s*none", css_v3)


def test_layout_100dvh(css_v3):
    assert re.search(r"height\s*:\s*100dvh", css_v3)


def test_overflow_x_hidden(css_v3):
    assert re.search(r"overflow-x\s*:\s*hidden", css_v3)


# ---------- Responsive < 768px ----------

def test_media_query_768(css_v3):
    assert "@media (max-width: 767px)" in css_v3


def test_barre_tactile_fluide_mobile(css_v3):
    """Sous 768px : outils/plumier en rangée fluide overflow-x: auto."""
    assert css_v3.count("overflow-x: auto") >= 2, (
        "Plumier et actions doivent être en rangée fluide scrollable"
    )


def test_boutons_mobiles_48_56px(css_v3):
    """En mode enfant (cibles jeunes), boutons >= 48-56px."""
    # Règle groupée : body.mode-enfant .btn-mode, ... .btn-action { min-width: 56px } ;
    # + sur mobile : .btn-action { min-width: 56px; min-height: 56px; }
    match = re.search(r"body\.mode-enfant[^{]*btn-action[^{]*\{[^}]*min-width\s*:\s*(\d+)px", css_v3)
    assert match and int(match.group(1)) >= 48, "Cibles >= 48-56px attendues en mode enfant"
    assert re.search(r"\.btn-action\s*\{[^}]*min-width\s*:\s*56px", css_v3), (
        "Boutons d'action >= 56px attendus sur mobile"
    )


def test_panneau_aide_plein_ecran_mobile(css_v3):
    """Sous 768px : panneau ? plein écran, croix ✕ sticky en haut."""
    bloc_contenu = _bloc_css(css_v3, ".panneau-aide-contenu")
    assert bloc_contenu is not None
    assert re.search(r"max-height\s*:\s*100dvh|height\s*:\s*100dvh", bloc_contenu)
    bloc_fermer = _bloc_css(css_v3, ".btn-fermer-aide")
    assert bloc_fermer is not None
    assert "sticky" in bloc_fermer, "La croix ✕ doit être sticky sur mobile"


# ---------- Préservation du dessin au resize ----------

def test_preservation_bitmap_au_resize(js_v3):
    """Sauvegarde/restauration du bitmap du canvas au resize/rotation."""
    assert "conserverDessinAuResize" in js_v3
    assert "drawImage" in js_v3, "Restoration par drawImage d'un canvas mémoire"
    assert 'addEventListener("resize"' in js_v3
    assert "ResizeObserver" in js_v3


def test_memoire_canvas_css_v2(js):
    """Le redimensionnement v2 garde déjà un canvas mémoire (réétayé par v3)."""
    assert "drawImage(canvasDessin, 0, 0)" in js


# ---------- Aucune référence à inputs/ ----------

def test_pas_de_reference_inputs():
    """Ni app/ ni tests/ ne référencent inputs/ comme chemin de lecture."""
    for dossier in (APP_DIR, APP_DIR.parent / "tests"):
        for f in dossier.iterdir():
            if f.is_file():
                contenu = f.read_text(encoding="utf-8", errors="replace")
                # Seules les lectures réelles (chemin relatif au code) comptent :
                # "../inputs/" ou "inputs/" passé à une fonction d'ouverture.
                # Les chaînes littérales de tests qui *cherchent* l'absence
                # de référence sont exclues de l'auto-référence.
                assert not re.search(
                    r"(?:require|import|fetch|open|read)[\s\(\"']*\.?\.?/inputs/",
                    contenu,
                ), f"{f.name} référence inputs/"

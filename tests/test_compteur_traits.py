"""Tests du compteur de traits dans la barre d'outils (gate-d78cfa0b…).

Étape « Compteur de traits dans la barre d'outils » + note d'essai de
Mounir (annulation chronologique unique + points sans glisser).
Les tests sont autonomes (lecture statique des fichiers app/), sans
dépendance externe ni accès réseau.
"""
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


def _bloc_fonction(js: str, nom: str) -> str:
    """Extrait le corps d'une fonction `function nom(...)` de script.js."""
    marqueur = "function " + nom + "("
    debut = js.find(marqueur)
    assert debut != -1, f"La fonction {nom}() n'existe pas dans app/script.js"
    accolade_ouverture = js.find("{", debut)
    assert accolade_ouverture != -1, f"Accolade ouvrante de {nom}() introuvable"
    profondeur = 0
    for i in range(accolade_ouverture, len(js)):
        if js[i] == "{":
            profondeur += 1
        elif js[i] == "}":
            profondeur -= 1
            if profondeur == 0:
                return js[debut : i + 1]
    pytest.fail(f"Accolade fermante de {nom}() introuvable")


# ---------- AC1 : présence de l'élément et texte initial ----------

def test_element_compteur_present_html(html):
    """L'élément #compteurTraits existe dans le HTML."""
    assert 'id="compteurTraits"' in html, (
        "L'élément <span id=\"compteurTraits\"> est absent de app/index.html"
    )


def test_compteur_est_un_span(html):
    """Le compteur est un élément <span>."""
    assert re.search(r'<span[^>]*id="compteurTraits"[^>]*>', html), (
        "L'élément compteurTraits n'est pas un <span>"
    )


def test_compteur_texte_initial_zero(html):
    """Au chargement, le compteur affiche « Traits : 0 »."""
    assert re.search(
        r'<span[^>]*id="compteurTraits"[^>]*>\s*Traits : 0\s*</span>', html
    ), "Le texte initial du compteur n'est pas « Traits : 0 »"


def test_compteur_id_unique(html):
    """L'ID compteurTraits apparaît une seule fois dans le HTML."""
    assert html.count('id="compteurTraits"') == 1, (
        "L'ID compteurTraits n'est pas unique dans le HTML"
    )


def test_compteur_dans_barre_outils(html):
    """Le compteur est dans la barre d'outils (nav barre-modes, avec modes/aide)."""
    match = re.search(r'<nav[^>]*class="barre-modes".*?</nav>', html, re.DOTALL)
    assert match, "La barre d'outils (nav.barre-modes) est introuvable"
    assert 'id="compteurTraits"' in match.group(0), (
        "Le compteur n'est pas dans la barre d'outils"
    )


def test_compteur_styles_css(css):
    """Le compteur a son propre style dans styles.css."""
    assert ".compteur-traits" in css, (
        "Le style .compteur-traits est absent de styles.css"
    )


# ---------- Logique de base du compteur (AC2/AC3/AC4) ----------

def test_variable_compteur_initialisee_zero(js):
    """La variable compteurTraits est initialisée à 0."""
    assert re.search(r"let compteurTraits = 0", js), (
        "La variable compteurTraits n'est pas initialisée à 0"
    )


def test_fonction_majCompteurTraits(js):
    """La fonction majCompteurTraits() met à jour le texte de l'élément."""
    bloc = _bloc_fonction(js, "majCompteurTraits")
    assert "Traits : " in bloc, (
        "majCompteurTraits() ne construit pas le texte « Traits : N »"
    )
    assert "textContent" in bloc, (
        "majCompteurTraits() ne met pas à jour textContent"
    )
    assert "compteurTraits" in bloc


def test_maj_compteur_initialisation(js):
    """Le compteur est rafraîchi à l'initialisation (texte initial garanti)."""
    bloc_init = _bloc_fonction(js, "initialiser")
    assert "majCompteurTraits()" in bloc_init, (
        "initialiser() n'appelle pas majCompteurTraits()"
    )


def test_increment_a_fait_de_trait(js):
    """Le compteur est incrémenté à chaque fin de trait (pointerup)."""
    bloc_fin = _bloc_fonction(js, "terminerDessin")
    assert "compteurTraits++" in bloc_fin, (
        "terminerDessin() n'incrémente pas compteurTraits"
    )
    assert "majCompteurTraits()" in bloc_fin, (
        "terminerDessin() n'appelle pas majCompteurTraits()"
    )


def test_effacer_tout_remise_a_zero(js):
    """Effacer tout remet compteurTraits à 0 et rafraîchit l'affichage."""
    bloc = _bloc_fonction(js, "effacerTout")
    assert "compteurTraits = 0" in bloc, (
        "effacerTout() ne remet pas compteurTraits à 0"
    )
    assert "majCompteurTraits()" in bloc, (
        "effacerTout() n'appelle pas majCompteurTraits()"
    )


def test_annuler_decrement_min_zero(js):
    """Annuler décrémente compteurTraits sans descendre sous 0."""
    bloc = _bloc_fonction(js, "annuler")
    assert "Math.max(0, compteurTraits - 1)" in bloc, (
        "annuler() n'applique pas le plancher « min 0 » au compteur"
    )
    assert "majCompteurTraits()" in bloc, (
        "annuler() n'appelle pas majCompteurTraits()"
    )


# ---------- Note Mounir 1 : une seule histoire d'annulation chronologique ----------

def test_effacer_tout_est_une_action_annulable(js):
    """Effacer tout pousse un instantané : c'est une étape de l'histoire,
    pas une pile à part. Annuler après un Effacer tout ramène le dessin."""
    bloc = _bloc_fonction(js, "effacerTout")
    assert "pousserInstantane()" in bloc, (
        "effacerTout() ne pousse pas d'instantané dans l'historique"
    )


def test_une_seule_pile_historique(js):
    """Il n'existe qu'une pile d'historique (pas de pile séparée pour l'effacement)."""
    piles = re.findall(r"pile\s*:\s*\[\s*\]", js)
    assert len(piles) == 1, (
        f"Plusieurs piles d'historique trouvées : {len(piles)}"
    )
    assert "historique.pile.pop()" in js


def test_annuler_retire_toujours_la_derniere_action(js):
    """Annuler poppe l'instantané le plus récent (ordre chronologique)."""
    bloc = _bloc_fonction(js, "annuler")
    assert "historique.pile.pop()" in bloc


def test_au_dela_de_15_actions_l_ancienne_est_ecartee(js):
    """Au-delà de 15 actions, l'ancienne est écartée (shift)."""
    assert "historique.pile.length > historique.max" in js
    assert "historique.pile.shift()" in js
    assert "MAX_TRAITS_UNDO = 15" in js


# ---------- Note Mounir 2 : un appui sans glisser dessine un point ----------

def test_touche_sans_glisser_dessine_un_point(js):
    """Une touche sans glisser dessine un disque plein (pas un point invisible)."""
    bloc_seg = _bloc_fonction(js, "tracerSegment")
    assert "x0 === x1 && y0 === y1" in bloc_seg, (
        "tracerSegment() ne détecte pas le cas sans glisser (début == fin)"
    )
    assert "tracerPoint(" in bloc_seg, (
        "tracerSegment() n'appelle pas tracerPoint() en cas d'appui sans glisser"
    )


def test_tracer_point_disque_plein(js):
    """tracerPoint() dessine un disque plein de la taille et couleur du pinceau."""
    bloc = _bloc_fonction(js, "tracerPoint")
    assert "arc(" in bloc, "tracerPoint() n'utilise pas ctx.arc pour le disque"
    assert "fill()" in bloc, "tracerPoint() ne fait pas fill() (disque plein)"
    assert "etat.couleur" in bloc, (
        "tracerPoint() n'utilise pas la couleur du pinceau"
    )
    assert "etat.taille" in bloc, (
        "tracerPoint() n'utilise pas la taille du pinceau"
    )


def test_appui_simple_compte_pour_un_trait(js):
    """Aucun seuil de distance : tout appui suivi d'un relâchement compte.

    demarrerDessin ne dessine plus un trait de longueur nulle au pointerdown ;
    le compteur est incrémenté au pointerup, point ou trait."""
    bloc_deb = _bloc_fonction(js, "demarrerDessin")
    assert "compteurTraits++" not in bloc_deb, (
        "Le compteur ne doit pas incrémenter au pointerdown"
    )
    bloc_fin = _bloc_fonction(js, "terminerDessin")
    assert "compteurTraits++" in bloc_fin


def test_annonces_point_compteur_html(html):
    """Le panneau Aide mentionne le compteur et les points."""
    assert "compteur" in html.lower()


# ---------- Intégration : câblage JS ↔ HTML ----------

def test_js_lit_lelement_compteur(js):
    """Le JS récupère l'élément compteurTraits via getElementById."""
    assert 'getElementById("compteurTraits")' in js, (
        "script.js ne récupère pas l'élément compteurTraits"
    )


def test_au_chargement_texte_initial_garanti(js, html):
    """Le HTML initial et le JS sont cohérents sur « Traits : 0 » au chargement."""
    assert "Traits : 0" in html
    assert re.search(r'"Traits : " \+ compteurTraits', js)

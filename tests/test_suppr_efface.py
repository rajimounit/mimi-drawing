"""Tests de l'effacement du dessin par la touche Suppr (Delete).

Étape gate-59efb4103e3b4d04b90363625d655313 : quand l'enfant appuie sur la
touche Suppr, tout le dessin est effacé, comme avec le bouton Effacer tout.
Les tests sont autonomes (lecture statique des fichiers app/), sans dépendance
externe ni accès réseau.
"""
import pathlib

import pytest

APP_DIR = pathlib.Path(__file__).resolve().parent.parent / "app"
SCRIPT = APP_DIR / "script.js"


@pytest.fixture(scope="module")
def js() -> str:
    return SCRIPT.read_text(encoding="utf-8")


def _bloc_effacer_tout(js: str) -> str:
    """Extrait le corps de la fonction effacerTout() du script."""
    marqueur = "function effacerTout()"
    debut = js.find(marqueur)
    assert debut != -1, "La fonction effacerTout() n'existe pas dans app/script.js"
    accolade_ouverture = js.find("{", debut)
    assert accolade_ouverture != -1, "Accolade ouvrante de effacerTout() introuvable"
    profondeur = 0
    for i in range(accolade_ouverture, len(js)):
        if js[i] == "{":
            profondeur += 1
        elif js[i] == "}":
            profondeur -= 1
            if profondeur == 0:
                return js[debut : i + 1]
    pytest.fail("Accolade fermante de effacerTout() introuvable")


def test_ecouteur_keydown_registre_sur_document(js):
    """Le handler clavier est enregistré via addEventListener('keydown') sur document."""
    assert "addEventListener(\"keydown\"" in js or "addEventListener('keydown'" in js, (
        "Aucun addEventListener('keydown') dans app/script.js"
    )


def test_handler_verifie_touche_delete(js):
    """Le handler compare la touche pressée à 'Delete' (touche Suppr)."""
    assert "e.key !== \"Delete\"" in js or "e.key === \"Delete\"" in js, (
        "Le handler ne vérifie pas la touche 'Delete'"
    )


def test_handler_appelle_effacer_tout(js):
    """Le handler Suppr appelle la même fonction que le bouton Effacer tout (effacerTout)."""
    assert "effacerTout()" in js, "effacerTout() n'est nulle part appelé dans app/script.js"
    # Le bouton Effacer tout câble aussi effacerTout (pas de duplication de logique)
    assert 'btnEffacer.addEventListener("click", effacerTout)' in js, (
        "Le bouton Effacer tout ne câble pas effacerTout directement"
    )


def test_handler_protege_champs_texte(js):
    """L'effacement est ignoré si le focus est sur un champ INPUT ou TEXTAREA."""
    assert "INPUT" in js and "TEXTAREA" in js, (
        "Le handler ne protège pas les champs de texte (INPUT/TEXTAREA)"
    )
    assert "tagName" in js, "Le handler ne vérifie pas le tagName de la cible"


def test_effacer_tout_utilise_clearrect():
    """La logique d'effacement vide bien le canvas via clearRect."""
    js = SCRIPT.read_text(encoding="utf-8")
    bloc = _bloc_effacer_tout(js)
    assert "clearRect(0, 0, canvasDessin.width, canvasDessin.height)" in bloc, (
        "effacerTout() n'appelle pas clearRect sur tout le canvas"
    )


def test_effacer_tout_reinitialise_bandeau():
    """L'effacement réinitialise l'état du bandeau (même résultat observable que le bouton)."""
    js = SCRIPT.read_text(encoding="utf-8")
    bloc = _bloc_effacer_tout(js)
    assert "completAnnonce = false" in bloc, (
        "effacerTout() ne réinitialise pas completAnnonce"
    )
    assert "masquerBandeau()" in bloc, (
        "effacerTout() n'appelle pas masquerBandeau()"
    )


def test_api_native_keydown():
    """Le code utilise des API natives du navigateur (addEventListener + keydown)."""
    js = SCRIPT.read_text(encoding="utf-8")
    assert "document.addEventListener" in js, "addEventListener natif absent"
    assert "keydown" in js, "évènement 'keydown' absent"


"""Tests du pied de page Mimi Dessine v3 (gate-98293808451d4ab1b5c5fe505d004c34)."""
import pathlib

import pytest

APP_DIR = pathlib.Path(__file__).resolve().parent.parent / "app"
INDEX = APP_DIR / "index.html"


@pytest.fixture(scope="module")
def html() -> str:
    return INDEX.read_text(encoding="utf-8")


def _bloc_footer(html: str) -> str:
    """Retourne le contenu (textes) du (unique) bloc <footer>...</footer>."""
    debut = html.find("<footer")
    assert debut != -1, "Aucune balise <footer> dans app/index.html"
    fin = html.find("</footer>", debut)
    assert fin != -1, "Balise </footer> fermante introuvable"
    return html[debut : fin + len("</footer>")]


def test_pied_de_page_present(html):
    """Le pied de page existe dans le DOM."""
    assert "<footer" in html
    assert "</footer>" in html


def test_pied_de_page_unique(html):
    """Il n'existe qu'un seul pied de page dans le DOM."""
    assert html.count("<footer") == 1, "Plusieurs balises <footer> détectées"
    assert html.count("</footer>") == 1, "Plusieurs balises </footer> détectées"
    assert html.count('role="contentinfo"') == 1, "Plusieurs éléments contentinfo détectés"


def test_pied_contient_version_v3(html):
    """Le pied de page contient « Mimi Dessine · v3 »."""
    bloc = _bloc_footer(html)
    assert "Mimi Dessine · v3" in bloc, "« Mimi Dessine · v3 » absent du pied de page"


def test_pied_conserve_texte_actuel(html):
    """Le texte actuel du pied de page reste inchangé."""
    bloc = _bloc_footer(html)
    assert "Fait avec 💛 pour les petits artistes de 5 à 7 ans et plus !" in bloc, (
        "Le texte original du pied de page a été modifié"
    )


def test_pied_v3_apres_texte_original(html):
    """« Mimi Dessine · v3 » est ajouté sans remplacer le texte actuel."""
    bloc = _bloc_footer(html)
    idx_original = bloc.find("Fait avec 💛")
    idx_v3 = bloc.find("Mimi Dessine · v3")
    assert idx_original != -1 and idx_v3 != -1
    assert idx_v3 > idx_original, "Le texte v3 doit suivre le texte original"

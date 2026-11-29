"""Tests des styles CSS (tailles des boutons, couleurs, responsive)."""

import re
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parent.parent
CSS_FICHIER = RACINE / "app" / "styles.css"


@pytest.fixture(scope="module")
def css():
    return CSS_FICHIER.read_text(encoding="utf-8")


# ----------------------------------------------------------------------
# Base du fichier CSS
# ----------------------------------------------------------------------


class TestBaseCss:
    def test_fichier_css_existe(self):
        assert CSS_FICHIER.is_file(), "app/styles.css doit exister"

    def test_variables_css_definies(self, css):
        assert ":root" in css
        assert re.search(r"--fond-page\s*:", css)
        assert re.search(r"--taille-bouton\s*:\s*\d+px", css)

    def test_fond_pastel(self, css):
        # Le fond de page doit être pastel (clair), ex. #fdf6ff.
        m = re.search(r"--fond-page\s*:\s*(#[0-9a-fA-F]{6})\s*;", css)
        assert m, "La variable --fond-page doit être définie"
        couleur = m.group(1).lstrip("#")
        r = int(couleur[0:2], 16)
        g = int(couleur[2:4], 16)
        b = int(couleur[4:6], 16)
        assert r > 200 and g > 200 and b > 200, (
            "Le fond doit être pastel (clair)"
        )


# ----------------------------------------------------------------------
# Couleurs vives de la palette
# ----------------------------------------------------------------------


class TestCouleurs:
    def test_douze_variables_couleurs(self, css):
        # Les 12 couleurs de la palette doivent être en variables CSS.
        variables = [
            f"--couleur-{i}" for i in range(1, 13)
        ]
        for variable in variables:
            assert re.search(rf"{variable}\s*:\s*#[0-9a-fA-F]{{6}}", css), (
                f"La variable {variable} doit être définie avec un hex"
            )

    def test_couleurs_vives(self, css):
        # Vérifie qu'au moins quelques variables ont un canal saturé.
        def canal_sature(hexa):
            hexa = hexa.lstrip("#")
            r = int(hexa[0:2], 16)
            g = int(hexa[2:4], 16)
            b = int(hexa[4:6], 16)
            return max(r, g, b) - min(r, g, b) >= 60

        valeurs = re.findall(r"--couleur-\d+\s*:\s*(#[0-9a-fA-F]{6})", css)
        vives = sum(1 for v in valeurs if canal_sature(v))
        assert vives >= 8, (
            f"Attendu au moins 8 couleurs vives, trouvé {vives}"
        )


# ----------------------------------------------------------------------
# Boutons (taille >= 48px, arrondis)
# ----------------------------------------------------------------------


class TestBoutons:
    def test_boutons_au_moins_48px(self, css):
        # Chaque classe de bouton doit garantir min-height/min-width 48px.
        classes = [
            ".btn-couleur",
            ".btn-taille",
            ".btn-action",
            ".btn-exercice",
        ]
        for classe in classes:
            m = re.search(rf"{classe}\s*\{{([^}}]*)\}}", css)
            assert m, f"La règle {classe} doit être définie"
            corps = m.group(1)
            hauteur_ok = (
                "min-height: 48px" in corps
                or "height: var(--taille-bouton)" in corps
            )
            assert hauteur_ok, (
                f"{classe} doit avoir min-height 48px (ou --taille-bouton)"
            )
            assert "min-width: 48px" in corps, (
                f"{classe} doit avoir min-width 48px"
            )

    def test_boutons_arrondis(self, css):
        m = re.search(r"--rayon-bouton\s*:\s*(\d+)px", css)
        assert m, "La variable --rayon-bouton doit être définie"
        rayon = int(m.group(1))
        assert rayon >= 16, "Les boutons doivent être bien arrondis"

    def test_couleur_bouton_primaire(self, css):
        assert re.search(r"--btn-primaire\s*:\s*#[0-9a-fA-F]{6}", css)
        assert re.search(r"--btn-actif\s*:\s*#[0-9a-fA-F]{6}", css)


# ----------------------------------------------------------------------
# Responsive (mobile / desktop)
# ----------------------------------------------------------------------


class TestResponsive:
    def test_media_queries_presentes(self, css):
        mqs = re.findall(r"@media\s*\(([^)]+)\)", css)
        assert mqs, "Au moins une @media doit être présente"
        assert any("max-width" in m for m in mqs), (
            "Une @media max-width (mobile) doit exister"
        )

    def test_canvas_adaptatif(self, css):
        # Le canvas doit s'étendre à 100 % de sa boîte.
        assert "width: 100%" in css
        # La zone canvas s'adapte via flex ou aspect-ratio.
        assert "flex" in css

    def test_unites_relatives_ou_flex(self, css):
        # Utilisation de clamp() pour la typographie responsive.
        assert "clamp(" in css, (
            "La typographie doit utiliser clamp() pour le responsive"
        )

    def test_grille_palette_responsive(self, css):
        # Sur mobile, la palette change de nombre de colonnes.
        assert "grid-template-columns" in css
        assert "repeat(" in css


# ----------------------------------------------------------------------
# Animations CSS simples
# ----------------------------------------------------------------------


class TestAnimations:
    def test_keyframes_presentes(self, css):
        assert "@keyframes" in css, "Au moins une @keyframes doit exister"

    def test_transitions(self, css):
        assert "transition" in css, (
            "Des transitions CSS simples sont attendues"
        )


# ----------------------------------------------------------------------
# Absence de dépendances externes dans le CSS
# ----------------------------------------------------------------------


class TestDependances:
    def test_aucun_url_external(self, css):
        urls = re.findall(r'url\(([^)]+)\)', css)
        for u in urls:
            u = u.strip().strip("'\"")
            assert "://" not in u and not u.startswith("http"), (
                f"URL externe interdite dans le CSS : {u}"
            )

    def test_aucun_import(self, css):
        assert not re.search(r"^\s*@import\b", css, re.MULTILINE), (
            "Aucun @import externe autorisé"
        )

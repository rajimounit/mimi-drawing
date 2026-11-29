"""Tests de la structure HTML, de la logique JS et de l'accessibilité.

Le projet est une page web auto-suffisante (aucun CDN, aucun fetch)
pour un atelier de dessin destiné aux enfants +7.
"""

import re
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parent.parent
APP = RACINE / "app"
HTML_FICHIER = APP / "index.html"
JS_FICHIER = APP / "script.js"
CSS_FICHIER = APP / "styles.css"


# ----------------------------------------------------------------------
# Chargement des fichiers sous test
# ----------------------------------------------------------------------


@pytest.fixture(scope="module")
def html():
    return HTML_FICHIER.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def js():
    return JS_FICHIER.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def css():
    return CSS_FICHIER.read_text(encoding="utf-8")


# ----------------------------------------------------------------------
# Structure HTML de base
# ----------------------------------------------------------------------


class TestStructureHtml:
    def test_fichier_html_existe(self):
        assert HTML_FICHIER.is_file(), "app/index.html doit exister"

    def test_balise_doctype(self, html):
        assert html.lstrip().lower().startswith("<!doctype html>")

    def test_langue_francaise(self, html):
        assert 'lang="fr"' in html

    def test_balise_canvas(self, html):
        assert "canvas" in html
        assert 'id="canvas-dessin"' in html

    def test_canvas_guide_present(self, html):
        assert 'id="canvas-guide"' in html, (
            "Le canvas de fond pour les exercices guidés doit exister"
        )

    def test_lien_feuille_de_style(self, html):
        assert 'href="styles.css"' in html

    def test_lien_script(self, html):
        assert 'src="script.js"' in html

    def test_bouton_effacer_tout(self, html):
        assert 'id="btn-effacer"' in html
        assert "Effacer tout" in html

    def test_bouton_gomme(self, html):
        assert 'id="btn-gomme"' in html
        assert "Gomme" in html

    def test_boutons_taille(self, html):
        for identifiant in ("taille-fin", "taille-moyen", "taille-epais"):
            assert f'id="{identifiant}"' in html, (
                f"Le bouton {identifiant} doit être présent"
            )

    def test_boutons_exercices(self, html):
        for forme in ("cercle", "carré", "étoile", "maison"):
            assert f'data-forme="{forme}"' in html, (
                f"Le bouton d'exercice {forme} doit être présent"
            )

    def test_zone_palette_couleurs(self, html):
        assert 'id="palette-couleurs"' in html


# ----------------------------------------------------------------------
# Logique JS (extraction et vérification des fonctions clés)
# ----------------------------------------------------------------------


class TestLogiqueJs:
    def test_fichier_js_existe(self):
        assert JS_FICHIER.is_file(), "app/script.js doit exister"

    def test_douze_couleurs_definies(self, js):
        # Extrait la liste COULEURS (valeurs hexadécimales).
        assert "COULEURS" in js, "La liste COULEURS doit être définie"
        valeurs = re.findall(r"valeur:\s*\"#([0-9a-fA-F]{6})\"", js)
        assert len(valeurs) >= 12, (
            f"Attendu au moins 12 couleurs, trouvé {len(valeurs)}"
        )

    def test_trois_tailles_de_pinceau(self, js):
        m = re.search(r"TAILLES\s*=\s*\{([^}]+)\}", js)
        assert m, "La constante TAILLES doit être définie"
        corps = m.group(1)
        assert re.search(r"fin\s*:\s*\d+", corps)
        assert re.search(r"moyen\s*:\s*\d+", corps)
        assert re.search(r"epais\s*:\s*\d+", corps)

    def test_fonction_gomme_presente(self, js):
        assert "gomme" in js.lower(), "La logique de gomme doit être présente"
        assert "destination-out" in js, (
            "La gomme doit utiliser le mode destination-out"
        )

    def test_fonction_effacer_tout(self, js):
        assert "effacerTout" in js, "La fonction effacerTout doit exister"
        assert "clearRect" in js

    def test_evenements_pointer(self, js):
        for evenement in ("pointerdown", "pointermove", "pointerup"):
            assert f'"{evenement}"' in js or f"'{evenement}'" in js, (
                f"L'événement {evenement} doit être écouté"
            )

    def test_formes_guides_definies(self, js):
        assert "FORMES" in js
        for forme in ("cercle", "carré", "étoile", "maison"):
            assert re.search(rf'\b{forme}\b\s*[:=(]', js), (
                f"La forme guidée {forme} doit être définie"
            )

    def test_traced_en_pointilles(self, js):
        assert "setLineDash" in js, (
            "Le tracé guide doit utiliser un pointillé (setLineDash)"
        )

    def test_detection_completion(self, js):
        assert "calculerCouverture" in js, (
            "La détection de complétion (couverture) doit exister"
        )
        assert "getImageData" in js

    def test_encouragements(self, js):
        assert "ENCOURAGEMENTS" in js
        assert "encouragementAleatoire" in js


# ----------------------------------------------------------------------
# Accessibilité (aria, labels)
# ----------------------------------------------------------------------


class TestAccessibilite:
    def test_canvas_aria_label(self, html):
        m = re.search(
            r'<canvas[^>]*id="canvas-dessin"[^>]*aria-label="[^"]+"', html
        )
        assert m, "Le canvas de dessin doit porter un aria-label"

    def test_groupes_role_group(self, html):
        assert html.count('role="group"') >= 3, (
            "La palette, les tailles et les actions doivent être "
            "groupés avec role=group"
        )

    def test_boutons_aria_label(self, html):
        boutons = re.findall(
            r'<button[^>]*aria-label="[^"]+"[^>]*>', html
        )
        assert len(boutons) >= 6, (
            "Les boutons principaux doivent porter des aria-label"
        )

    def test_gomme_aria_pressed(self, html):
        m = re.search(
            r'<button[^>]*id="btn-gomme"[^>]*aria-pressed="[^"]+"', html
        )
        assert m, "Le bouton gomme doit porter aria-pressed"

    def test_bandeau_aria_live(self, html):
        m = re.search(r'aria-live="polite"', html)
        assert m, "Le bandeau de félicitations doit être un status aria-live"

    def test_roles_structuraux(self, html):
        for role in ('role="banner"', 'role="main"', 'role="contentinfo"'):
            assert role in html, f"Le rôle {role} doit être présent"


# ----------------------------------------------------------------------
# Auto-suffisance (aucune dépendance externe)
# ----------------------------------------------------------------------


class TestAutoSuffisance:
    def test_aucun_cdn_external(self, html):
        # Aucun URL http(s) externe dans le HTML.
        urls = re.findall(r'https?://[^\s"\']+', html)
        assert not urls, f"URL externes interdites : {urls}"

    def test_aucun_fetch_reseau(self, js):
        assert "fetch(" not in js, "Aucun fetch réseau autorisé"
        assert "XMLHttpRequest" not in js
        assert "import(" not in js

    def test_lien_rel_stylesheet_local(self, html):
        liens = re.findall(r'<link[^>]+>', html)
        for lien in liens:
            assert "href=" in lien
            m = re.search(r'href="([^"]+)"', lien)
            assert m and "://" not in m.group(1), (
                f"Le lien <link> doit être local : {lien}"
            )

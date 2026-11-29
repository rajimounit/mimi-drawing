# Rapport — Atelier de dessin interactif « Mimi Dessine » (+7)

Page HTML unique auto-suffisante (`app/index.html`) + CSS séparé (`app/styles.css`) + JS (`app/script.js`), sans aucune dépendance externe (pas de CDN, pas de fetch).
Le canvas de dessin plein écran gère souris et tactile via Pointer Events (`pointerdown/move/up` + `setPointerCapture`, `touch-action: none`).
La palette propose 12 couleurs vives (boutons ronds ≥ 48 px), 3 tailles de pinceau (fin/moyen/épais), une gomme (mode `destination-out`) et un bouton « Effacer tout ».
Le mode « Exercice guidé » trace en pointillés (`setLineDash`) cercle, carré, étoile et maison sur un canvas de fond dédié.
La détection de complétion analyse la couverture des points cibles (`getImageData` + rayon de tolérance) et déclenche un bandeau d'encouragement aléatoire.
Le design est ludique : fond pastel en variables CSS, boutons arrondis ≥ 48 px, polices arrondies système, animations CSS simples (rebond, tremble).
La mise en page est responsive (flexbox, `aspect-ratio`, `clamp()`, `@media` mobile/très petits écrans) et le canvas se redimensionne via `resize` + `ResizeObserver`.
Accessibilité : `role` structuraux, `aria-label` sur le canvas et les boutons, `aria-pressed` sur la gomme, bandeau `aria-live="polite"`.
Tests : `tests/test_page.py` (structure HTML, fonctions clés JS, accessibilité, auto-suffisance) et `tests/test_css.py` (variables, 12 couleurs, boutons ≥ 48 px, responsive, animations, aucune dépendance) — tous passants, Ruff sans erreur.
Retour arrière possible par `git revert` du commit du projet ; le pilote clôture le worktree et applique le patch après relecture.

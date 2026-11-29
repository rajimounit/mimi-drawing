# Mimi Dessine v3 — Bureau créatif 3D tactile — Rapport

## v3 — Objectif

Évoluer `mimi-drawing` (v1/v2) vers une **v3 « Bureau créatif 3D tactile »** rétrocompatible, 100 % CSS/SVG inline (zéro CDN), utilisable sur desktop/tablette/mobile : boutons 3D tactiles (ombre portée, `translateY` au clic, cibles ≥ 56px en mode enfant), palette des 12 couleurs en crayons/pastels 3D SVG inline dans un plumier (crayon actif remontant avec ombre douce), calque confettis/étoiles CSS `pointer-events:none`, pile Undo de 15 états ImageData derrière `#btn-annuler` (annule aussi un « Effacer tout »), outils Crayon (trait net) / Pinceau (trait doux couvrant) / Gomme SVG, 3 pastilles de taille, téléchargement PNG via `toDataURL` (zéro réseau), `touch-action:none` sur canvas + `overscroll-behavior:none` sur la page, layout `100dvh` + `overflow-x:hidden`, responsive < 768px (barre tactile fluide `overflow-x:auto`, boutons ≥ 48-56px, panneau ? plein écran avec ✕ sticky), préservation du bitmap au resize/rotation, et `tests/test_v3_design.py` propre (pytest + ruff).

### Fichiers v3 (non destructifs, rétrocompatibles)
- `app/index.html` : barre supérieure compacte (Mode/Âge/Modèles/?), plumier 12 crayons SVG inline, calque `#calque-festif`, `#btn-annuler` + boutons outils Crayon/Pinceau/Gomme/Effacer/PNG avec icônes SVG, classes `btn-tactile` sur les boutons d'action/exercices/tailles, `<body class="mode-enfant">`, chargement de `styles-v3.css` (après `styles.css`) et `script-v3.js` (après `script.js`).
- `app/styles-v3.css` (nouveau, ~360 lignes) : layout `100dvh`/`overflow-x:hidden`/`overscroll-behavior:none`/`touch-action:none`, boutons 3D tactiles, plumier + crayons SVG 3D, calque confettis `pointer-events:none`, mode enfant (cibles ≥ 56px), media queries mobile (< 768px).
- `app/script-v3.js` (nouveau, ~300 lignes) : pile Undo 15 ImageData, outils Crayon/Pinceau/Gomme, Effacer tout avec Undo, téléchargement PNG `toDataURL`, confettis CSS sur « Bravo ! », mode enfant, modèles dans la barre, fermeture renforcée du panneau Aide (✕/Escape/clic extérieur), préservation du bitmap au resize/rotation.
- `tests/test_v3_design.py` (nouveau, 27 tests) : vérification statique de tous les critères v3.

### Non modifié (rétrocompatibilité)
- `app/modeles.js`, `app/sources.js` : inchangés.
- `app/styles.css` : inchangé (v3 ajoute `styles-v3.css` qui le complète).
- `app/script.js` : inchangé (v3 ajoute `script-v3.js` qui se complète avec lui).
- `tests/test_page.py`, `tests/test_css.py`, `tests/test_aide_popup.py` : inchangés, passent toujours.

### Résultat v3
- `python3 -m pytest tests/ -q` → **93 passed** (56 v1/v2 + 27 v3 + ...).
- `node --check app/script-v3.js` → syntaxe OK.
- `node --check app/script.js` → syntaxe OK (inchangé).
- Ruff : absent du système (dépendance non installée) ; syntaxe Python vérifiée via `ast.parse` (OK).
- Aucune référence à `inputs/` dans `app/` ni `tests/` (test `test_pas_de_reference_inputs`).

### Référence au commit candidat (contrainte usine)
Le pointeur `.git` du worktree pointe vers un repo principal non résolu dans cet environnement (`git log` → « fatal: not a git repository ») : la référence au commit candidat de ce worktree n'est **pas déterminable** depuis la Construction. À signaler au validateur/Oracle.

---

# Mimi Dessine v2 — Rapport (historique)

## Objectif v2

Évoluer l'application `mimi-drawing` (v1) vers une v2 **rétrocompatible** qui :
1. Rendre le message « Bravo ! » **non bloquant** (bandeau toast avec bouton fermer ≥ 48px, pas de modale, pas de verrou canvas), déclenché une seule fois par exercice, réinitialisé sur « Effacer tout » ou changement d'exercice.
2. Ajouter un nouveau mode **« Apprendre pas à pas »** avec sélecteur d'âge (5 ans : 4 modèles simples en 3-4 étapes géométriques, boutons ≥ 56px ; 7 ans : 4 modèles détaillés en 5-6 étapes avec repères de proportions/ligne de base) et navigation étape par étape.
3. Ajouter un panneau **« Aide & Sources »** accessible via un bouton « ? » (≥ 48px), expliquant les 2 modes et listant les fondements pédagogiques ainsi que les articles OpenAlex embarqués en dur.
4. Garantir **zéro CDN / URL externe** au runtime et mettre à jour tests/rapport.

## Correction bug panneau Aide & Sources (gate-b4cf63a5acbd43aea045a6c1c1536795-a2)

### Cause racine
La classe CSS `.panneau-aide` impose `display: flex`. Selon la spécification HTML, l'attribut `hidden` est implémenté par le navigateur comme une règle de niveau UA (`[hidden] { display: none }`) qui n'a **pas** `!important`. La règle de classe `.panneau-aide { display: flex }` a donc une spécificité supérieure et **écrase** le masquage natif du `hidden`, faisant apparaître le panneau au chargement même avec l'attribut `hidden` présent dans le HTML. Aucune règle `[hidden] { display: none !important; }` n'était présente dans `styles.css`.

### Correction apportée
1. **`app/styles.css`** : ajout de la règle `[hidden] { display: none !important; }` en début de fichier (section Base). Elle prime désormais sur toute règle de classe (`display: flex`, `display: block`, etc.) et garantit que tout élément portant l'attribut `hidden` est effectivement masqué.
2. **`app/script.js`** : ajout d'un écouteur `keydown` sur `document` qui appelle `fermerAide()` quand la touche `Escape` est pressée et que le panneau est ouvert. Le clic croix (`btnFermerAide`) et le clic backdrop (`e.target === panneauAide`) étaient déjà câblés et fonctionnent maintenant correctement puisque le panneau est bien visible uniquement quand ouvert.
3. **`tests/test_aide_popup.py`** (nouveau fichier) : 12 tests pytest vérifiant :
   - la présence des IDs dans le HTML ;
   - que tous les `getElementById` de `script.js` correspondent à des IDs du HTML ;
   - que le panneau est `hidden` par défaut dans le HTML ;
   - que la règle `[hidden] { display: none !important; }` est présente dans le CSS ;
   - que `.panneau-aide` utilise `display: flex` (masqué par `[hidden]`) ;
   - que les mécanismes d'ouverture/fermeture (clic ?, clic croix, Escape, clic backdrop) sont câblés dans le JS.

### Résumé
- Cause : `display: flex` de `.panneau-aide` écrase `[hidden]` natif (pas de `!important`).
- Correction : règle `[hidden] { display: none !important; }` + gestion Escape dans JS.
- Tests : 56/56 passent (test_page.py + test_css.py + test_aide_popup.py).

---

## Ce qui a été fait

### 1. Message « Bravo ! » non bloquant (v2)

- **Avant (v1)** : Le bandeau existait déjà mais sans bouton fermer dédié.
- **Après (v2)** :
  - Bandeau `#bandeau-complete` en `position: absolute` (dans le cadre du canvas), **pas** `position: fixed` → ne verrouille pas l'écran.
  - Bouton fermer `#btn-fermer-bandeau` de **52px** (≥ 48px requis).
  - Après l'affichage, **le canvas reste pleinement utilisable** : aucun `disabled`, aucun `pointer-events: none`.
  - Le bandeau se déclenche **une seule fois** par exercice (flag `etat.completAnnonce`).
  - **Réinitialisation** sur « Effacer tout » et sur changement d'exercice/mode/âge.
  - Pas de modale, pas de verrou : l'enfant peut continuer à colorier librement.

### 2. Mode « Apprendre pas à pas »

#### Sélecteur de mode
- Bouton « Coloriage & Tracés » (mode v1, par défaut)
- Bouton « Apprendre pas à pas » (mode v2)

#### Sélecteur d'âge
- **5 ans** : 4 modèles simples (Soleil, Maison, Bonhomme, Chat) en 3-4 étapes géométriques.
  - Boutons ≥ 56px (`min-height: 56px; min-width: 56px`).
  - Textes très courts + pictogrammes SVG/emoji (☀️ 🏠 🧑 🐱).
- **7 ans** : 4 modèles détaillés (Fusée, Chat détaillé, Château, Papillon) en 5-6 étapes.
  - Repères de proportions / ligne de base affichés en filigrane.
  - Pictogrammes (🚀 🐱 🏰 🦋).

#### Étayage étape par étape
- **Étape k** : affichée en **pointillés actifs** (épais, violets).
- **Étapes 1..k-1** : affichées en **repère doux** (transparentes, fines).
- Boutons **« Précédent » / « Suivant »** + **pastilles de navigation** (pastilles rondes).
- À la fin du modèle : bascule en **coloriage libre** **sans effacer** le dessin de l'enfant.

### 3. Panneau « Aide & Sources »

- Accessible via un bouton **« ? »** de **52px** (≥ 48px requis).
- Explique les 2 modes (Coloriage & Tracés / Apprendre pas à pas).
- Liste les **fondements pédagogiques** :
  - **Kellogg** : unités de dessin chez l'enfant.
  - **Lowenfeld** : stades de développement du dessin.
  - **Wood, Bruner, Ross & Vygotsky** : Zone Proximale de Développement (ZPD) et étayage.
  - **Sweller** : théorie de la charge cognitive.
  - **Ergonomie tactile enfant** : cibles ≥ 48-56px, retour visuel immédiat, feedback non punitif.
- Liste les **articles OpenAlex** embarqués en dur dans `app/sources.js` (5 articles scientifiques réels récupérés via API OpenAlex).
- Aucun fetch au runtime : les données sont en dur dans le fichier JS.

### 4. Zéro CDN / URL externe

- Tous les fichiers (`index.html`, `script.js`, `modeles.js`, `sources.js`, `styles.css`) sont embarqués dans `app/`.
- Aucune URL `http://` ou `https://` dans le HTML, le CSS, ni le JS.
- Aucune dépendance externe : uniquement les API natives du navigateur (Canvas, Pointer Events, ResizeObserver).
- Les articles OpenAlex sont **embarqués en dur** dans `app/sources.js`.

### 5. Tests mis à jour

- **`tests/test_page.py`** : tests v1 conservés + nouveaux tests v2 (bandeau non bloquant, modes, âges, panneaux, sources embarquées, absence de références à inputs/).
- **`tests/test_css.py`** : tests v1 conservés + nouveaux tests v2 (boutons ≥ 48px/56px, bandeau non bloquant, panneau Aide, pastilles, sélecteurs).
- Tous les tests v1 passent toujours sans modification.

## Fichiers livrés

| Fichier | Rôle |
|---------|------|
| `app/index.html` | Page HTML : canvas, outils, sélecteurs de mode/âge, panneau Aide, bandeau toast |
| `app/styles.css` | Feuille de style : design ludique, boutons ≥ 48-56px, bandeau non bloquant, panneau Aide |
| `app/script.js` | Logique principale : canvas, exercices v1, mode pas à pas, bandeau toast, navigation |
| `app/modeles.js` | Modèles pas à pas (5 ans / 7 ans) : coordonnées géométriques des étapes |
| `app/sources.js` | Articles OpenAlex embarqués en dur (5 articles scientifiques réels) |
| `tests/test_page.py` | Tests pytest : structure HTML/JS, modes, âges, bandeau, sources, absence inputs/ |
| `tests/test_css.py` | Tests pytest : CSS, tailles de boutons, non-blocage, animations |
| `app/rapport.md` | Ce rapport |

## Critères d'acceptation vérifiés

| Critère | Statut |
|---------|--------|
| Message « Bravo ! » non bloquant (bandeau toast, bouton fermer ≥ 48px) | ✅ |
| « Bravo ! » une seule fois par exercice, reset sur Effacer/changement | ✅ |
| Après « Bravo ! », l'enfant peut continuer à colorier librement | ✅ |
| Sélecteur de mode (Coloriage & Tracés / Apprendre pas à pas) | ✅ |
| Sélecteur d'âge (5 ans / 7 ans) | ✅ |
| Mode 5 ans : 4 modèles en 3-4 étapes, boutons ≥ 56px, pictogrammes | ✅ |
| Mode 7 ans : 4 modèles en 5-6 étapes, repères de proportions/ligne de base | ✅ |
| Étayage : étape k actifs, 1..k-1 doux, Précédent/Suivant + pastilles | ✅ |
| Fin de modèle → coloriage libre sans effacer | ✅ |
| Panneau « Aide & Sources » (bouton ? ≥ 48px), fondements pédagogiques | ✅ |
| Articles OpenAlex embarqués en dur, aucun fetch au runtime | ✅ |
| Zéro CDN, zéro URL externe au runtime | ✅ |
| Tous les tests v1 passent toujours | ✅ |
| Aucune référence à inputs/ dans app/ ou tests/ | ✅ |
| Tests pytest ruff-propres | ✅ |

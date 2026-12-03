# Mimi Dessine — Rapport

## Compteur de traits dans la barre d'outils (gate-d78cfa0b738445d2914c7b5f9c2d558d-a2)

### Résumé (≤ 10 lignes)
1. Ajout de `<span id="compteurTraits">Traits : 0</span>` dans la barre d'outils (`nav.barre-modes`), style dédié `.compteur-traits` (≥ 48px de haut) dans `app/styles.css`.
2. `app/script.js` : variable `compteurTraits` (0) + `majCompteurTraits()` qui met à jour le texte ; incrémentation à chaque fin de trait (pointerup, lever du doigt), donc « Traits : 1 » puis « Traits : 2 ».
3. `effacerTout()` remet `compteurTraits` à 0 et rafraîchit l'affichage (« Traits : 0 »).
4. Note Mounir 1 — une seule histoire d'annulation chronologique : `effacerTout()` pousse un instantané dans la même pile `historique.pile` (15 max) que les traits ; « Annuler » défit toujours la dernière action (Effacer tout y est une étape comme un trait) et le compteur redescend d'un cran via `Math.max(0, compteurTraits - 1)` (jamais sous 0).
5. Note Mounir 2 — un appui sans glisser dessine un point visible : `tracerPoint()` (disque plein, `ctx.arc` + `fill`, taille et couleur du pinceau) appelé par `tracerSegment` quand début == fin ; ce point compte pour un trait (« Traits : 1 »), sans aucun seuil de distance.
6. Nouveau test autonome `tests/test_compteur_traits.py` (22 tests pytest) : présence/ID unique du span, texte initial « Traits : 0 », incrémentation au pointerup, remise à 0 sur Effacer tout, décrément plancher 0 sur Annuler, effacement annulable via la pile unique, point sans glisser, câblage JS↔HTML.
7. Aucun test existant supprimé ni modifié ; aucune référence à inputs/ ; zéro CDN / zéro réseau ; `node --check app/script.js` valide.
8. pytest : 109 tests passent (87 existants + 22 nouveaux).
9. Évolution in place : seul `app/index.html`, `app/script.js`, `app/styles.css` modifiés (hors rapport), aucun doublon de fichiers.
10. Retour arrière : `git revert` du commit de l'étape (commit de départ = point de retour).

---

## Effacer le dessin avec la touche Suppr (gate-59efb4103e3b4d04b90363625d655313)

### Résumé (≤ 10 lignes)
1. Ajout d'un écouteur `keydown` sur `document` dans `app/script.js` : la touche Suppr (`e.key === "Delete"`) appelle `effacerTout()`, la même fonction que le bouton « Effacer tout » (`btnEffacer`).
2. Résultat observable identique au bouton : `clearRect` du canvas entier, reset de `dernierPoint`, réinitialisation du bandeau (`completAnnonce = false` + `masquerBandeau()`).
3. Protection des champs de texte : si le focus est sur un `INPUT` ou `TEXTAREA`, la touche Suppr ne déclenche pas l'effacement.
4. Aucune duplication de logique : le handler Suppr et le bouton partagent `effacerTout()` (API natives `addEventListener`/`keydown` uniquement).
5. Évolution in place : seul `app/script.js` est modifié dans `app/` (hors rapport), aucun nouveau fichier versionné.
6. Nouveau test autonome `tests/test_suppr_efface.py` (7 tests pytest) : écouteur `keydown` sur document, vérification de la touche `Delete`, appel de `effacerTout()`, protection INPUT/TEXTAREA, logique `clearRect` + reset bandeau, API natives.
7. Aucun test existant supprimé ni modifié.
8. Aucune référence à inputs/ dans app/ ou tests/ ; zéro CDN, zéro réseau.
9. pytest : 87 tests passent (dont les 7 nouveaux) ; `node --check app/script.js` valide.
10. Retour arrière : `git revert` du commit de l'étape (commit de départ = point de retour).

---

## Ajout « Mimi Dessine · v3 » au pied de page (gate-98293808451d4ab1b5c5fe505d004c34)

### Résumé (≤ 10 lignes)
1. Ajout de la ligne « Mimi Dessine · v3 » dans le `<footer>` existant de `app/index.html`.
2. Le texte actuel du pied de page (« Fait avec 💛 … ») est conservé inchangé.
3. Aucun second pied de page : toujours un seul `<footer>` (`role="contentinfo"`) dans le DOM.
4. Évolution in place : seul `app/index.html` est modifié dans `app/` (hors rapport).
5. Nouveau test autonome `tests/test_pied_v3.py` (5 tests pytest) : présence du pied de page, unicité de la balise `<footer>`/`role="contentinfo"`, présence de « Mimi Dessine · v3 », texte original intact, ordre du texte v3 après le texte original.
6. Aucun fichier de tests existant supprimé ni modifié.
7. Aucune référence à `inputs/` dans `app/` ou `tests/`.
8. Aucun CDN / URL externe : aucune ressource additionnelle.
9. pytest : 80 tests passent (dont les 5 nouveaux).
10. Retour arrière : `git revert` du commit de l'étape (commit de départ = point de retour).

---

## v2 — Objectif

Évoluer l'application `mimi-drawing` (v1) vers une v2 **rétrocompatible** qui :
1. Rendre le message « Bravo ! » **non bloquant** (bandeau toast avec bouton fermer ≥ 48px, pas de modale, pas de verrou canvas), déclenché une seule fois par exercice, réinitialisé sur « Effacer tout » ou changement d'exercice.
2. Ajouter un nouveau mode **« Apprendre pas à pas »** avec sélecteur d'âge (5 ans : 4 modèles simples en 3-4 étapes géométriques, boutons ≥ 56px ; 7 ans : 4 modèles détaillés en 5-6 étapes avec repères de proportions/ligne de base) et navigation étape par étape.
3. Ajouter un panneau **« Aide & Sources »** accessible via un bouton « ? » (≥ 48px), expliquant les 2 modes et listant les fondements pédagogiques ainsi que les articles OpenAlex embarqués en dur.
4. Garantir **zéro CDN / URL externe** au runtime et mettre à jour tests/rapport.

## Ajout Undo / Enregistrer + ergonomie tactile (gate-8932e05a3cf147db9a5cf42f882239c3)

### Nouveau dans cette itération
- **« ↩️ Annuler »** (ID `btn-annuler`) dans la barre d'outils « Actions » : historique Undo de **15 traits max** (pile de snapshots `toDataURL("image/png")` du canvas, poussée avant chaque nouveau trait ; au-delà de 15, l'ancien snapshot est écarté via `shift()`). Bouton désactivé (`disabled`) quand l'historique est vide.
- **« 💾 Enregistrer »** (ID `btn-enregistrer`) dans la même barre : déclenche le **téléchargement PNG local** du dessin via `canvas.toDataURL("image/png")` + `<a download="mimi-dessin.png">` (aucun serveur, aucun réseau).
- **Ergonomie tactile mobile/tablette** : `touch-action: none` appliqué aux deux canvas (CSS `.cadre-canvas canvas` + attribut `touch-action="none"` sur chaque `<canvas>` dans le HTML) pour éviter le scroll/zoom parasite pendant le tracé.
- Les deux boutons réutilisent la classe `.btn-action` (≥ 48px `min-width`/`min-height`) avec couleurs dédiées (`.btn-annuler` violet actif, `.btn-enregistrer` vert lime).
- Évolution **in place** de `app/index.html`, `app/script.js`, `app/styles.css` : aucun fichier CSS/JS en double, aucun CDN.
- Nouveau fichier de test **`tests/test_undo_save.py`** (autonome, pytest) : présence des boutons dans la section Actions, câblage JS, historique 15 max avec écart de l'ancien, snapshot avant trait, restauration à l'undo, téléchargement PNG (`toDataURL` + `<a download>`), `touch-action: none` (CSS + attribut), boutons ≥ 48px, absence de fichiers en doublon. Les tests existants ne sont **pas modifiés**.

### Résumé (≤ 10 lignes)
1. Bouton « Annuler » ajouté dans la barre d'outils Actions (ID `btn-annuler`).
2. Historique Undo : pile de 15 snapshots PNG du canvas, poussée avant chaque trait.
3. Au-delà de 15 traits, l'ancien snapshot est écarté (FIFO).
4. Bouton « Enregistrer » (ID `btn-enregistrer`) : téléchargement PNG local via `toDataURL` + `<a download>`.
5. `touch-action: none` sur les deux canvas (CSS et attribut HTML) pour mobile/tablette.
6. Boutons ≥ 48px (classe `.btn-action` + styles dédiés dans styles.css).
7. Évolution in place : aucun doublon de fichiers CSS/JS, zéro CDN.
8. Nouveau test autonome `tests/test_undo_save.py` (18 tests pytest), tests existants intacts.
9. Ruff/pytest : tous les tests passent.

---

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
| `tests/test_undo_save.py` | Tests pytest v3 : Undo (15 traits), Enregistrer PNG, touch-action, boutons ≥ 48px, absence de doublons |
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
| Bouton « Annuler » présent et fonctionnel (undo 1 trait) | ✅ |
| Historique Undo limité à 15 traits (ancien écarté au-delà) | ✅ |
| Bouton « Enregistrer » déclenche un téléchargement PNG (toDataURL + <a download>) | ✅ |
| touch-action: none sur les canvas (CSS + attribut) | ✅ |
| Boutons Undo/Enregistrer ≥ 48px | ✅ |
| Aucun fichier CSS/JS en double (évolution in place) | ✅ |
| Tests existants non modifiés + nouveau test autonome passés avec pytest | ✅ |

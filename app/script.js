/* =========================================================
   Mimi Dessine v2 — Logique du canvas, exercices, mode pas à pas
   Aucune dépendance externe : API natives du navigateur.
   ========================================================= */
(function () {
  "use strict";

  /* ---------------- État global ---------------- */
  const COULEURS = [
    { nom: "Rose vif", valeur: "#ff4d6d" },
    { nom: "Orange", valeur: "#ff9e00" },
    { nom: "Jaune", valeur: "#ffd60a" },
    { nom: "Vert lime", valeur: "#8ac926" },
    { nom: "Turquoise", valeur: "#30d5c8" },
    { nom: "Bleu", valeur: "#3a86ff" },
    { nom: "Violet", valeur: "#8338ec" },
    { nom: "Magenta", valeur: "#ff006e" },
    { nom: "Vermillon", valeur: "#fb5607" },
    { nom: "Brun", valeur: "#7a5c00" },
    { nom: "Noir doux", valeur: "#22223b" },
    { nom: "Fuchsia", valeur: "#b5179e" },
  ];

  const TAILLES = { fin: 6, moyen: 14, epais: 28 };
  const SEUIL_COMPLETION = 0.85;
  /* v3 : historique Undo — pile de snapshots, 15 traits max */
  const MAX_TRAITS_UNDO = 15;
  /* Compteur de traits : nombre de traits/points visibles sur le canvas */
  let compteurTraits = 0;
  const ENCOURAGEMENTS = [
    "Super ! Continue comme ça !",
    "Oh là là, quel beau trait !",
    "Tu es un vrai petit artiste !",
    "Encore un petit effort, y'en a presque !",
    "Magnifique ! Je suis fier de toi !",
    "Wouhoo ! Tu t'en sors très bien !",
  ];

  const etat = {
    couleur: COULEURS[0].valeur,
    taille: TAILLES.moyen,
    gomme: false,
    enCours: false,
    formeActive: null,
    pointsCibles: [],
    completAnnonce: false,
    /* v2 */
    mode: "coloriage",
    age: 5,
    modelePasapass: null,
    etapeCourante: 0,
  };

  /* ---------------- Raccourcis DOM ---------------- */
  const canvasDessin = document.getElementById("canvas-dessin");
  const canvasGuide = document.getElementById("canvas-guide");
  const ctxDessin = canvasDessin.getContext("2d");
  const ctxGuide = canvasGuide.getContext("2d");
  const paletteZone = document.getElementById("palette-couleurs");
  const btnGomme = document.getElementById("btn-gomme");
  const btnEffacer = document.getElementById("btn-effacer");
  const btnAnnuler = document.getElementById("btn-annuler");
  const btnEnregistrer = document.getElementById("btn-enregistrer");
  const bandeau = document.getElementById("bandeau-complete");
  const bandeauTexte = document.getElementById("bandeau-texte");
  const btnFermerBandeau = document.getElementById("btn-fermer-bandeau");
  const boutonsTaille = Array.from(document.querySelectorAll(".btn-taille"));
  const boutonsExercice = Array.from(document.querySelectorAll(".btn-exercice"));

  const btnModeColoriage = document.getElementById("btn-mode-coloriage");
  const btnModePasapass = document.getElementById("btn-mode-pasapass");
  const zoneAge = document.getElementById("zone-age");
  const btnAge5 = document.getElementById("btn-age-5");
  const btnAge7 = document.getElementById("btn-age-7");
  const btnAide = document.getElementById("btn-aide");
  const panneauAide = document.getElementById("panneau-aide");
  const btnFermerAide = document.getElementById("btn-fermer-aide");
  const panneauPasapass = document.getElementById("panneau-pasapass");
  const pasapassModeles = document.getElementById("pasapass-modeles");
  const pasapassPastilles = document.getElementById("pasapass-pastilles");
  const pasapassEtiquette = document.getElementById("pasapass-etiquette");
  const btnPasapassPrev = document.getElementById("btn-pasapass-prev");
  const btnPasapassNext = document.getElementById("btn-pasapass-next");

  /* ---------------- Taille du canvas ---------------- */
  function redimensionner() {
    const rect = canvasDessin.parentElement.getBoundingClientRect();
    const largeur = Math.max(1, Math.floor(rect.width));
    const hauteur = Math.max(1, Math.floor(rect.height));
    const memoire = document.createElement("canvas");
    memoire.width = canvasDessin.width;
    memoire.height = canvasDessin.height;
    memoire.getContext("2d").drawImage(canvasDessin, 0, 0);
    canvasDessin.width = largeur;
    canvasDessin.height = hauteur;
    canvasGuide.width = largeur;
    canvasGuide.height = hauteur;
    ctxDessin.drawImage(memoire, 0, 0);
    ctxDessin.lineCap = "round";
    ctxDessin.lineJoin = "round";
    dessinerGuide();
  }

  /* ---------------- Palette de couleurs ---------------- */
  function construirePalette() {
    COULEURS.forEach(function (c, indice) {
      const bouton = document.createElement("button");
      bouton.type = "button";
      bouton.className = "btn-couleur";
      bouton.dataset.couleur = c.valeur;
      bouton.style.background = c.valeur;
      bouton.setAttribute("aria-label", "Couleur " + c.nom);
      bouton.setAttribute("title", c.nom);
      if (indice === 0) bouton.classList.add("selectionne");
      bouton.addEventListener("click", function () {
        etat.couleur = c.valeur;
        etat.gomme = false;
        majBoutonGomme();
        marquerSelectionCouleur(c.valeur);
      });
      paletteZone.appendChild(bouton);
    });
  }

  function marquerSelectionCouleur(valeur) {
    paletteZone.querySelectorAll(".btn-couleur").forEach(function (b) {
      b.classList.toggle("selectionne", b.dataset.couleur === valeur);
    });
  }

  function choisirTaille(taille) {
    etat.taille = taille;
    boutonsTaille.forEach(function (b) {
      b.classList.toggle("selectionne", Number(b.dataset.taille) === taille);
    });
  }

  function majBoutonGomme() {
    btnGomme.classList.toggle("active", etat.gomme);
    btnGomme.setAttribute("aria-pressed", String(etat.gomme));
  }

  function echelleCrayon() {
    return etat.gomme ? "destination-out" : "source-over";
  }

  /* ---------------- Dessin (Pointer Events) ---------------- */
  function positionPointeur(event) {
    const rect = canvasDessin.getBoundingClientRect();
    return { x: event.clientX - rect.left, y: event.clientY - rect.top };
  }

  let dernierPoint = null;

  /* Dessine un point (disque plein de la taille et de la couleur du pinceau) */
  function tracerPoint(x, y) {
    ctxDessin.save();
    ctxDessin.globalCompositeOperation = echelleCrayon();
    ctxDessin.fillStyle = etat.couleur;
    ctxDessin.beginPath();
    ctxDessin.arc(x, y, etat.taille / 2, 0, Math.PI * 2);
    ctxDessin.fill();
    ctxDessin.restore();
    dernierPoint = { x: x, y: y };
  }

  function tracerSegment(x0, y0, x1, y1) {
    /* Sans glisser (même début et fin) : dessine un point plein, visible */
    if (x0 === x1 && y0 === y1) {
      tracerPoint(x0, y0);
      return;
    }
    ctxDessin.save();
    ctxDessin.globalCompositeOperation = echelleCrayon();
    ctxDessin.strokeStyle = etat.couleur;
    ctxDessin.fillStyle = etat.couleur;
    ctxDessin.lineWidth = etat.taille;
    ctxDessin.beginPath();
    ctxDessin.moveTo(x0, y0);
    ctxDessin.lineTo(x1, y1);
    ctxDessin.stroke();
    ctxDessin.restore();
    dernierPoint = { x: x1, y: y1 };
  }

  function tracerDernierVers(x, y) {
    if (!dernierPoint) { tracerSegment(x, y, x, y); return; }
    tracerSegment(dernierPoint.x, dernierPoint.y, x, y);
  }

  function demarrerDessin(event) {
    event.preventDefault();
    canvasDessin.setPointerCapture(event.pointerId);
    etat.enCours = true;
    /* Instantané AVANT le nouveau trait (pour l'annulation chronologique) */
    pousserInstantane();
    const p = positionPointeur(event);
    dernierPoint = { x: p.x, y: p.y };
  }

  function continuerDessin(event) {
    if (!etat.enCours) return;
    event.preventDefault();
    const p = positionPointeur(event);
    tracerDernierVers(p.x, p.y);
  }

  function terminerDessin(event) {
    if (!etat.enCours) return;
    etat.enCours = false;
    try { canvasDessin.releasePointerCapture(event.pointerId); } catch (_e) {}
    /* Fin de trait (lever du doigt) : c'est un trait ou un point terminé.
     Aucun seuil de distance : tout appui suivi d'un relâchement compte. */
    compteurTraits++;
    majCompteurTraits();
    verifierCompletion();
  }

  /* ================= COMPTEUR DE TRAITS =================
     Le compteur égale toujours le nombre de traits et de points visibles.
     Incrémenté à chaque fin de trait (pointerup), remis à 0 par
     « Effacer tout », décrémenté (min 0) par « Annuler ». */

  const compteurEl = document.getElementById("compteurTraits");

  function majCompteurTraits() {
    compteurEl.textContent = "Traits : " + compteurTraits;
  }

  /* ================= UNDO / ENREGISTRER (v3 + annulation chronologique) =================
     Une seule histoire d'annulation, dans l'ordre chronologique :
     chaque action (trait, point, Effacer tout) pousse un instantané du
     canvas AVANT l'action. « Annuler » restaure toujours l'action la
     plus récente (Effacer tout y est une étape comme un trait). */

  const historique = { pile: [], max: MAX_TRAITS_UNDO };

  function instantaneCanvas() {
    return canvasDessin.toDataURL("image/png");
  }

  function pousserInstantane() {
    historique.pile.push(instantaneCanvas());
    /* Au-delà de 15 actions, l'ancienne est écartée */
    while (historique.pile.length > historique.max) {
      historique.pile.shift();
    }
    majBoutonAnnuler();
  }

  function annuler() {
    if (!historique.pile.length) return;
    const instantane = historique.pile.pop();
    const img = new Image();
    img.onload = function () {
      ctxDessin.clearRect(0, 0, canvasDessin.width, canvasDessin.height);
      ctxDessin.drawImage(img, 0, 0);
      dernierPoint = null;
      /* L'action annulée retirait un trait, un point ou un Effacer tout :
         le compteur redescend d'un cran et ne descend jamais sous 0. */
      compteurTraits = Math.max(0, compteurTraits - 1);
      majCompteurTraits();
      majBoutonAnnuler();
    };
    img.src = instantane;
  }

  function majBoutonAnnuler() {
    btnAnnuler.disabled = historique.pile.length === 0;
  }

  function enregistrerPng() {
    const dataUrl = canvasDessin.toDataURL("image/png");
    const lien = document.createElement("a");
    lien.href = dataUrl;
    lien.download = "mimi-dessin.png";
    document.body.appendChild(lien);
    lien.click();
    lien.remove();
  }

  /* ---------------- Effacer tout ----------------
     Effacer tout est une action comme un trait dans l'histoire
     chronologique : un instantané est poussé AVANT l'effacement, si
     bien qu'« Annuler » peut ramener le dessin effacé. */
  function effacerTout() {
    /* Snapshot AVANT l'effacement (pour l'annulation chronologique) */
    pousserInstantane();
    ctxDessin.save();
    ctxDessin.setTransform(1, 0, 0, 1, 0, 0);
    ctxDessin.clearRect(0, 0, canvasDessin.width, canvasDessin.height);
    ctxDessin.restore();
    dernierPoint = null;
    compteurTraits = 0;
    majCompteurTraits();
    /* Reset du bandeau (réinitialisation) */
    etat.completAnnonce = false;
    masquerBandeau();
  }

  /* ================= EXERCICES GUIDÉS (v1) ================= */
  const FORMES = {
    cercle: function () {
      const pts = [];
      for (let i = 0; i < 48; i++) {
        const t = (i / 48) * Math.PI * 2;
        pts.push({ x: 0.5 + 0.35 * Math.cos(t), y: 0.5 + 0.35 * Math.sin(t) });
      }
      return pts;
    },
    carré: function () {
      const pts = [];
      const m = 0.22;
      const cotes = [
        [[m, m], [1 - m, m]],
        [[1 - m, m], [1 - m, 1 - m]],
        [[1 - m, 1 - m], [m, 1 - m]],
        [[m, 1 - m], [m, m]],
      ];
      cotes.forEach(function ([a, b]) {
        for (let i = 0; i < 24; i++) {
          const t = i / 24;
          pts.push({ x: a[0] + (b[0] - a[0]) * t, y: a[1] + (b[1] - a[1]) * t });
        }
      });
      return pts;
    },
    étoile: function () {
      const pts = [];
      const R = 0.4, r = 0.16;
      const centres = [];
      for (let k = 0; k < 5; k++) {
        const tExt = -Math.PI / 2 + (k * 2 * Math.PI) / 5;
        const tInt = tExt + Math.PI / 5;
        centres.push({ x: 0.5 + R * Math.cos(tExt), y: 0.5 + R * Math.sin(tExt) });
        centres.push({ x: 0.5 + r * Math.cos(tInt), y: 0.5 + r * Math.sin(tInt) });
      }
      for (let s = 0; s < 10; s++) {
        const a = centres[s], b = centres[(s + 1) % 10];
        for (let i = 0; i < 12; i++) {
          const t = i / 12;
          pts.push({ x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t });
        }
      }
      return pts;
    },
    maison: function () {
      const pts = [];
      const corps = [[0.25,0.45],[0.75,0.45],[0.75,0.85],[0.25,0.85],[0.25,0.45]];
      const toit = [[0.2,0.45],[0.5,0.18],[0.8,0.45]];
      const segments = [
        [corps[0],corps[1]],[corps[1],corps[2]],[corps[2],corps[3]],
        [corps[3],corps[4]],[toit[0],toit[1]],[toit[1],toit[2]],
      ];
      segments.forEach(function ([a, b]) {
        for (let i = 0; i < 20; i++) {
          const t = i / 20;
          pts.push({ x: a[0] + (b[0] - a[0]) * t, y: a[1] + (b[1] - a[1]) * t });
        }
      });
      return pts;
    },
  };

  function choisirExercice(nom) {
    /* Changement d'exercice → reset du bandeau */
    etat.formeActive = etat.formeActive === nom ? null : nom;
    etat.completAnnonce = false;
    masquerBandeau();
    boutonsExercice.forEach(function (b) {
      b.classList.toggle("selectionne", b.dataset.forme === etat.formeActive);
    });
    dessinerGuide();
  }

  /* ---------------- Tracé en pointillés ---------------- */
  function dessinerGuide() {
    ctxGuide.clearRect(0, 0, canvasGuide.width, canvasGuide.height);

    if (etat.mode === "pasapass" && etat.modelePasapass) {
      dessinerGuidePasapass();
      return;
    }

    if (!etat.formeActive || !FORMES[etat.formeActive]) return;
    const points = FORMES[etat.formeActive]();
    etat.pointsCibles = points.map(function (p) {
      return { x: p.x * canvasGuide.width, y: p.y * canvasGuide.height };
    });

    ctxGuide.save();
    ctxGuide.strokeStyle = "#8338ec";
    ctxGuide.lineWidth = 4;
    ctxGuide.setLineDash([12, 10]);
    ctxGuide.lineCap = "round";
    ctxGuide.beginPath();
    ctxGuide.moveTo(etat.pointsCibles[0].x, etat.pointsCibles[0].y);
    etat.pointsCibles.forEach(function (p) { ctxGuide.lineTo(p.x, p.y); });
    ctxGuide.stroke();
    ctxGuide.restore();
  }

  /* ================= MODE PAS À PAS (v2) ================= */

  function getModeles() {
    return window.MIMI_MODELES ? window.MIMI_MODELES[etat.age] : null;
  }

  function construireModelesPasapass() {
    pasapassModeles.innerHTML = "";
    const modeles = getModeles();
    if (!modeles) return;
    Object.keys(modeles).forEach(function (cle) {
      const m = modeles[cle];
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "btn-modele" + (etat.age === 5 ? " btn-modele-5" : " btn-modele-7");
      btn.textContent = m.picto + " " + m.nom;
      btn.setAttribute("aria-label", "Modèle " + m.nom);
      btn.addEventListener("click", function () {
        choisirModelePasapass(cle);
      });
      pasapassModeles.appendChild(btn);
    });
  }

  function choisirModelePasapass(cle) {
    etat.modelePasapass = cle;
    etat.etapeCourante = 0;
    etat.completAnnonce = false;
    masquerBandeau();
    majPastilles();
    majBoutonsPasapass();
    dessinerGuide();
  }

  function majPastilles() {
    pasapassPastilles.innerHTML = "";
    const modeles = getModeles();
    if (!modeles || !etat.modelePasapass) return;
    const nb = modeles[etat.modelePasapass].etapes.length;
    for (var i = 0; i < nb; i++) {
      var dot = document.createElement("span");
      dot.className = "pastille-etape" + (i === etat.etapeCourante ? " active" : "") + (i < etat.etapeCourante ? " faite" : "");
      dot.setAttribute("aria-label", "Étape " + (i + 1));
      pasapassPastilles.appendChild(dot);
    }
  }

  function majBoutonsPasapass() {
    const modeles = getModeles();
    if (!modeles || !etat.modelePasapass) return;
    const etapes = modeles[etat.modelePasapass].etapes;
    btnPasapassPrev.disabled = etat.etapeCourante <= 0;
    const estDerniere = etat.etapeCourante >= etapes.length - 1;
    btnPasapassNext.disabled = estDerniere;
    if (!estDerniere) {
      pasapassEtiquette.textContent = "Étape " + (etat.etapeCourante + 1) + "/" + etapes.length + " : " + etapes[etat.etapeCourante].label;
    } else {
      pasapassEtiquette.textContent = "Terminé ! Colorie librement ! 🎉";
    }
  }

  function etapeSuivante() {
    const modeles = getModeles();
    if (!modeles || !etat.modelePasapass) return;
    const etapes = modeles[etat.modelePasapass].etapes;
    if (etat.etapeCourante < etapes.length - 1) {
      etat.etapeCourante++;
      majPastilles();
      majBoutonsPasapass();
      dessinerGuide();
    }
    /* À la fin : bascule en coloriage libre SANS effacer le dessin */
    if (etat.etapeCourante >= etapes.length - 1) {
      /* Le guide reste affiché en repère doux, l'enfant peut dessiner librement */
    }
  }

  function etapePrecedente() {
    if (etat.etapeCourante > 0) {
      etat.etapeCourante--;
      majPastilles();
      majBoutonsPasapass();
      dessinerGuide();
    }
  }

  function dessinerGuidePasapass() {
    const modeles = getModeles();
    if (!modeles || !etat.modelePasapass) return;
    const modele = modeles[etat.modelePasapass];
    const etapes = modele.etapes;
    const w = canvasGuide.width;
    const h = canvasGuide.height;

    /* Ligne de base si le modèle en a une (7 ans) */
    if (modele.ligneBase) {
      ctxGuide.save();
      ctxGuide.strokeStyle = "#cccccc";
      ctxGuide.lineWidth = 1;
      ctxGuide.setLineDash([4, 4]);
      ctxGuide.beginPath();
      ctxGuide.moveTo(0.1 * w, 0.85 * h);
      ctxGuide.lineTo(0.9 * w, 0.85 * h);
      ctxGuide.stroke();
      ctxGuide.beginPath();
      ctxGuide.moveTo(0.5 * w, 0.05 * h);
      ctxGuide.lineTo(0.5 * w, 0.95 * h);
      ctxGuide.stroke();
      ctxGuide.restore();
    }

    /* Étapes 1..k-1 en repère doux */
    for (var k = 0; k < etat.etapeCourante; k++) {
      ctxGuide.save();
      ctxGuide.strokeStyle = "rgba(131, 56, 236, 0.2)";
      ctxGuide.lineWidth = 3;
      ctxGuide.setLineDash([6, 8]);
      ctxGuide.lineCap = "round";
      dessinerSegments(ctxGuide, etapes[k].segments, w, h);
      ctxGuide.restore();
    }

    /* Étape k en pointillés actifs */
    if (etat.etapeCourante < etapes.length) {
      ctxGuide.save();
      ctxGuide.strokeStyle = "#8338ec";
      ctxGuide.lineWidth = 5;
      ctxGuide.setLineDash([12, 10]);
      ctxGuide.lineCap = "round";
      dessinerSegments(ctxGuide, etapes[etat.etapeCourante].segments, w, h);
      ctxGuide.restore();
    }

    /* Points cibles pour détection (étape courante) */
    etat.pointsCibles = [];
    if (etat.etapeCourante < etapes.length) {
      etapes[etat.etapeCourante].segments.forEach(function (seg) {
        for (var i = 0; i < 12; i++) {
          var t = i / 12;
          etat.pointsCibles.push({
            x: (seg[0][0] + (seg[1][0] - seg[0][0]) * t) * w,
            y: (seg[0][1] + (seg[1][1] - seg[0][1]) * t) * h,
          });
        }
      });
    }
  }

  function dessinerSegments(ctx, segments, w, h) {
    segments.forEach(function (s) {
      ctx.beginPath();
      ctx.moveTo(s[0][0] * w, s[0][1] * h);
      ctx.lineTo(s[1][0] * w, s[1][1] * h);
      ctx.stroke();
    });
  }

  /* ================= MODE & ÂGE (v2) ================= */

  function changerMode(nouveauMode) {
    etat.mode = nouveauMode;
    /* Reset du bandeau sur changement d'exercice/mode */
    etat.completAnnonce = false;
    masquerBandeau();

    btnModeColoriage.classList.toggle("selectionne", nouveauMode === "coloriage");
    btnModeColoriage.setAttribute("aria-pressed", String(nouveauMode === "coloriage"));
    btnModePasapass.classList.toggle("selectionne", nouveauMode === "pasapass");
    btnModePasapass.setAttribute("aria-pressed", String(nouveauMode === "pasapass"));

    if (nouveauMode === "pasapass") {
      zoneAge.hidden = false;
      panneauPasapass.hidden = false;
      boutonsExercice.forEach(function (b) { b.hidden = true; });
      construireModelesPasapass();
    } else {
      zoneAge.hidden = true;
      panneauPasapass.hidden = true;
      boutonsExercice.forEach(function (b) { b.hidden = false; });
      etat.modelePasapass = null;
      etat.etapeCourante = 0;
    }
    dessinerGuide();
  }

  function changerAge(nouveauAge) {
    etat.age = nouveauAge;
    btnAge5.classList.toggle("selectionne", nouveauAge === 5);
    btnAge5.setAttribute("aria-pressed", String(nouveauAge === 5));
    btnAge7.classList.toggle("selectionne", nouveauAge === 7);
    btnAge7.setAttribute("aria-pressed", String(nouveauAge === 7));
    /* Reset sur changement d'exercice */
    etat.modelePasapass = null;
    etat.etapeCourante = 0;
    etat.completAnnonce = false;
    masquerBandeau();
    construireModelesPasapass();
    dessinerGuide();
  }

  /* ================= DÉTECTION DE COMPLÉTION ================= */

  function calculerCouverture() {
    if (!etat.pointsCibles.length) return 0;
    let data;
    try {
      data = ctxDessin.getImageData(0, 0, canvasDessin.width, canvasDessin.height);
    } catch (_e) { return 0; }
    const pixels = data.data;
    const largeur = canvasDessin.width;
    const tolerance = Math.max(8, etat.taille);
    let couverts = 0;

    etat.pointsCibles.forEach(function (p) {
      const cx = Math.round(p.x);
      const cy = Math.round(p.y);
      let trouve = false;
      for (let dy = -tolerance; dy <= tolerance && !trouve; dy++) {
        for (let dx = -tolerance; dx <= tolerance && !trouve; dx++) {
          const x = cx + dx, y = cy + dy;
          if (x < 0 || y < 0 || x >= largeur || y >= canvasDessin.height) continue;
          if (pixels[(y * largeur + x) * 4 + 3] > 30) trouve = true;
        }
      }
      if (trouve) couverts++;
    });
    return couverts / etat.pointsCibles.length;
  }

  function verifierCompletion() {
    if (!etat.formeActive && !(etat.mode === "pasapass" && etat.modelePasapass)) return;
    if (etat.completAnnonce) return;
    const couverture = calculerCouverture();
    if (couverture >= SEUIL_COMPLETION) {
      etat.completAnnonce = true;
      afficherBandeau("🌟 Bravo ! " + encouragementAleatoire() + " 🌟");
    }
  }

  function encouragementAleatoire() {
    const i = Math.floor(Math.random() * ENCOURAGEMENTS.length);
    return ENCOURAGEMENTS[i];
  }

  /* ================= BANDEAU (toast non bloquant) =================
     - Pas de modale, pas de verrou du canvas
     - Bouton fermer >= 48px
     - Se ferme aussi au clic sur le canvas (l'enfant continue) */

  function afficherBandeau(texte) {
    bandeauTexte.textContent = texte;
    bandeau.hidden = false;
    requestAnimationFrame(function () {
      bandeau.classList.add("visible");
    });
  }

  function masquerBandeau() {
    bandeau.classList.remove("visible");
    bandeau.hidden = true;
  }

  /* ================= PANNEAU AIDE ================= */

  function ouvrirAide() {
    panneauAide.hidden = false;
  }

  function fermerAide() {
    panneauAide.hidden = true;
  }

  /* ================= ÉVÉNEMENTS ================= */

  function connecterEvenements() {
    canvasDessin.addEventListener("pointerdown", demarrerDessin);
    canvasDessin.addEventListener("pointermove", continuerDessin);
    canvasDessin.addEventListener("pointerup", terminerDessin);
    canvasDessin.addEventListener("pointercancel", terminerDessin);
    canvasDessin.addEventListener("pointerleave", function () {
      if (etat.enCours) terminerDessin({ pointerId: -1 });
    });

    /* Bandeau : fermer via bouton OU clic sur le canvas (non bloquant) */
    btnFermerBandeau.addEventListener("click", masquerBandeau);

    boutonsTaille.forEach(function (b) {
      b.addEventListener("click", function () { choisirTaille(Number(b.dataset.taille)); });
    });

    btnGomme.addEventListener("click", function () {
      etat.gomme = !etat.gomme;
      majBoutonGomme();
    });

    btnEffacer.addEventListener("click", effacerTout);

    /* v3 : Undo / Enregistrer */
    btnAnnuler.addEventListener("click", annuler);
    btnEnregistrer.addEventListener("click", enregistrerPng);

    boutonsExercice.forEach(function (b) {
      b.addEventListener("click", function () { choisirExercice(b.dataset.forme); });
    });

    /* v2 : Mode */
    btnModeColoriage.addEventListener("click", function () { changerMode("coloriage"); });
    btnModePasapass.addEventListener("click", function () { changerMode("pasapass"); });

    /* v2 : Âge */
    btnAge5.addEventListener("click", function () { changerAge(5); });
    btnAge7.addEventListener("click", function () { changerAge(7); });

    /* v2 : Pas à pas navigation */
    btnPasapassPrev.addEventListener("click", etapePrecedente);
    btnPasapassNext.addEventListener("click", etapeSuivante);

    /* v2 : Aide */
    btnAide.addEventListener("click", ouvrirAide);
    btnFermerAide.addEventListener("click", fermerAide);

    /* Fermer aide sur clic sur l'arrière-plan (overlay), pas sur le contenu */
    panneauAide.addEventListener("click", function (e) {
      if (e.target === panneauAide) fermerAide();
    });

    /* Fermer l'aide avec la touche Escape */
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && !panneauAide.hidden) fermerAide();
    });

    /* Touche Suppr (Delete) : effacer tout le dessin, comme le bouton Effacer tout */
    document.addEventListener("keydown", function (e) {
      if (e.key !== "Delete") return;
      /* Ne pas effacer si l'utilisateur tape dans un champ de texte */
      const cible = e.target;
      if (cible && (cible.tagName === "INPUT" || cible.tagName === "TEXTAREA")) return;
      effacerTout();
    });

    window.addEventListener("resize", redimensionner);
    if (typeof ResizeObserver !== "undefined") {
      const ro = new ResizeObserver(function () { redimensionner(); });
      ro.observe(canvasDessin.parentElement);
    }
  }

  /* ================= INITIALISATION ================= */

  function initialiser() {
    construirePalette();
    choisirTaille(TAILLES.moyen);
    majBoutonGomme();
    majBoutonAnnuler();
    majCompteurTraits();
    connecterEvenements();
    redimensionner();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initialiser);
  } else {
    initialiser();
  }
})();

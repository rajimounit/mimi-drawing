/* =========================================================
   Mimi Dessine — Logique du canvas et des exercices guidés
   Aucune dépendance externe : uniquement API natives du
   navigateur (canvas 2D, Pointer Events).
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
  const SEUIL_COMPLETION = 0.85; // 85 % des points cibles couverts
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
    formeActive: null, // "cercle" | "carré" | "étoile" | "maison" | null
    pointsCibles: [], // liste de points du tracé guide
    completAnnonce: false,
  };

  /* ---------------- Raccourcis DOM ---------------- */
  const canvasDessin = document.getElementById("canvas-dessin");
  const canvasGuide = document.getElementById("canvas-guide");
  const ctxDessin = canvasDessin.getContext("2d");
  const ctxGuide = canvasGuide.getContext("2d");
  const paletteZone = document.getElementById("palette-couleurs");
  const btnGomme = document.getElementById("btn-gomme");
  const btnEffacer = document.getElementById("btn-effacer");
  const bandeau = document.getElementById("bandeau-complete");
  const boutonsTaille = Array.from(document.querySelectorAll(".btn-taille"));
  const boutonsExercice = Array.from(
    document.querySelectorAll(".btn-exercice")
  );

  /* ---------------- Taille du canvas ----------------
     Le canvas s'adapte à la taille de la fenêtre (responsive). */
  function redimensionner() {
    const rect = canvasDessin.parentElement.getBoundingClientRect();
    const largeur = Math.max(1, Math.floor(rect.width));
    const hauteur = Math.max(1, Math.floor(rect.height));

    // Sauvegarde du contenu du dessin avant le redimensionnement.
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
      if (indice === 0) {
        bouton.classList.add("selectionne");
      }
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
      b.classList.toggle(
        "selectionne",
        b.dataset.couleur === valeur
      );
    });
  }

  /* ---------------- Taille du pinceau ---------------- */
  function choisirTaille(taille) {
    etat.taille = taille;
    boutonsTaille.forEach(function (b) {
      b.classList.toggle(
        "selectionne",
        Number(b.dataset.taille) === taille
      );
    });
  }

  /* ---------------- Gomme ---------------- */
  function majBoutonGomme() {
    btnGomme.classList.toggle("active", etat.gomme);
    btnGomme.setAttribute("aria-pressed", String(etat.gomme));
  }

  /* ---------------- Échelle du crayon ---------------- */
  function echelleCrayon() {
    return etat.gomme ? "destination-out" : "source-over";
  }

  /* ---------------- Position du pointeur ---------------- */
  function positionPointeur(event) {
    const rect = canvasDessin.getBoundingClientRect();
    return {
      x: event.clientX - rect.left,
      y: event.clientY - rect.top,
    };
  }

  /* ---------------- Dessin (Pointer Events : souris + tactile) ---------------- */
  function demarrerDessin(event) {
    event.preventDefault();
    canvasDessin.setPointerCapture(event.pointerId);
    etat.enCours = true;
    const p = positionPointeur(event);
    tracerSegment(p.x, p.y, p.x, p.y);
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
    try {
      canvasDessin.releasePointerCapture(event.pointerId);
    } catch (_e) {
      /* le pointeur n'était pas capturé : on ignore */
    }
    verifierCompletion();
  }

  let dernierPoint = null;

  function tracerSegment(x0, y0, x1, y1) {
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
    if (!dernierPoint) {
      tracerSegment(x, y, x, y);
      return;
    }
    tracerSegment(dernierPoint.x, dernierPoint.y, x, y);
  }

  /* ---------------- Effacer tout ---------------- */
  function effacerTout() {
    ctxDessin.save();
    ctxDessin.setTransform(1, 0, 0, 1, 0, 0);
    ctxDessin.clearRect(0, 0, canvasDessin.width, canvasDessin.height);
    ctxDessin.restore();
    dernierPoint = null;
    etat.completAnnonce = false;
    masquerBandeau();
  }

  /* ================= EXERCICES GUIDÉS =================
     Chaque forme définit une liste de points normalisés (0..1).
     Le tracé en pointillés est dessiné sur le canvas de fond. */

  const FORMES = {
    cercle: function () {
      const pts = [];
      const N = 48;
      for (let i = 0; i < N; i++) {
        const t = (i / N) * Math.PI * 2;
        pts.push({
          x: 0.5 + 0.35 * Math.cos(t),
          y: 0.5 + 0.35 * Math.sin(t),
        });
      }
      return pts;
    },
    carré: function () {
      // 4 côtés de 24 points chacun (point final partagé)
      const pts = [];
      const m = 0.22; // marge
      const cotes = [
        [[m, m], [1 - m, m]],
        [[1 - m, m], [1 - m, 1 - m]],
        [[1 - m, 1 - m], [m, 1 - m]],
        [[m, 1 - m], [m, m]],
      ];
      const parCote = 24;
      cotes.forEach(function ([a, b]) {
        for (let i = 0; i < parCote; i++) {
          const t = i / parCote;
          pts.push({
            x: a[0] + (b[0] - a[0]) * t,
            y: a[1] + (b[1] - a[1]) * t,
          });
        }
      });
      return pts;
    },
    étoile: function () {
      // Étoile à 5 branches
      const pts = [];
      const R = 0.4;
      const r = 0.16;
      const centres = [];
      for (let k = 0; k < 5; k++) {
        const tExt = -Math.PI / 2 + (k * 2 * Math.PI) / 5;
        const tInt = tExt + Math.PI / 5;
        centres.push({
          x: 0.5 + R * Math.cos(tExt),
          y: 0.5 + R * Math.sin(tExt),
        });
        centres.push({
          x: 0.5 + r * Math.cos(tInt),
          y: 0.5 + r * Math.sin(tInt),
        });
      }
      // On échantillonne les 10 segments entre les sommets.
      const parSeg = 12;
      for (let s = 0; s < 10; s++) {
        const a = centres[s];
        const b = centres[(s + 1) % 10];
        for (let i = 0; i < parSeg; i++) {
          const t = i / parSeg;
          pts.push({ x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t });
        }
      }
      return pts;
    },
    maison: function () {
      // Carré pour le corps + toit en triangle + cheminée simple.
      const pts = [];
      const corps = [
        [0.25, 0.45],
        [0.75, 0.45],
        [0.75, 0.85],
        [0.25, 0.85],
        [0.25, 0.45],
      ];
      const toit = [
        [0.2, 0.45],
        [0.5, 0.18],
        [0.8, 0.45],
      ];
      const segments = [
        [corps[0], corps[1]],
        [corps[1], corps[2]],
        [corps[2], corps[3]],
        [corps[3], corps[4]],
        [toit[0], toit[1]],
        [toit[1], toit[2]],
      ];
      const parSeg = 20;
      segments.forEach(function ([a, b]) {
        for (let i = 0; i < parSeg; i++) {
          const t = i / parSeg;
          pts.push({
            x: a[0] + (b[0] - a[0]) * t,
            y: a[1] + (b[1] - a[1]) * t,
          });
        }
      });
      return pts;
    },
  };

  function choisirExercice(nom) {
    etat.formeActive = etat.formeActive === nom ? null : nom;
    etat.completAnnonce = false;
    masquerBandeau();
    boutonsExercice.forEach(function (b) {
      b.classList.toggle(
        "selectionne",
        b.dataset.forme === etat.formeActive
      );
    });
    dessinerGuide();
  }

  /* ---------------- Tracé en pointillés (canvas de fond) ---------------- */
  function dessinerGuide() {
    ctxGuide.clearRect(0, 0, canvasGuide.width, canvasGuide.height);
    if (!etat.formeActive || !FORMES[etat.formeActive]) return;

    const points = FORMES[etat.formeActive]();
    etat.pointsCibles = points.map(function (p) {
      return {
        x: p.x * canvasGuide.width,
        y: p.y * canvasGuide.height,
      };
    });

    ctxGuide.save();
    ctxGuide.strokeStyle = "#8338ec";
    ctxGuide.lineWidth = 4;
    ctxGuide.setLineDash([12, 10]); // tracé en pointillés
    ctxGuide.lineCap = "round";
    ctxGuide.beginPath();
    const premiers = etat.pointsCibles[0];
    ctxGuide.moveTo(premiers.x, premiers.y);
    etat.pointsCibles.forEach(function (p) {
      ctxGuide.lineTo(p.x, p.y);
    });
    ctxGuide.stroke();
    ctxGuide.restore();
  }

  /* ---------------- Détection de complétion approximative
     On compare la couverture des points du tracé guide par
     les pixels dessinés (analyse de l'image du canvas). */
  function calculerCouverture() {
    if (!etat.pointsCibles.length) return 0;
    let data;
    try {
      data = ctxDessin.getImageData(0, 0, canvasDessin.width, canvasDessin.height);
    } catch (_e) {
      return 0; // canvas "pollué" : impossible d'analyser
    }
    const pixels = data.data;
    const largeur = canvasDessin.width;
    const tolérance = Math.max(8, etat.taille); // rayon de recherche en px
    let couverts = 0;

    etat.pointsCibles.forEach(function (p) {
      const cx = Math.round(p.x);
      const cy = Math.round(p.y);
      // Recherche d'un pixel non transparent autour du point cible.
      let trouve = false;
      for (let dy = -tolérance; dy <= tolérance && !trouve; dy++) {
        for (let dx = -tolérance; dx <= tolérance && !trouve; dx++) {
          const x = cx + dx;
          const y = cy + dy;
          if (x < 0 || y < 0 || x >= largeur || y >= canvasDessin.height) continue;
          const alpha = pixels[(y * largeur + x) * 4 + 3];
          if (alpha > 30) trouve = true; // pixel dessiné (alpha significatif)
        }
      }
      if (trouve) couverts++;
    });

    return couverts / etat.pointsCibles.length;
  }

  function verifierCompletion() {
    if (!etat.formeActive || etat.completAnnonce) return;
    const couverture = calculerCouverture();
    if (couverture >= SEUIL_COMPLETION) {
      etat.completAnnonce = true;
      afficherBandeau(
        "🌟 Bravo ! " +
          encouragementAleatoire() +
          " 🌟"
      );
    }
  }

  function encouragementAleatoire() {
    const i = Math.floor(Math.random() * ENCOURAGEMENTS.length);
    return ENCOURAGEMENTS[i];
  }

  /* ---------------- Bandeau d'encouragement ---------------- */
  function afficherBandeau(texte) {
    bandeau.textContent = texte;
    bandeau.hidden = false;
    // Petite animation : on attend un tick pour déclencher la transition.
    requestAnimationFrame(function () {
      bandeau.classList.add("visible");
    });
  }

  function masquerBandeau() {
    bandeau.classList.remove("visible");
    bandeau.hidden = true;
  }

  /* ---------------- Filage des événements ---------------- */
  function connecterEvenements() {
    // Dessin au pointeur (souris, tactile, stylet).
    canvasDessin.addEventListener("pointerdown", demarrerDessin);
    canvasDessin.addEventListener("pointermove", continuerDessin);
    canvasDessin.addEventListener("pointerup", terminerDessin);
    canvasDessin.addEventListener("pointercancel", terminerDessin);
    canvasDessin.addEventListener(
      "pointerleave",
      function () {
        if (etat.enCours) terminerDessin({ pointerId: -1 });
      }
    );

    // Tailles de pinceau.
    boutonsTaille.forEach(function (b) {
      b.addEventListener("click", function () {
        choisirTaille(Number(b.dataset.taille));
      });
    });

    // Gomme.
    btnGomme.addEventListener("click", function () {
      etat.gomme = !etat.gomme;
      majBoutonGomme();
    });

    // Effacer tout.
    btnEffacer.addEventListener("click", effacerTout);

    // Exercices guidés.
    boutonsExercice.forEach(function (b) {
      b.addEventListener("click", function () {
        choisirExercice(b.dataset.forme);
      });
    });

    // Redimensionnement responsive du canvas.
    window.addEventListener("resize", redimensionner);
    if (typeof ResizeObserver !== "undefined") {
      const ro = new ResizeObserver(function () {
        redimensionner();
      });
      ro.observe(canvasDessin.parentElement);
    }
  }

  /* ---------------- Initialisation ---------------- */
  function initialiser() {
    construirePalette();
    choisirTaille(TAILLES.moyen);
    majBoutonGomme();
    connecterEvenements();
    redimensionner();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initialiser);
  } else {
    initialiser();
  }
})();

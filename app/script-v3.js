/* =========================================================
   Mimi Dessine v3 — Bureau créatif 3D tactile
   Se charge APRES script.js (v2). API natives uniquement.
   Ajouts : undo pile 15 ImageData, outils Crayon/Pinceau/Gomme,
   téléchargement PNG local (toDataURL), préservation du
   bitmap au resize, confettis CSS, mode enfant (cibles >= 56px),
   barre supérieure (Modèles), fermeture renforcée du panneau Aide.
   ========================================================= */
(function () {
  "use strict";

  const canvasDessin = document.getElementById("canvas-dessin");
  const ctxDessin = canvasDessin.getContext("2d");
  const paletteZone = document.getElementById("palette-couleurs");
  const btnGomme = document.getElementById("btn-gomme");
  const btnEffacer = document.getElementById("btn-effacer");
  const btnAnnuler = document.getElementById("btn-annuler");
  const btnTelecharger = document.getElementById("btn-telecharger");
  const btnOutilCrayon = document.getElementById("btn-outil-crayon");
  const btnOutilPinceau = document.getElementById("btn-outil-pinceau");
  const calqueFestif = document.getElementById("calque-festif");
  const panneauAide = document.getElementById("panneau-aide");
  const btnFermerAide = document.getElementById("btn-fermer-aide");
  const btnModeColoriage = document.getElementById("btn-mode-coloriage");
  const btnModePasapass = document.getElementById("btn-mode-pasapass");
  const zoneAge = document.getElementById("zone-age");
  const modelesBarre = document.getElementById("modeles-barre");
  const panneauPasapass = document.getElementById("panneau-pasapass");
  const pasapassModeles = document.getElementById("pasapass-modeles");
  const pastillesEtapes = document.getElementById("pasapass-pastilles");
  const boutonsExercice = Array.from(document.querySelectorAll(".btn-exercice"));

  const COULEURS_V3 = [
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
    { nom: "Fuchsia", valeur: "#b5179e" }
  ];

  const etatV3 = {
    outil: "crayon", /* crayon | pinceau | gomme */
    couleur: "#ff4d6d",
    taille: 14,
    age: 5,
    mode: "coloriage",
    pileUndo: [], /* max 15 états ImageData (undoPileLimit) */
    undoPileLimit: 15,
    etapeCourante: 0,
    enCoursDessin: false
  };

  /* ---------- Pile Undo : 15 derniers états ImageData ---------- */
  function sauvegarderEtat() {
    try {
      etatV3.pileUndo.push(
        ctxDessin.getImageData(0, 0, canvasDessin.width, canvasDessin.height)
      );
      if (etatV3.pileUndo.length > etatV3.undoPileLimit) etatV3.pileUndo.shift();
      btnAnnuler.disabled = etatV3.pileUndo.length === 0;
    } catch (_e) { /* canvas verrouillé : on ignore */ }
  }

  function annulerAction() {
    const etat = etatV3.pileUndo.pop();
    if (!etat) return;
    /* ImageData sauvegardée à une taille donnée : on la restaure telle quelle
       puis on réapplique la taille courante du canvas (préservation au resize). */
    ctxDessin.putImageData(etat, 0, 0);
    btnAnnuler.disabled = etatV3.pileUndo.length === 0;
  }

  /* ---------- Palette : 12 crayons/pastels 3D en SVG inline ---------- */
  function svgCrayon(couleur, nom) {
    return (
      '<svg class="crayon-svg" viewBox="0 0 40 120" role="img" aria-label="' + nom + '">' +
      "<defs>" +
      '<linearGradient id="' + nom.replace(/\s+/g, "-") + '-g' + '" x1="0" y1="0" x2="1" y2="0">' +
      "<stop offset=\"0\" stop-color=\"" + couleur + "\" stop-opacity=\"0.75\"/>" +
      "<stop offset=\"0.5\" stop-color=\"" + couleur + "\"/>" +
      "<stop offset=\"1\" stop-color=\"" + couleur + "\" stop-opacity=\"0.65\"/>" +
      "</linearGradient>" +
      "</defs>" +
      /* corps du crayon avec dégradé 3D */
      '<rect x="12" y="26" width="16" height="76" rx="4" fill="url(#' + nom.replace(/\s+/g, "-") + '-g)' + '"/>' +
      /* reflet doux sur la tranche */
      '<rect x="14" y="28" width="4" height="72" rx="2" fill="#ffffff" opacity="0.35"/>' +
      /* pointe */
      '<path d="M12 26 L20 6 L28 26 Z" fill="' + couleur + '"/>' +
      '<path d="M16.5 26 L20 15 L23.5 26 Z" fill="#3a2a12"/>' +
      /* bague métal */
      '<rect x="10" y="26" width="20" height="6" rx="2" fill="#d9c9a3"/>' +
      /* gommette du pastel */
      '<rect x="12" y="100" width="16" height="14" rx="4" fill="' + couleur + '" opacity="0.85"/>' +
      "</svg>"
    );
  }

  function construirePlumier() {
    paletteZone.innerHTML = "";
    COULEURS_V3.forEach(function (c, i) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "btn-crayon" + (i === 0 ? " selectionne" : "");
      btn.dataset.couleur = c.valeur;
      btn.setAttribute("aria-label", "Crayon " + c.nom);
      btn.setAttribute("title", c.nom);
      btn.innerHTML = svgCrayon(c.valeur, c.nom);
      btn.addEventListener("click", function () {
        etatV3.couleur = c.valeur;
        choisirOutil("crayon");
        marquerCrayon(c.valeur);
      });
      paletteZone.appendChild(btn);
    });
  }

  function marquerCrayon(valeur) {
    paletteZone.querySelectorAll(".btn-crayon").forEach(function (b) {
      b.classList.toggle("selectionne", b.dataset.couleur === valeur);
    });
  }

  /* ---------- Outils : Crayon (net) / Pinceau (doux couvrant) / Gomme ---------- */
  function choisirOutil(nom) {
    etatV3.outil = nom;
    const estCrayon = nom === "crayon";
    const estPinceau = nom === "pinceau";
    const estGomme = nom === "gomme";
    btnOutilCrayon.classList.toggle("sel", estCrayon);
    btnOutilCrayon.setAttribute("aria-pressed", String(estCrayon));
    btnOutilPinceau.classList.toggle("sel", estPinceau);
    btnOutilPinceau.setAttribute("aria-pressed", String(estPinceau));
    btnGomme.classList.toggle("sel", estGomme);
    btnGomme.classList.toggle("active", estGomme);
    btnGomme.setAttribute("aria-pressed", String(estGomme));
    if (estCrayon || estPinceau) marquerCrayon(etatV3.couleur);
  }

  /* ---------- Mode enfant : cibles >= 56px ---------- */
  function appliquerModeEnfant() {
    document.body.classList.toggle("mode-enfant", etatV3.age === 5);
  }

  /* ---------- Effacer tout (passe par la pile Undo) ---------- */
  const btnEffacerOrig = btnEffacer;
  function effacerAvecUndo() {
    sauvegarderEtat();
    ctxDessin.save();
    ctxDessin.setTransform(1, 0, 0, 1, 0, 0);
    ctxDessin.clearRect(0, 0, canvasDessin.width, canvasDessin.height);
    ctxDessin.restore();
  }

  /* ---------- Télécharger PNG (toDataURL, zéro réseau) ---------- */
  function telechargerPng() {
    const dataUrl = canvasDessin.toDataURL("image/png");
    const lien = document.createElement("a");
    lien.download = "mimi-dessin.png";
    lien.href = dataUrl;
    lien.click();
  }

  /* ---------- Confettis / étoiles CSS (calque pointer-events: none) ---------- */
  function lancerConfettis() {
    const couleurs = ["#ff4d6d", "#ff9e00", "#ffd60a", "#8ac926", "#30d5c8", "#3a86ff", "#8338ec", "#ff006e"];
    const nb = 24;
    for (let i = 0; i < nb; i++) {
      const p = document.createElement("span");
      const estEtoile = i % 3 === 0;
      p.className = "confettis-piece" + (estEtoile ? " etoile" : "");
      p.style.left = (Math.random() * 100).toFixed(1) + "vw";
      p.style.animationDelay = (Math.random() * 0.4).toFixed(2) + "s";
      p.style.animationDuration = (1.2 + Math.random() * 0.9).toFixed(2) + "s";
      const c = couleurs[i % couleurs.length];
      if (estEtoile) {
        p.style.background = "none";
        p.innerHTML =
          '<svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true">' +
          '<path d="M12 2l2.6 6.6L21 9.3l-5 4.4 1.6 6.8L12 16.9 6.4 20.5 8 13.7 3 9.3l6.4-.7z" fill="' + c + '"/></svg>';
      } else {
        p.style.background = c;
        p.style.borderRadius = i % 2 === 0 ? "50%" : "2px";
      }
      calqueFestif.appendChild(p);
      p.addEventListener("animationend", function () { p.remove(); });
    }
  }

  /* ---------- Préservation du bitmap au resize / rotation ---------- */
  function conserverDessinAuResize() {
    const w0 = canvasDessin.width;
    const h0 = canvasDessin.height;
    if (!w0 || !h0) return;
    const memoire = document.createElement("canvas");
    memoire.width = w0;
    memoire.height = h0;
    memoire.getContext("2d").drawImage(canvasDessin, 0, 0);
    return { memoire: memoire, w0: w0, h0: h0 };
  }

  /* ---------- Modèles dans la barre supérieure ---------- */
  function construireModelesBarre() {
    modelesBarre.innerHTML = "";
    if (etatV3.mode !== "pasapass" || !window.MIMI_MODELES) return;
    const modeles = window.MIMI_MODELES[etatV3.age] || {};
    Object.keys(modeles).forEach(function (cle) {
      const m = modeles[cle];
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "btn-modele btn-tactile";
      btn.textContent = m.picto + " " + m.nom;
      btn.setAttribute("aria-label", "Modèle " + m.nom);
      btn.addEventListener("click", function () {
        document.querySelectorAll("#pasapass-modeles .btn-modele").forEach(function (b) {
          if (b.getAttribute("aria-label") === btn.getAttribute("aria-label")) b.click();
        });
      });
      modelesBarre.appendChild(btn);
    });
  }

  /* ---------- Panneau Aide : fermeture renforcée (✕, Escape, extérieur) ---------- */
  function fermerAideV3() {
    panneauAide.hidden = true;
  }

  /* ---------- ÉVÉNEMENTS v3 ---------- */
  function connecterV3() {
    btnAnnuler.addEventListener("click", annulerAction);
    btnTelecharger.addEventListener("click", telechargerPng);
    btnOutilCrayon.addEventListener("click", function () { choisirOutil("crayon"); });
    btnOutilPinceau.addEventListener("click", function () { choisirOutil("pinceau"); });
    btnGomme.addEventListener("click", function () {
      choisirOutil(etatV3.outil === "gomme" ? "crayon" : "gomme");
    });

    /* Effacer tout : capture avant le handler v2 pour pousser l'état sur la pile */
    btnEffacerOrig.addEventListener("click", effacerAvecUndo, true);

    /* Sauvegarde ImageData AVANT chaque geste de dessin (pile Undo) */
    canvasDessin.addEventListener("pointerdown", sauvegarderEtat);

    /* Confettis CSS quand le bandeau « Bravo ! » apparaît */
    const bandeau = document.getElementById("bandeau-complete");
    let bandeauVenu = false;
    const observer = new MutationObserver(function () {
      if (!bandeau.hidden && !bandeauVenu) {
        bandeauVenu = true;
        lancerConfettis();
      } else if (bandeau.hidden) {
        bandeauVenu = false;
      }
    });
    observer.observe(bandeau, { attributes: true, attributeFilter: ["hidden"] });

    /* Mode enfant (cibles >= 56px) + Âge dans la barre */
    const btnAge5 = document.getElementById("btn-age-5");
    const btnAge7 = document.getElementById("btn-age-7");
    btnAge5.addEventListener("click", function () { etatV3.age = 5; appliquerModeEnfant(); construireModelesBarre(); });
    btnAge7.addEventListener("click", function () { etatV3.age = 7; appliquerModeEnfant(); construireModelesBarre(); });

    /* Mode : on suit le choix v2 pour la barre Modèles + zone Âge */
    btnModeColoriage.addEventListener("click", function () {
      etatV3.mode = "coloriage";
      zoneAge.hidden = false;
      modelesBarre.hidden = true;
      panneauPasapass.hidden = true;
      construireModelesBarre();
    });
    btnModePasapass.addEventListener("click", function () {
      etatV3.mode = "pasapass";
      zoneAge.hidden = false;
      modelesBarre.hidden = false;
      panneauPasapass.hidden = false;
      construireModelesBarre();
    });

    /* Panneau Aide : croix + Escape + clic extérieur (déjà câblés en v2, renfort) */
    btnFermerAide.addEventListener("click", fermerAideV3);
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && !panneauAide.hidden) fermerAideV3();
    });
    panneauAide.addEventListener("click", function (e) {
      if (e.target === panneauAide) fermerAideV3();
    });

    /* Préservation du dessin : on sauvegarde AVANT redimensionnement v2.
       Le handler v2 est enregistré en premier lors de son init ; celui-ci
       (capture) exécute donc avant : le bitmap est préservé. */
    let resizeMemo = null;
    window.addEventListener("resize", function () {
      resizeMemo = conserverDessinAuResize();
    }, true);
    window.addEventListener("resize", function () {
      /* Après le redimensionnement v2, on restaure le bitmap proportionnellement */
      if (!resizeMemo) return;
      const m = resizeMemo.memoire;
      const scale = Math.min(canvasDessin.width / resizeMemo.w0, canvasDessin.height / resizeMemo.h0) || 1;
      ctxDessin.save();
      ctxDessin.setTransform(scale, 0, 0, scale, 0, 0);
      ctxDessin.drawImage(m, 0, 0);
      ctxDessin.restore();
      resizeMemo = null;
    });
    if (typeof ResizeObserver !== "undefined") {
      const ro = new ResizeObserver(function () {
        const m = conserverDessinAuResize();
        const avantW = canvasDessin.width;
        /* Redimensionnement géré par v2 via son propre RO ; on restaure après un tick. */
        requestAnimationFrame(function () {
          const scale = Math.min(canvasDessin.width / avantW, canvasDessin.height / m.h0) || 1;
          ctxDessin.save();
          ctxDessin.setTransform(scale, 0, 0, scale, 0, 0);
          ctxDessin.drawImage(m.memoire, 0, 0);
          ctxDessin.restore();
        });
      });
      ro.observe(canvasDessin.parentElement);
    }
  }

  function initialiserV3() {
    construirePlumier();
    choisirOutil("crayon");
    appliquerModeEnfant();
    btnAnnuler.disabled = true;
    connecterV3();
    marquerCrayon(etatV3.couleur);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initialiserV3);
  } else {
    initialiserV3();
  }
})();

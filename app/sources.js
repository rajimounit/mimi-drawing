/* =========================================================
   Mimi Dessine — Sources scientifiques (embarquées en dur)
   Articles récupérés via OpenAlex API (2024-01-15) :
   https://api.openalex.org/works?search=children+drawing+learning+digital+scaffolding&filter=from_publication_date:2020-01-01&per-page=5
   Aucun fetch au runtime, données embarquées.
   ========================================================= */
(function () {
  "use strict";

  var ARTICLES = [
    {
      doi: "10.1007/s10643-024-01675-z",
      titre: "Maternal Scaffolding of Iranian Children's Extramural Informal Digital Learning of English (IDLE): A Qualitative Study",
      annee: 2024,
      auteurs: ["Ali Soyoof", "Barry Lee Reynolds", "Michelle M. Neumann", "Boris Vazquez-Calvo"],
      revue: "Early Childhood Education Journal"
    },
    {
      doi: "10.1007/s40751-026-00197-0",
      titre: "Scaffolding Early Mathematics in a Complex Intervention: Teachers' use of Digital and Physical Teacher Tools to Enhance Children's Cognition and Learning",
      annee: 2026,
      auteurs: ["Dilara Y Arslan", "Sofia J Frankenberg", "Susanne Kjällander"],
      revue: "Digital Experiences in Mathematics Education"
    },
    {
      doi: "10.53964/jmer.2023005",
      titre: "Exploring Game Behavior, Scaffolding, and Learning Mathematics in Digital Game-Based Learning Apps on Children",
      annee: 2023,
      auteurs: ["Siavash A. Hayati", "Najmeh Behnamnia"],
      revue: "Journal of Modern Educational Research"
    },
    {
      doi: "10.1080/10447318.2025.2498492",
      titre: "COLP: Scaffolding Children's Online Long-Term Collaborative Learning",
      annee: 2025,
      auteurs: ["Siyu Zha", "Yuanrong Tang", "Jiangtao Gong", "Yingqing Xu"],
      revue: "International Journal of Human-Computer Interaction"
    },
    {
      doi: "10.62515/eduhappiness.v5i2.1533",
      titre: "Analysis of the Teacher's Role in Digital Media-Based Learning Activities Through the Scaffolding Method in Early Childhood Education",
      annee: 2026,
      auteurs: ["Tria Rizky Gantika", "Asep Kurnia Jayadinata", "Dhea Ardiyanti"],
      revue: "Edu Happiness: Jurnal Ilmiah Perkembangan Anak Usia Dini"
    }
  ];

  /* Expose les articles pour que script.js puisse les afficher */
  window.MIMI_SOURCES = ARTICLES;

  /* Remplit la liste dans le panneau Aide */
  function remplirSources() {
    var liste = document.getElementById("liste-sources");
    if (!liste) return;
    ARTICLES.forEach(function (art) {
      var li = document.createElement("li");
      var auteurs = art.auteurs.slice(0, 3).join(", ");
      if (art.auteurs.length > 3) auteurs += " et al.";
      li.textContent = art.auteurs.length ? auteurs + " (" + art.annee + "). " + art.titre + ". " + art.revue + ". DOI: " + art.doi : "";
      liste.appendChild(li);
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", remplirSources);
  } else {
    remplirSources();
  }
})();

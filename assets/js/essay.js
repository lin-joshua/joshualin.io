// Essays (assets/css/essay.css): math, and notes in the margin.
//
// Math is written in the page as TeX, $...$ inline and $$...$$ on its own
// line, and KaTeX (assets/vendor/katex, loaded before this) draws it. A
// dollar sign meant as money goes in <span class="no-math">, which is left
// as it is.
//
// Each <aside> is a note on the paragraph before it. Where the browser can
// place one element beside another (CSS anchor positioning), each note is
// joined to its paragraph, and html.margin-notes moves the notes into the
// right margin on a wide window. Elsewhere they stay in the text.
(function () {
  "use strict";

  var article = document.querySelector(".essay-content");
  if (!article) return;

  if (window.renderMathInElement) {
    renderMathInElement(article, {
      delimiters: [
        { left: "$$", right: "$$", display: true },
        { left: "$", right: "$", display: false },
      ],
      ignoredClasses: ["no-math"],
      throwOnError: false,
    });
  }

  if (window.CSS && CSS.supports("top: anchor(top)")) {
    Array.prototype.forEach.call(article.querySelectorAll("aside"), function (note, index) {
      var paragraph = note.previousElementSibling;
      if (!paragraph) return;
      var name = "--note-" + index;
      paragraph.style.setProperty("anchor-name", name);
      note.style.setProperty("position-anchor", name);
    });
    document.documentElement.classList.add("margin-notes");
  }

  // The words sweep in when arriving from another page (site.css). Where the
  // browser sweeps them itself this class is gone already; where the page
  // sweeps them, its mask would hide the notes in the margin, outside the
  // column, so it ends with the sweep.
  var shell = document.querySelector(".page-shell");
  if (shell && document.documentElement.classList.contains("is-arriving")) {
    shell.addEventListener("animationend", function () {
      document.documentElement.classList.remove("is-arriving");
    });
  }
})();

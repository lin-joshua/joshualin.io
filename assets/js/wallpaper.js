// The picture behind the pages (site.css, "The picture behind"; which
// picture each page shows, tools/wallpaper.py).
//
// On a first visit the picture fades in once it is ready to be shown, both
// copies of it at once, so the words never stand over the picture before
// its light is eased behind them. A line in each page's <head> sets
// html.wallpaper-pending, and ends the wait itself after 4 seconds.
//
// Following a link to another page of the site, the page marks the time,
// and the picture it shows, in sessionStorage; the next page's <head> reads
// them and sweeps its words in. If the next page shows the same picture,
// the picture is there at once, as the browser already has it; if not, the
// new picture fades in once it is ready, as on a first visit, while the old
// one fades out over it (html.wallpaper-changing).
//
// So that a different picture is ready by then, once this page's picture is
// shown the page fetches the pictures of the pages its menu links to, unless
// the visitor has asked to save data.
(function () {
  "use strict";

  var root = document.documentElement;
  var images = Array.prototype.slice.call(document.querySelectorAll(".wallpaper img"));
  var meta = document.querySelector('meta[name="wallpaper"]');
  var picture = meta ? meta.content : "";

  function ready(image) {
    // decode() resolves once the image can be shown without a wait; an image
    // that fails to load ends the wait too, and the page keeps its background.
    return image.decode ? image.decode().catch(function () {}) : Promise.resolve();
  }

  var shown = Promise.all(images.map(ready));
  if (root.classList.contains("wallpaper-pending")) {
    shown.then(function () {
      root.classList.remove("wallpaper-pending");
    });
  }

  // A link to another page of this site, followed in this tab.
  function pageLink(link) {
    if (!link || (link.target && link.target !== "_self") || link.hasAttribute("download")) return null;
    var url = new URL(link.href, location.href);
    if (url.origin !== location.origin) return null;
    if (url.pathname === location.pathname && url.search === location.search) return null;
    return url;
  }

  // The pictures of the pages the menu links to, where they differ from this
  // page's: read from each page's markup, and put in a hidden box in this
  // page, so the browser picks the size and format it will pick there, and
  // keeps the files.
  // A copy of a <picture> that fetches only the file the browser would pick.
  // A plain copy (importNode) gives the <img> its src before it is in the
  // <picture>, and Safari then fetches the JPEG as well as the AVIF; so the
  // <img> goes in first, with no src, and is given its srcset last.
  function copyPicture(element) {
    var picture = document.createElement("picture");
    Array.prototype.forEach.call(element.querySelectorAll("source"), function (source) {
      var copy = document.createElement("source");
      copy.type = source.type;
      copy.sizes = source.sizes;
      copy.srcset = source.srcset;
      picture.appendChild(copy);
    });
    var original = element.querySelector("img");
    var image = document.createElement("img");
    image.alt = "";
    picture.appendChild(image);
    image.sizes = original.sizes;
    image.srcset = original.srcset;
    return picture;
  }

  function fetchNextPictures() {
    var connection = navigator.connection;
    if (connection && (connection.saveData || /2g/.test(connection.effectiveType || ""))) return;
    var box = document.createElement("div");
    box.hidden = true;
    box.setAttribute("aria-hidden", "true");
    var seen = {};
    Array.prototype.forEach.call(document.querySelectorAll(".site-nav a[href]"), function (link) {
      var url = pageLink(link);
      if (!url || seen[url.pathname]) return;
      seen[url.pathname] = true;
      fetch(url.href, { credentials: "same-origin" })
        .then(function (response) {
          return response.ok ? response.text() : "";
        })
        .then(function (html) {
          var page = new DOMParser().parseFromString(html, "text/html");
          var next = page.querySelector('meta[name="wallpaper"]');
          if (!next || next.content === picture) return;
          if (!box.parentNode) document.body.appendChild(box);
          Array.prototype.forEach.call(page.querySelectorAll(".wallpaper picture"), function (element) {
            box.appendChild(copyPicture(element));
          });
        })
        .catch(function () {});
    });
  }

  shown.then(function () {
    if (window.requestIdleCallback) requestIdleCallback(fetchNextPictures, { timeout: 2000 });
    else setTimeout(fetchNextPictures, 200);
  });

  // From page to page. Links that open elsewhere, are clicked with a key
  // held, or stay on this page, mark nothing.
  document.addEventListener("click", function (event) {
    if (event.defaultPrevented || event.button !== 0) return;
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    if (!pageLink(event.target instanceof Element && event.target.closest("a[href]"))) return;
    try {
      sessionStorage.setItem("left-page", String(Date.now()));
      sessionStorage.setItem("left-wallpaper", picture);
    } catch (error) {}
  });
})();

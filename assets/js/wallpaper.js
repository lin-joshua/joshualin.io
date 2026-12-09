// The picture behind the pages (site.css, "The picture behind"; which
// picture, tools/wallpaper.py).
//
// On a first visit the picture fades in once it is ready to be shown, both
// copies of it at once, so the words never stand over the picture before
// its light is eased behind them. A line in each page's <head> sets
// html.wallpaper-pending, and ends the wait itself after 4 seconds.
//
// Following a link to another page of the site, the page marks the time in
// sessionStorage; the next page's <head> reads it, sweeps its words in, and
// shows the picture at once, as the browser already has it.
(function () {
  "use strict";

  var root = document.documentElement;
  var images = Array.prototype.slice.call(document.querySelectorAll(".wallpaper img"));

  function ready(image) {
    // decode() resolves once the image can be shown without a wait; an image
    // that fails to load ends the wait too, and the page keeps its background.
    return image.decode ? image.decode().catch(function () {}) : Promise.resolve();
  }

  if (root.classList.contains("wallpaper-pending")) {
    Promise.all(images.map(ready)).then(function () {
      root.classList.remove("wallpaper-pending");
    });
  }

  // From page to page. Links that open elsewhere, are clicked with a key
  // held, or stay on this page, mark nothing.
  document.addEventListener("click", function (event) {
    if (event.defaultPrevented || event.button !== 0) return;
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    var link = event.target instanceof Element && event.target.closest("a[href]");
    if (!link || (link.target && link.target !== "_self") || link.hasAttribute("download")) return;
    var url = new URL(link.href, location.href);
    if (url.origin !== location.origin) return;
    if (url.pathname === location.pathname && url.search === location.search) return;
    try {
      sessionStorage.setItem("left-page", String(Date.now()));
    } catch (error) {}
  });
})();

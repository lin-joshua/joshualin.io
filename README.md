# joshualin.io

Joshua Lin's personal website. It is a static site with no build step: the
HTML, CSS and JavaScript in this repository are served exactly as written by
GitHub Pages, at the domain in `CNAME`.

## Pages

| Address           | File             | What it is                                                     |
| ----------------- | ---------------- | -------------------------------------------------------------- |
| `/`               | `index.html`     | Home: a short introduction.                                    |
| `/anthology.html` | `anthology.html` | Anthology: favourite music, books, films and quotes, as a list. |
| `/library.html`   | `library.html`   | Forwards to the anthology, so old links still work.            |
| `/essays/*.html`  | `essays/*.html`  | Essays, each made from `essays/_template.html` (see "Essays"). |

The pages stay at the top level so that their addresses never change.

## Folders

```
index.html, anthology.html, library.html   the pages
CNAME                                      the domain, for GitHub Pages
serve.py                                   a local server for working on the site (see below)
favicon.ico, favicon.svg,                  icons; browsers look for these at the top level
apple-touch-icon.png

assets/css/
  fonts.css         the fonts, served from assets/fonts/ (see "Design")
  site.css          shared by every page: palette, type, layout, scrollbar, the table of contents
  anthology.css     the anthology's list: links to recordings, years, series that open
  essay.css         essays: book paragraphs, ruled headings, margin notes, figures, code, math

assets/js/
  scrollbar.js      the slim scrollbar on every page
  wallpaper.js      fades the picture in on a first visit; marks a link followed to another page
  essay.js          essays: draws the math, and moves notes into the margin

assets/vendor/katex/
  KaTeX 0.19.1, which draws an essay's math: its script, styles and fonts (WOFF2 only), with its licence

assets/images/
  <name>-*.avif, .jpg       a picture that can go behind the pages, at three widths (see "The picture behind")
  <name>-held-*.avif, .jpg  the same, its bright light eased down, behind the words

assets/fonts/
  alegreya/         Alegreya and Alegreya SC, as Google Fonts serves them, with their licence
  lxgw-wenkai/      LXGW WenKai GB Screen, only the characters the site sets in it, with its licence
  courier-prime/    Courier Prime, for code in essays, with its licence

essays/
  _template.html    the template for an essay (not published: GitHub Pages leaves out names starting with _)

tools/
  wallpaper.py      lists the pictures, chooses the one the pages show, rebuilds them (see "The picture behind")
  fonts.py          rebuilds the small copy of LXGW WenKai, after adding Chinese text (see "Design")
```

## Running it locally

From the repository's folder:

```bash
python3 serve.py
```

Then open <http://localhost:8123/>.

`serve.py` is Python's own file server, set to tell the browser not to keep
any file, so a reload always shows your latest edits. With plain
`python3 -m http.server`, the browser can go on showing an old copy of a file
you have just changed. It answers only this computer; for another port, give
it as `python3 serve.py 8000`.

## The anthology

`anthology.html` is a list of favourites, set like a book's table of
contents: music, books (short stories first), films and quotes. A series is
one line that opens to its volumes, and a piece of music links to a
recording of it on YouTube.

The list is plain HTML in the page, edited by hand; copying a line like the
one wanted and changing it is the easiest way to add one. Each part of it:

- A work is an `<li>` in a `<ul class="contents">`: its title in `<i>` (a
  short story upright, in curly quotes), its year in `<span class="year">`,
  an empty `<span class="leader">` for the dotted line, and its maker in
  `<span class="creator">`.
- A series is an `<li class="series">` holding a `<details>`: its `<summary>`
  is the line, and an `<ol class="vol-list">` lists its volumes, numbered in
  Roman numerals when it opens.
- A piece of music names its composer first, links its title to a recording
  (`<a class="recording">`), and names its performer on the right.
- A quote is a `<blockquote class="epigraph">`, its source in
  `<span class="author">`.

The headings' ids (`anthology/films` and so on) are kept so that links to
each part go on working.

## Essays

An essay is one page in `essays/`, copied from the template:

```bash
cp essays/_template.html essays/<short-title>.html
```

The template holds one of each thing an essay can have, with a comment on
how to write it: the header (title, subtitle, author and dates), an
epigraph, an abstract, parts (`<h2>`) and sections (`<h3>`), notes in the
margin (`<aside>`, after the paragraph it is about), math in TeX (`$...$`
and `$$...$$`), lists, figures, tables, quotations, code, a section break
(`<hr>`), and the closing parts: related work, conclusion,
acknowledgements, a BibTeX citation and references. Replace each `TODO`,
and delete what you do not use. Pictures for an essay go in
`essays/<short-title>/`.

The type follows Ryan Greene's essays (greene.sh): paragraphs justified and
hyphenated, each after the first marked by an indent rather than a blank
line; parts under spaced capitals over a thin rule; notes in the right
margin on a wide window, and in the text, small, on a narrow one.

## The picture behind

A page can show a photograph of the sky behind it, fixed to the window, so
the words scroll over it. There are several candidates, and each page shows
one of them, or none: for now both pages show none, only the plain dark gray
background. Visitors cannot change them: which one each page shows is
written into it.

| Name              | Picture                     | Original in `assets/images/`   |
| ----------------- | --------------------------- | ------------------------------ |
| `galactic-center` | The centre of the Milky Way | `Roman (Galactic Center).jpeg` |
| `orion-nebula`    | The Orion Nebula            | `Roman (Orion Nebula).jpeg`    |

`tools/wallpaper.py` lists them and says which page shows which. To show
another, `use` it, on every page or on the pages named; this rewrites the
picture's markup in the page, between the `Wallpaper` comments, and the
`<meta name="wallpaper">` that names it in the page's `<head>`, and needs
nothing but the copies already in the repository:

```bash
uv run tools/wallpaper.py
uv run tools/wallpaper.py use orion-nebula
uv run tools/wallpaper.py use galactic-center anthology.html
```

`use none` shows no picture: the page has its plain dark gray background
(`--background` in `site.css`). The pages show none now.

Each candidate has its settings in `WALLPAPERS` in the script: how much it
is dimmed, and the point kept in view where the window cuts the picture
(`--focus`, and `--focus-narrow` under 600px wide). The Galactic Center
keeps its orange core low in the window, under the opening lines of a page;
the Orion Nebula keeps its bright heart there.

The originals are far too large to serve, or to keep in the repository
(the Galactic Center is 43442 by 51739 pixels, 808 MB), and `.gitignore`
leaves them out. `build` makes the copies the pages use, 1280, 1920 and
2560 pixels wide, as AVIF and as JPEG for browsers without AVIF; each
browser fetches the one its window needs. To change how a picture is made,
or to add a candidate, put its original in `assets/images/`, edit
`WALLPAPERS`, and build it (it needs `uv`):

```bash
uv run tools/wallpaper.py build orion-nebula
```

Each picture is dimmed as a whole, so that it stays behind the words.
Behind the column of text, and only there, the page shows a second copy
whose bright light is eased down: no pixel is brighter than 0.066 in
relative luminance, so the words, `#e8e6df`, stand out from it by at least
7 to 1. Light fainter than that, the stars and the lanes of dust, is not
changed, and every pixel keeps its colour. The copy fades out softly beyond
the column, and below the text, so on a short page the picture under the
words is as bright as elsewhere. Compressing the copy brightens a few
single pixels again, down to about 5.5 to 1 at worst; over the width of a
letter's stroke, the words keep 7 to 1. `build` reads each held copy back
and prints these figures, for a new candidate to be checked against.

The held copy is drawn where the other is, fixed to the window, inside a
box that scrolls with the words, so no script has to follow the scroll.
The box must not be transformed: a transform would fix the picture to the
box instead of to the window.

On a first visit the picture fades in once both copies are ready
(`wallpaper.js`), so the words never stand over the picture before its
light is eased behind them. A page whose pictures have not come after 4
seconds shows its plain background. Without JavaScript the picture shows
as it loads.

A window 1440 by 900 CSS pixels, drawn at 2 pixels per CSS pixel, fetches
the 2560-pixel copies: about 2.6 MB as AVIF for the Galactic Center, and
0.6 MB for the Orion Nebula. 2560 is the widest, so a larger screen gets a
slightly stretched picture rather than a heavier one. A dense field of
stars is much like noise, so it compresses poorly: AVIF saves only about a
fifth on JPEG for the Galactic Center, and any lower quality smears the
stars. A candidate no page shows is never fetched.

Once a page's picture is shown, the page also fetches the pictures of the
pages its menu links to, where they differ from its own, so that the next
page's picture is ready when it opens (`wallpaper.js`); it does not if the
visitor has asked to save data. This costs a visitor who never follows the
link up to 2.6 MB fetched for nothing. The browser keeps the files, so a
page shows its picture at once on the way back.

### From page to page

Following a link to another page of the site, the menu and the picture
stay where they are, and the words change like ink. The old page's words
lift off the paper: they fade, blur a little and rise 4 pixels in 220 ms.
The new page's words come up through the paper behind them, blurred at
first, and settle into place over 560 ms. Both move upwards, so the eye
follows one motion (`site.css`, "From page to page"). On a touch screen
the words fade and move without the blur: blurring each whole page on
every frame made phones drop frames. On an iPhone or an iPad, Safari draws
the change only above its floating toolbar, so the words behind it would
appear only at the end: there the old words lift off first, and then the
new page's words fade in everywhere at once. This needs a
browser that can show both pages at once (a cross-document view
transition): the menu and the rest of the column of each page are
captured on their own, and the picture behind does not move; the old page's picture fades out over the
new one, so that the change in how far down the light is held behind the
words is not seen. Where the two pages show different pictures, the new
one fades in once it is ready, as on a first visit, and the old one fades
out over it as slowly (900 ms), so one picture dissolves into the other.
The link marks which picture the old page showed, beside the time, so the
next page's `<head>` can tell. Elsewhere the new page's words only fade in: following
a link, the page marks the time in `sessionStorage` (`wallpaper.js`), and
the line in the next page's `<head>` reads it before the page is first
shown. A new page of the site needs the same line. With reduced motion the
page changes at once. In Safari, and in every browser on an iPhone, going
back or forward also changes the page at once: Safari slides the pages
itself for a swipe back, and the ink would then play the same change a
second time (the same line skips the view transition). Chrome shows only an
arrow for the swipe, so there the ink plays as for a link.

## Design

The site is dark only. Its palette is two colours, `--background` and `--text`
in `assets/css/site.css`. Text is set in Alegreya and Alegreya SC, with LXGW
WenKai for Chinese.

The fonts are served from the site itself (`assets/fonts/`, declared in
`assets/css/fonts.css`), so the first paint waits on no other server. Each
of Alegreya's files holds one range of characters, as Google Fonts serves
them, and a browser fetches only the ones a page uses; each page fetches the
few it opens with at once (`<link rel="preload">` in its head). WenKai is
many megabytes whole, so the site keeps only the characters it sets in it,
the Chinese on the home page, in one file of a few kilobytes. After adding
Chinese text anywhere, rebuild it, and its range in `fonts.css`:

```bash
uv run tools/fonts.py
```

## Publishing

GitHub Pages publishes the `main` branch. Pushing to `main` updates the site.

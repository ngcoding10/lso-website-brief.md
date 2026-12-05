# Language Service Organization

Website for the Language Service Organization (LSO), a student-led nonprofit
at Avenues NYC that uses English, Spanish, and Chinese to serve New York City
communities.

## Tech

Plain HTML, CSS, and JavaScript. No framework, no build step. Open
`index.html` directly in a browser, or drop the whole folder onto GitHub
Pages or Tiiny.host as is.

## Pages

| File | Page |
| --- | --- |
| `index.html` | Home: mission, what we do, impact stats |
| `our-work.html` | Our Work: partner organization cards |
| `get-involved.html` | Get Involved: three steps to join, contact emails |
| `our-people.html` | Our People: leadership and members |
| `404.html` | "Page not found", shown by GitHub Pages for any missing address |

Shared assets:

```
assets/
  css/styles.css   Design system and all styles
  js/main.js       Mobile nav, scroll reveal, languages, photo sliders
  img/             Photos, the logo (tab.png) and the icons made from it
tools/
  shrink_photos.py Shrinks photos to the size the page shows them, strips GPS
  make_icons.py    Makes the tab / home-screen icons from assets/img/tab.png
.github/workflows/shrink-photos.yml  Runs both for every photo upload
manifest.webmanifest  Name and icons when someone adds the site to a home screen
robots.txt, sitemap.xml  For search engines (add new pages to sitemap.xml)
.nojekyll          Tells GitHub Pages to serve assets/ untouched
```

The nav and footer are repeated in each HTML file so the site works with no
build step and no JavaScript dependency for its structure.

## Design choices

Direction: **"Clear Civic."** Clean, light, and trustworthy.

- **Palette:** white and light blue-grey backgrounds with near-black navy
  text. Navy is the dominant dark (footer and impact band), blue is the
  primary accent (buttons, links, navigation), green is the secondary
  highlight (the impact numbers and hover states), and red is reserved for
  the language-separator dots, a small nod to the Chinese half of the work.
- **Type:** Newsreader (a clean, readable serif) for headings, paired with
  Public Sans (the US government's open civic typeface) for body. Noto Sans SC
  and Noto Serif SC are in the font stack so the 中文 in the tagline renders
  cleanly. Fonts load from Google Fonts.
- **Motif:** the `•` separator from the trilingual tagline recurs as a
  connective dot throughout the site.
- **Motion:** the hero settles in on load, sections fade up on scroll, and
  cards and links have tactile hover states. All motion is disabled under
  `prefers-reduced-motion`.
- **Accessibility:** semantic headings, alt text on every image, a skip link,
  visible focus states, strong color contrast, and labeled photo placeholders.

## Photo placeholders

Every spot for a photo is a clearly labeled box that shows the exact file name
it is waiting for. Drop a photo with that name into `assets/img/` and it
appears automatically, no code editing needed. Photos are shrunk automatically
after upload (see PHOTOS.md), so a page stays light: keep it that way, since a
single unshrunk phone photo is 4 to 8 MB. See **PHOTOS.md** for the step by
step guide and the full list of file names.

In a slider (`data-slider`), only the first photo's `<img>` uses `src`; the
others use `data-src` and `main.js` fetches each one just before it slides in.
Follow that pattern when you add slides (a slide with a plain `src` works too,
but every such photo downloads as soon as the page opens). Banner photos at
the top of a page have `fetchpriority="high"` so they load first.

## Languages (English / Español / 中文)

The pages are written in English in the HTML. Spanish and Chinese translations
live in the `I18N` object in `assets/js/main.js`, keyed by the English text. The
header switcher (EN / ES / 中) swaps the text live, sets the page's `lang`, and
remembers the choice. To fix a translation, find the English line there and edit
the text after it; any line without a translation simply stays in English.

## Credits

Made by students at Avenues NYC.

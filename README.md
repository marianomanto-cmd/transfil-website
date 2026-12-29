# Trans-Fil Website

Trilingual institutional site for **Trans-Fil S.R.L.** — industrial machinery, Córdoba, Argentina — plus its campaign landings. Production at <https://www.transfil.com.ar>.

| Page | ES | EN | PT |
|---|---|---|---|
| Home (single-page, 8 sections) | `/` | `/en/` | `/pt/` |
| Tube-forming filtration landing | `/conformado` | `/en/conformado` | `/pt/conformado` |

- Custom 404 at `/404` (auto-localises based on the path that triggered it; `noindex`)
- Locales, prefixes and per-page URLs all come from `src/i18n/routes.ts` — see [`docs/LANDINGS.md`](docs/LANDINGS.md)

## Stack

- **Astro 5** static output, with **React** islands hydrated per-component (`client:visible` / `client:load` / `client:idle`).
- **TypeScript** everywhere; `npm run check` runs `astro check`.
- All institutional copy in `src/i18n/content.ts` and all campaign-landing copy in `src/i18n/landings.ts` — single sources of truth, typed (`Content` / `LandingContent`).
- All URLs in `src/i18n/routes.ts` — locales, prefixes and the path of every page in every language. No component hardcodes a path.
- Design tokens + section styles in `src/styles/global.css`; scoped styles inside Astro components where they're self-contained (e.g. `ProcessSection.astro`).
- One typeface, **Archivo** (variable, SIL OFL), self-hosted: `src/fonts/archivo-latin.woff2` with weight 400–700 and width 100–125, declared once in `global.css`. Titles use `--display-stretch` (108 %). No monospace face, no all-caps labels, normal letter spacing. The file comes from the `@fontsource-variable/archivo` latin *standard* woff2, limited to those ranges with fontTools `instantiateVariableFont`. The wordmark in the header is an inline SVG, so it does not depend on the font. No request leaves the site for type.
- `@astrojs/sitemap` emits `sitemap-index.xml` + `sitemap-0.xml` with the three hreflangs per URL and per-build `lastmod`; `/sitemap.xml` 301s to the index.
- View Transitions via `<ClientRouter />` for ES ↔ EN ↔ PT swaps.
- Analytics: **Google Tag Manager** (`GTM-PV9STD3`) — GA4 (`G-Y6H3JFZNNM`) is configured inside the container. Every event goes through `window.tfTrack` (inline in `Base.astro`, before GTM), which adds `page` / `locale` to each `dataLayer` push, so the model is the same on every page and locale: `generate_lead` on a confirmed form send (with a `lead_id` that also goes into the sales email, and hashed `user_data`), `whatsapp_click` (once per click), `click_phone`, `email_click`, `contact_copy`, `cta_click`, `social_click`, `content_open` (FAQ, technologies, applications, industries), form (`form_start` / `form_error` / `form_abandon`), catalog, language, section and 3D-diagram events, `page_not_found` on the 404, and a `page_view` on every `astro:page-load` after the first (GA4 enhanced measurement already counts those). Each push clears the previous event's params so GTM's merged data model never leaks a stale value. UTMs and click IDs are kept in `localStorage` (`tf_attr`, 90 days, first + last touch) so they reach the sales email after navigating or on a later visit. Event catalog and GTM steps: [`docs/MEDICION.md`](docs/MEDICION.md).

## Local development

```sh
npm install
npm run dev      # http://localhost:4321
npm run build    # static output in dist/ (7 pages: 3 homes, 3 landings, /404)
npm run preview  # serve dist/ locally
npm run check    # astro type-check
npm run images   # regenerate the srcset copies in public/img + src/lib/responsive-images.json
```

Requires Node 18+.

## Deploy

`npm run build` produces a fully static `dist/` (~19 MB total — see _Performance_ for the breakdown). Targets that work out of the box:

- **Vercel / Netlify / Cloudflare Pages** — point at the repo, build command `npm run build`, output dir `dist`.
- **Any static host** — upload `dist/` over FTP / S3 / similar.

The canonical URL is hardcoded in `src/layouts/Base.astro` and `astro.config.mjs` as `https://www.transfil.com.ar`. Update both constants if the domain changes.

## Section map

The landing page has 8 numbered sections + one unnumbered side-story:

| #  | id              | Component                       | Notes                                                                |
|----|-----------------|---------------------------------|----------------------------------------------------------------------|
| 01 | `#top`          | `Hero.tsx`                      | Workshop video bg + display headline + 4 hero stats                  |
| 02 | `#tech`         | `TechSection.tsx`               | 4 tech groups × 4 bullets, bento on desktop / accordion on mobile    |
| 03 | `#applications` | `AplicacionesSection.astro`     | Diagnostic panel + dirty→filter→clean figure + A01–A04 machine diagrams |
| –  | `#process`      | `ProcessSection.astro`          | 5 step cards over darkened workshop bg (unnumbered side-story)       |
| 04 | `#catalogs`     | `CatalogsSection.tsx`           | 3 PDF covers + in-page viewer modal                                  |
| 05 | `#services`     | `ServicesSection.astro`         | 4 services as a "stepper" grid of icon cards (S01–S04)               |
| 06 | `#industries`   | `IndustriesSection.tsx`         | Dotted coverage map + 3 client marquees + 14-countries watermark               |
| 07 | `#history`      | `HistorySection.astro`          | 5 milestones on vertical timeline                                    |
| 08 | `#contact`      | `ContactSection.tsx`            | Form + side panel + abstract SVG locator                             |

## Project layout

```
src/
  i18n/
    routes.ts            locales, prefixes and every page's URL per language
    content.ts           all institutional copy in ES/EN/PT, typed
    landings.ts          campaign-landing copy (LANDINGS.conformado.*), typed
  layouts/
    Base.astro           <head>, SEO meta, JSON-LD, GTM, skip-link, sr-only FAQ
    LandingLayout.astro  the campaign-landing shape, reused by every landing
  components/
    Hero.tsx                  workshop video bg + display headline + stats
    TechSection.tsx           bento grid of 4 tech groups × 4 bullets
    AplicacionesSection.astro diagnostic panel + A01–A04 cards + metrics + CTA
    FlowDiagram.astro         dirty fluid → filtration cassette → stable flow
    MachineDiagram.astro      the four A01–A04 process microdiagrams
    CentralTour.astro         rendered video walkthrough of the filtration station, by chapter
    PlantDiagram.astro        machine diagram of the whole plant: rendered layers + live labels
    ProcessSection.astro      5 step cards over darkened workshop bg
    CatalogsSection.tsx       3 PDF covers + in-page viewer modal
    ServicesSection.astro     4 services as icon stepper (S01–S04)
    IndustriesSection.tsx     dotted coverage map + 3 client marquees + watermark
    HistorySection.astro      5 milestones on vertical timeline
    ContactSection.tsx        form + side panel + SVG locator
    Footer.astro              brand mark + per-tech and per-service deep-links + landing link
    Header.tsx                sticky header w/ scroll-progress + scroll-spy + burger
    Section.astro             helper layout for plain-content sections
    Media.tsx                 <img>/<video> wrapper with corner brackets
    CoverageRadar.tsx         dotted (halftone) coverage map in IndustriesSection
    coverage-dots.ts          pre-computed halftone dot positions for the map
    BackToTop.tsx             FAB
    WhatsAppFAB.tsx           FAB
  pages/
    index.astro          ES home
    en/index.astro       EN home
    pt/index.astro       PT home
    conformado.astro     ES tube-forming landing
    en/conformado.astro  EN tube-forming landing
    pt/conformado.astro  PT tube-forming landing
    mecanizado.astro     ES machining landing (chip conveying + coolant filtration)
    en/machining.astro   EN machining landing
    pt/usinagem.astro    PT machining landing
    api/contact.ts       Resend endpoint (prerender=false → serverless)
    404.astro            custom 404 (path-aware locale, noindex)
  lib/
    cx.ts                className helper
    hooks.ts             useReveal / useScrollY / useCountUp
    anchor.ts            goToAnchor: scroll to an in-page anchor AND move focus there
    img.ts               srcSet(): srcset string for an image, from the manifest below
    responsive-images.json  generated by `npm run images` — widths available per image
    plant-diagram.json      generated by tools/plant-diagram — flow paths, arrows, anchors
scripts/
  responsive-images.mjs  writes name-480/-800/-1200.webp copies + the manifest (sharp)
  styles/global.css      design tokens + section styles
public/
  favicon-16/32/48.png   favicons, generated from the brand logo
  apple-touch-icon.png   180×180 for iOS homescreen
  favicon-192/512.png    larger icons (PWA / manifest, social)
  site.webmanifest       icons + theme-color (display: browser → not installable)
  robots.txt             allow-all, points at /sitemap-index.xml
  llms.txt               short site summary for AI agents (llmstxt.org)
  llms-full.txt          full ES/EN fact dump + landings, for AI agents
  img/                   logo-mark.png, bullet thumbnails, catalog covers, service photos, og-image.jpg
  images/                process section background
  video/                 hero loop + autoplay clips referenced by Tech bullets
  catalogs/              the 9 catalog PDFs (3 per language: ES, EN, PT)
docs/
  LANDINGS.md            locales + the landing pattern + roadmap + recipe
  contacto-email.md      Resend setup, DNS records, RESEND_API_KEY
design_handoff/          original handoff (kept for reference)
```

## Trilingual content (ES / EN / PT)

Three locales: `es` (default, no prefix, `es-AR`), `en` (`/en/`, `en-US`) and `pt` (`/pt/`, `pt-BR` — Brazilian Portuguese, industrial register).

Every user-facing string lives in `src/i18n/content.ts`. The `Content` type defines what each section needs; `CONTENT.es`, `CONTENT.en` and `CONTENT.pt` provide the values, so TypeScript flags any locale missing a field. Pages just thread `CONTENT[lang]` into the section components.

Chrome labels that used to be inline `lang === 'es' ? … : …` ternaries inside components (skip-link, `SÍNTOMA` / `SOLUCIÓN` / `BENEFICIO`, `Descargar` / `Cerrar`, `COBERTURA`, `Países alcanzados`, the About/FAQ headings) now live in `content.ui`. That's what keeps a new locale from silently shipping Spanish fragments — **don't reintroduce a locale ternary in a component**.

`src/i18n/routes.ts` owns the URL layer: `LOCALES`, `LOCALE_META` (html lang / og:locale / hreflang / prefix / schema language) and `PAGE_PATHS` (`home` and `conformado` × 3 locales). The language switcher, the hreflang block, canonicals, the logo link, the footer deep-links and the sitemap all read from it.

All three catalogs exist in ES, EN and PT. `catalogs.note` (optional) renders a caveat under the section subtitle.

To change wording, image paths, country lists, milestones, contact info or FAQ entries, edit `content.ts` only. Adding a locale is documented step by step in [`docs/LANDINGS.md`](docs/LANDINGS.md).

## Campaign landings

`/conformado` (+ `/en/` and `/pt/`) is the first **application** landing: coolant filtration for tube-forming lines. Google Ads and LinkedIn point here, never at the home.

- Copy: `src/i18n/landings.ts` (`LANDINGS.conformado.{es,en,pt}`, typed `LandingContent`).
- Layout: `src/layouts/LandingLayout.astro` — symptom → system → why us → proof → form/WhatsApp → FAQ → closing. Reuses the `tf-*` classes and tokens; no new visual language.
- Masthead: a muted 16s loop of the coolant shot (`/video/hero-coolant.mp4`, 812 KB), built from the full 8s UHD master the home hero comes from, played forward then reversed so the loop closes exactly without discarding a frame (the take is a slow push-in, so a plain loop snaps back). The poster is the LCP (preloaded via `Base.astro`'s `preloadImage`) and matches the loop's first frame; the video source is attached on idle and skipped entirely under `prefers-reduced-motion`. Recipe in [`docs/LANDINGS.md`](docs/LANDINGS.md).
- Pages: `src/pages/conformado.astro`, `src/pages/en/conformado.astro`, `src/pages/pt/conformado.astro` — six lines each.
- Own SEO: canonical, reciprocal hreflang, page-specific OG, and `WebPage` + `Service` + `FAQPage` + `BreadcrumbList` JSON-LD. The home's FAQ is *not* emitted here.
- Deep-linked from the home: the `A01` card carries `link: { page: 'conformado', … }`, which renders both the card's "Ver solución" button and the footer link.
- Section `02 — El sistema` opens with `CentralTour.astro` (the rendered walkthrough of the station), then the four `F01–F04` cards, and closes with `PlantDiagram.astro` (both below).
- 301s from the legacy campaign URLs (`/filtracion-conformado-tubos`, `/filtracao-conformacao-tubos`) in `astro.config.mjs`.

The full pattern, the roadmap (`/lavado`, `/transporte`, `/hornos` — not implemented) and the step-by-step recipe for a new landing are in [`docs/LANDINGS.md`](docs/LANDINGS.md).

## Filtration station walkthrough (`CentralTour.astro`)

Opens section `02 — El sistema` on `/conformado`: a rendered video tour of the whole station — contaminated-coolant inlet, damper hopper over the magnetic drum, waste bin, belt filter with its media roll, clean-coolant tank, skimmer, level sensor, pump, plate heat exchanger, bag filters, PLC panel and the low- and high-pressure outlets. It replaced the fixed-view interactive viewer (`CentralDiagram3D.astro` + `central3d.js`, removed): a sales page reads better as a guided tour than as a model the visitor has to figure out.

- **Six chapters, 1 min 21 s:** the complete station, F01 magnetic separation, F02 belt filter (with the level rising and the media advancing on its own), F03 skimmer, F04 pumping/temperature/final polishing, and the two outlets. The camera flies to each stage, the housing of that stage turns transparent, labels with leader lines name the equipment, a PLC status panel highlights what is working, and arrows run along the pipes in the colour of the fluid's state (contaminated → ferrous fines removed → clean).
- **One MP4 per locale** (`/video/recorrido-central-{es,en,pt}.mp4`, poster `/img/recorrido-central-{lang}.webp`): every label is burned into the picture. Copy, chapter times and the alt text live in `landings.ts` → `centralTour`.
- **Loads nothing until asked:** `preload="none"` and a poster. Native controls, plus a chapter rail under the video that seeks and plays (it waits for `loadedmetadata` first, since with `preload="none"` there is no duration yet). `aria-current="step"` follows playback.
- **Measurement:** `diagram_interaction` with `diagram: 'central'` and `item` = `play`, the chapter code (`F01`…) or `inicio`, `50%` and `complete` — once each per page.
- **Source:** `tools/central-tour/` — the station modelled in Blender (through the `bpy` Python package) from photos of real Trans-Fil stations, the timeline, and the labels, which are added after rendering. Changing only the copy does not need a new render; see its README.

## Machine diagram (`PlantDiagram.astro`)

Closes section `02 — El sistema` on `/conformado`: a whole tube-forming operation and **how it connects to the station**. It is the web version of page 4 of the published filtration catalogue, which is the reference for equipment, connections and names in the three languages: returns from every station → transfer tank → attenuator → station; low pressure → stations of the line; double-filtered high pressure → the impeder, at the weld; cooling water between the tower and the plate heat exchanger. The protective applicator takes no coolant.

- **Rendered layers, live text.** One render of the equipment plus one transparent render per circuit (already cut by whatever stands in front of it), an SVG with the moving flow and the arrowheads, and the labels in HTML. No 3D library reaches the browser: it replaced a three.js viewer (`SystemDiagram3D.astro`, `plant3d.js`, `/vendor/three`, removed) that stayed blank without WebGL.
- **Two framings.** `ancho` above 860px, `alto` for phones: tighter, with thicker pipes, and numbers on the equipment that are spelled out in the list below. Images are `loading="lazy"`; only the framing on screen is downloaded.
- **The legend is the control**: hover previews a circuit, click pins it, click again releases. Real `<button>`s with `aria-pressed`; each click sends `diagram_interaction` with `diagram: 'maquinas'`.
- **Motion** runs only with the diagram in view and is dropped under `prefers-reduced-motion`; the arrowheads still give the direction.
- **Source:** `tools/plant-diagram/` (Blender through the `bpy` Python package). See its README to re-render. Same station model as the 3D walkthrough.

## Tech section: bento on desktop, accordion on mobile

`TechSection.tsx` renders two parallel structures — desktop uses an asymmetric bento grid (one row per tech: a 6×2 hero, two 3×1 small tiles, one 6-col auto-height banner). Hover on the small tiles slides up the description; touch tablets see the descriptions permanently (via `@media (hover: none)`).

Below 640px CSS hides the bento and reveals an accordion: each tech collapses to a preview row showing either its default cover or the user-selected bullet, with a tap-to-expand body that lists the four bullets as stacked cards.

Videos in the tech tiles are IntersectionObserver-gated — only the tile actively in viewport (≥50% visible after a 10% rootMargin inset) plays. Pauses on unmount too.

State (active tech / selected bullet per tech) is managed in React and persists across viewport resizes.

## Applications section (A01–A04)

`AplicacionesSection.astro` is the commercial-educational block sitting between Tech and Catalogs. It reads as one narrative — *problem → diagnosis → contamination → filtration → stable flow → applications* — built from six stacked sub-blocks:

0. **Kicker rail** — `FILTRACIÓN · RECUPERACIÓN · VIDA ÚTIL` under the section head (from `applications.kicker`, localized).
1. **Diagnostic panel** — instrument housing (blueprint grid, corner ticks, localized blue glow) around the 6 symptoms as indexed rows `01`–`06` in a 2-col grid (1-col on mobile). On entry a blue scan sweeps the panel once, the divider draws, the rows stagger in, and the two demonstration rows light up: accent bar, lit bed, filled box and a tick that draws itself. The `UMBRAL` readout is a bordered block with a six-segment gauge (two lit) next to `02 / 06`. That count is the threshold the closing line states ("two or more"), *not* a claim about the reader's plant — the framing, the label and the gauge are all deliberate about that.
2. **Flow figure** (`FlowDiagram.astro`) — contaminated fluid (blue + industrial brown, scattered heights) → an isometric filtration cassette → recovered fluid (blue only, collapsed onto the centreline). Inside the cassette blue passes through three stages while brown is caught at the plates and settles into the bed. Pure HTML/CSS/SVG: no WebGL, no canvas, no per-particle JS. Each rail particle is a full-width track element whose single `translateX(100%)` keyframe resolves against the rail width, with a negative `animation-delay` that spreads the particles at t=0 *and* doubles as the static position under reduced motion.
3. **Four application cards** (`A01–A04`) in a 2×2 grid — each carries `SÍNTOMA`, `SOLUCIÓN`, `BENEFICIO` and its own process microdiagram (`MachineDiagram.astro`: rolls + tube, lathe + chips, wheel + coolant, tunnel + spray). The four share one visual language (graphite structure, grey technical lines, blue for flow, brown for contamination, same viewBox / stroke weights / blueprint grid). The `BENEFICIO` block gets a left accent border, a deep blue bed and one light sweep on entry. A card with a `link` in `content.ts` (today only `A01` → `/conformado`) also renders a "Ver solución" button, in all three locales.
4. **Custom-design editorial block** — branded TRANS-FIL conveyor photo as a heavily-shadowed backdrop on the right 65%; on mobile it covers the whole block at lower opacity behind a near-solid overlay.
5. **Metrics strip** — 5 numeric callouts with an italic caveat.
6. **Closing CTA banner** — single primary button pointing at `#contact`.

**Layout rule for the diagrams:** the microdiagram always gets its own grid cell — its own column beside the text at ≥1360px, its own full-width row directly under the title below that. It is never absolutely positioned over the copy, at any width.

**Motion orchestration:** one inline `<script>` on `astro:page-load`, no framework, no animation library.
- `is-active` fires the one-shot entry sequences (panel scan, flow assembly, per-card cascade `rule → code → title → symptom → solution → benefit`). Added once per block, never removed.
- `is-idle` pauses **every** mechanical loop while a figure is off screen; scrolled away, the section runs zero animations.
- The cursor light over the card grid (`--mx` / `--my` on `.tf-apps-grid`, rAF-throttled `pointermove`) only binds on fine pointers when the visitor hasn't asked for reduced motion.
- The safety net that reveals a block whose observer never reported is deliberately limited to what is already on screen — revealing the whole section on a timer would burn every entry sequence before the visitor scrolled down to it.

**CSS location:** the section's ~600 lines live in the components themselves (Astro-scoped), not `global.css`, so the campaign landings — which never render it — don't download them. The shared blocks below it (custom / metrics / CTA) keep their rules in `global.css`.

**Mobile behaviour:** the four `A0X` cards are collapsed by default at ≤640px. The head, title and the machine diagram stay visible (so a collapsed card still has a visual identity); only the three text blocks toggle, via a `.tf-app-collapse` region wired with `role="button"` / `aria-expanded` / `aria-controls` on the head. The diagram viewport is capped at 150px tall on phones, the flow figure stacks to one column with the chevrons turned downward, and the particle count per rail drops.

All four cards' text content stays in the server-rendered HTML, so the FAQ-adjacent keyword density is unaffected by the collapse.

## Catalog cards

`CatalogsSection.tsx` shows three downloadable PDFs as portrait covers on desktop (3-col grid, drops to 2-col at 1080px). Below 640px the cards flip to compact horizontal rows (88px cover thumb + title + 2-line desc + small CTA) so the section stays scrollable on phones.

Clicking a card opens an in-page PDF viewer (`CatalogViewer` — `iframe` with `#toolbar=1&view=FitH`). It is a native `<dialog>` opened with `showModal()`: the rest of the page is inert, focus starts on the close button and returns to the card that opened it; Esc and a click on the backdrop close it.

Where an iframe'd PDF doesn't work, the card opens the file in a new tab instead: when `navigator.pdfViewerEnabled === false` (Chrome on Android draws an empty box) and on any viewport ≤640px, where the browser's own viewer beats a phone-width frame.

The 9 PDFs (3 per language) live under `public/catalogs/`. They are the December 2026 edition, exported at their final size: general ~4 MB, filtration ~3 MB, washing ~2 MB.

## Services section

`ServicesSection.astro` is the S01–S04 stepper. Four cards in a 4×1 grid on desktop, 2×2 from 1080px, single column ≤640px (with a 2px accent left border replacing the hover-only rule). Each card has:

- the mono `S0X` code,
- an abstract line-art icon (wrench / loop / calendar+check / set-square+compass) — inline SVG paths,
- the title and one-line description,
- a 2px accent rule that slides in on hover and a small icon nudge.

Deep-link anchors (`#service-s01..s04`, used by the footer) and the `scroll-margin-top` offset are preserved.

## Contact form

`ContactSection.tsx#submit` validates locally, then `fetch`-POSTs the fields as JSON to `/api/contact` (`src/pages/api/contact.ts`, `prerender = false` → a Vercel serverless function) which sends the email via **Resend** to `ventas@transfil.com.ar` (`from: web@transfil.com.ar`, `replyTo` = the visitor). A hidden `website` honeypot plus server-side validation guard it; the form adds a "Línea de interés" select, sending/success/error states, and pushes a `generate_lead` dataLayer event on a confirmed send. Setup, DNS records and the `RESEND_API_KEY` env var are documented in `docs/contacto-email.md`.

On a campaign landing the same component takes `page`, `defaultLinea`, `lineType`, `heading`, `success`, `waPrompt` and `waMessage` props: it pre-selects the line of interest, adds a "tipo de línea" select, captures the URL's UTMs, swaps the inline toast for a success panel with a WhatsApp button, and pushes `generate_lead` with `page` / `locale` / `lead_type`. The endpoint then tags the subject `[Conformado][es] Consulta web — {empresa}` and appends *Tipo de línea*, *Origen* and the UTM rows. **Without `page` — i.e. from the home — the subject is what it always was**; every email (home or landing) now also carries the attribution rows (`landing_page`, stored UTMs / click IDs, *Primer contacto*) and the *ID de lead* that matches the `generate_lead` event. There is one mailer; don't add another.

Every React island takes narrow props rather than the whole `Content`: `Header` (`nav` + `langSwitch`), `ContactSection` (`contact` + `lang` + `whatsappMessage` + `workshopActive`), `Hero` (`hero` + `chips` + `workshopActive`), `TechSection` (`capabilities` + `tech`), `CatalogsSection` (`catalogs` + two `ui` labels) and `IndustriesSection` (`industries` + `lang` + two `ui` labels). An island serialises its props into the page's HTML, and the full dictionary is ~32 KB per island: four islands on the home used to carry 130 KB of the 320 KB document (63 KB → 33 KB gzipped once fixed). Keep it that way.

The form is accessibility-correct: `role=alert` on field errors, `aria-required` + `aria-invalid` + `aria-describedby` on each required input, `role=status` + `aria-live="polite"` on the success toast (with a `:empty` CSS rule so it doesn't reserve flex gap when idle), on-blur validation per field, focus-first-invalid on submit.

## SEO

- **Canonical**: every page emits a self-referential `<link rel="canonical">`.
- **hreflang**: `es`, `en`, `pt` (language only: each version serves every country that speaks it) and `x-default` (→ ES), reciprocal across pages and sitemap, generated from `altLang` in `src/i18n/routes.ts`. The language switcher keeps the regional tag (`es-AR`…).
- **Titles and descriptions**: what the page offers first, brand last; titles ≤ 67 characters, descriptions ≤ 160. No `keywords`.
- **OG / Twitter**: home `/img/og-image.jpg` (1200×630); each landing shares a photo of its own equipment (`SHARE` in `LandingLayout.astro`).
- **JSON-LD** in `Base.astro`, on every page: `WebSite`; `Organization` + `LocalBusiness` (one identity, one `@id`: address, coordinates of the plant −31.4420, −64.2520, phone, email, LinkedIn, 14 countries, the four lines as offers); one `Service` per S01–S04. Landings add `WebPage`, `Service`, `BreadcrumbList`, `FAQPage` and, on `/conformado`, `VideoObject` (update `uploadDate` and `duration` in `LandingLayout.astro` when the video changes).
- **FAQPage only where the questions are visible** (`faqVisible`). Google's structured-data guidelines forbid marking up content the visitor can't see. FAQ rich results no longer exist (May 2026); the markup only describes the page.
- **Visible FAQ on every page** (`FaqSection.astro`): six questions on the homes (`content.faq`), each landing's own (`landings.ts`). No visually-hidden copy for crawlers: Google treats text only machines can see as spam.
- **404**: `noindex` via a `noindex` prop on `<Base>`.
- **Sitemap** (`astro.config.mjs`): 9 pages with their three languages + `x-default`, plus the 9 catalog PDFs, which no link reaches (they open from a button). `lastmod` comes from `UPDATED`, by hand: change the date when a page's content changes, not on every build, because Google ignores dates that aren't true. A new landing goes in `PAGES` and `UPDATED` too.
- **robots.txt**: allow-all, AI crawlers included (GPTBot, OAI-SearchBot, ClaudeBot, Claude-SearchBot, PerplexityBot, Google-Extended), + the sitemap. `/sitemap.xml` 301s to the index.
- **Redirects**: declared in `astro.config.mjs` and emitted by the Vercel adapter as real 301s in `.vercel/output/config.json` (no meta-refresh HTML).
- **Deep links from footer**: each tech and service in the footer links to its own anchor (`#tech-conveyors`, `#service-s01`, …); the targets carry `scroll-margin-top: calc(var(--header-h) + 24px)` so the sticky header doesn't cover them.
- **Image alt + dims**: tech tile photos, video labels and catalog covers carry descriptive `alt` / `aria-label` text, plus `width`/`height` attributes where the source is known (anti-CLS).

## AI / LLM discoverability

- `/llms.txt` — short site summary per the llmstxt.org proposal (product lines, services, contact).
- `/llms-full.txt` — the full fact dump (all four product lines with bullets, the four production applications A01–A04 as symptom → installation → benefit, services, industries, countries, history, contact, catalog file paths). Source of truth for AI agents fetching the site outside the rendered HTML.
- Both side-files are hand-maintained: when `applications.cards` or the product-line copy changes in `src/i18n/content.ts`, update them in the same commit — nothing generates them.
- Google Search ignores these files and OpenAI, Anthropic and Perplexity don't document using them: they are a courtesy, not a ranking lever. What counts is the text in the page's HTML.

## Performance

`dist/` is ~19 MB total: 11 MB catalog PDFs + 4.6 MB video + 2.3 MB images + the rest (HTML/CSS/JS/fonts).

- **Lean HTML**: islands get only the slice of `Content` they render (see _Contact form_) — the home document is ~200 KB raw / 33 KB gzipped.
- **Fonts**: a single self-hosted variable woff2 (65 KB) for every text, preloaded from `Base.astro` — no render-blocking third-party stylesheet and no extra DNS/TLS.
- **Responsive images**: content photos (tech tiles, services, catalog covers, landing stages, the applications backdrop, the logo) carry `srcset` + `sizes`. `npm run images` (`scripts/responsive-images.mjs`) writes 480/800/1200px WebP copies next to each original (240/480 for catalog covers, 96 for the logo) and the manifest `src/lib/responsive-images.json` that `srcSet()` reads; the original stays the widest candidate. Phones get the 480 copy of a tile that used to ship at 1800px; the 59 KB logo PNG becomes a 3 KB WebP. After adding or replacing one of those images, run it and commit both the copies and the manifest. Video posters have no `srcset` (`<video poster>` can't take one).

- **LCP**: hero video uses `preload="none"` + `src` set in JS via `requestIdleCallback` so the poster image (`/img/hero-poster.webp`) becomes the LCP element instead of competing with the multi-MB video fetch. Mobile/desktop split moved out of `<source media>` (Safari/Firefox don't honour it reliably) into a JS `matchMedia('(max-width: 768px)')` pick.
- **No hero video when it won't be seen**: under `prefers-reduced-motion` (CSS shows the poster instead) or with Save-Data on, the loop's `src` is never set, so nothing is downloaded.
- **Hero video pause on scroll**: an IntersectionObserver pauses the hero video when the section is off-screen so the GPU isn't decoding a 1.2 MB H.264 loop while the user reads further down. Resumes when the section comes back.
- **Below-the-fold media**: bullet thumbnails are `loading="lazy"` + `decoding="async"`. Tech-section videos are IO-gated (only the tile actively in viewport — ≥50% visible after a 10% rootMargin inset — plays).
- **Counter SSR**: `useCountUp` renders the final value in HTML; client rewinds + animates on intersect. JS-off readers don't see "0 años de operación". Patterns like `24/7` short-circuit so the literal text renders.
- **View Transitions**: `<ClientRouter />` keeps the document alive across ES ↔ EN swaps.
- **Applications CSS is component-scoped**: the section's ~600 lines live in `AplicacionesSection.astro` / `FlowDiagram.astro` / `MachineDiagram.astro` rather than `global.css`, so the campaign landings — which never render it — stop downloading them (`global.css` −4 KB, and the landing bundle no longer carries the flow/diagram rules at all).
- **Nothing animates off-screen**: an IntersectionObserver puts `is-idle` on the flow figure and each machine diagram when it leaves the viewport, which pauses every loop. Measured: 97 running animations with the section in view, 0 once it scrolls away. The pause rules need `!important` because the entry rules re-declare the `animation` shorthand, which resets `animation-play-state`.
- **Assets re-encoded** (see commits `eda68b8`, `5cb3ba0`, `a2f682a`):
  - **Videos** — total cut from 12 MB → 4.6 MB. `t02-magnetic-separator` trimmed 18s → 10s loop at CRF 31 (2.9 MB → 1.4 MB); `t04-laser-cutting` / `t04-plasma-cutting` downscaled to 540p + 25 fps + CRF 33 (744/625 KB → 375/311 KB); hero-desktop downscaled 1080p → 720p (2.7 MB → 1.2 MB). All videos run `-c:v libx264 -preset slower -an -movflags +faststart`.
  - **Images** — 18 largest webp files re-encoded at `cwebp -q 78 -m 6`; total -19% on those, no perceptible loss after the heavy shadowing/darkening overlays the site applies.
  - **PDFs** — all 6 recompressed with `gs -dPDFSETTINGS=/ebook -dDetectDuplicateImages=true`; 29 MB → 10.6 MB (-65%) with page counts preserved.
  - **Cleanup** — dropped an orphaned 958 KB `hf-welder.png` and a stray 800 KB `node_modules/` cache directory that was being shipped via `public/img/`.

## Accessibility

- Skip-to-content link (`Saltar al contenido` / `Skip to content`) at the top of `<body>`. In-page anchors (skip-link, header nav, hero CTAs, footer deep links) go through `goToAnchor()` (`src/lib/anchor.ts`), which moves **focus** to the target along with the scroll — otherwise the next Tab jumps back to the top — and scrolls instantly under reduced motion. Targets get `tabindex="-1"` and no focus ring (they're sections, not controls).
- `:focus-visible` outline in `--accent`, offset 3px (offset −2px on solid buttons, +4px on text links). Primary buttons get a light ring outside the edge instead: an accent ring on an accent fill is invisible.
- **Contrast (WCAG AA)**, verified with axe at 1440 and 390px on the home and the landing (0 violations):
  - Primary buttons and the skip-link sit on `--accent-fill` (`#2b6cf0`, white text 4.7:1; hover `--accent-fill-hover`, 6.1:1). `--accent` itself stays the brand blue for keylines and text on dark, where it passes.
  - `--fg-4`, the dimmest text tone, is `#827f78` (4.8:1 on `--bg`, 4.55:1 on `--bg-2`). The old `#4d4a45` (2.2:1) survives as `--fg-dim`, for decoration only (leader lines, dots) — never for text.
  - Text on the WhatsApp green and on the catalog colours (hover) is graphite, not white (white on `#25d366` is 2:1).
  - Client names in the marquee are large text at 80% opacity (≥3:1).
- **Catalog viewer** is a native modal `<dialog>` (see _Catalog cards_): inert background, focus in, focus back to the card on close.
- **Client marquee** has a real Pause / Play button (`industries.pause` / `.play`) — hover alone left touch and keyboard users with no way to stop it (WCAG 2.2.2). The duplicated copy that makes the loop seamless is `aria-hidden`, so screen readers read each name once.
- History milestones are `<h3>` under the section's `<h2>` (they were `<h4>`, a skipped level).
- `prefers-reduced-motion` respected globally:
  - hero parallax disabled when `(prefers-reduced-motion: reduce)` matches (gated on top of viewport + pointer checks; listens to `change` events on both media queries),
  - magnetic CTA effect skipped entirely,
  - process reveal, tech transitions, scroll-behavior, marquee tilt, accordion chevron, applications chevron all neutered,
  - the client marquee stops and wraps into a static list of names (duplicate copy and Pause button hidden); the coverage map drops its travelling pulses and HQ rings and draws its arcs from the start,
  - the home hero never loads its video (the poster stands in),
  - the machine diagram drops its moving flow; the arrowheads still give the direction,
  - the 3D filtration station stops its flow and its rotating parts, and the camera snaps to each stage instead of flying there; the cutaway, the focus frame and the arrowheads carry what the motion carried,
  - the whole applications section holds its final frame: no scan, no rotations, no particle loops, no cursor light. The flow figure swaps its moving particles for a parked set (`.tf-fl-still`) so the dirty → filtered → clean story still reads as a static drawing. Verified at 0 running animations.
- `font-variant-numeric: tabular-nums + slashed-zero` on stats, years, codes, coords.
- `data-active` scroll-spy on nav links via `IntersectionObserver` (includes the new `#applications` id).
- **Header burger**: 44×44, `type="button"`, `aria-expanded`, `aria-controls` wired to `id="tf-mobile-nav"`. The mobile drawer itself is a focus-trapped `role="dialog"` / `aria-modal="true"` region — Escape closes and returns focus to the burger; body scroll is locked while open.
- 44px minimum tap targets across all primary tappables (burger, language switcher, CTA button, FAB, catalog viewer buttons, app collapse toggles); `touch-action: manipulation` to drop the 300ms tap delay.
- `safe-area-inset` padding on the fixed header padding and the WhatsApp FAB so they clear the iPhone notch and home indicator.
- Mobile grain overlay (`body::before`) skipped at ≤640px to save paint cost.
- **Interaction hints match the device.** Promising a gesture the device doesn't have is worse than saying nothing, so each viewer ships two hint strings per locale and shows the pointer one or the touch one via `@media (hover: none)`.

## Open follow-ups

1. **Applications section vs. the V7 prototype** — the rebuild was specified by a written handoff that referenced a prototype file (`transfil-applications-animation-v7.html`) which was not in the repo and could not be found anywhere in the working environment. Composition, motion and the diagrams were built from the written spec plus the site's own tokens, so they match the description rather than the prototype frame-for-frame. If that file turns up, diff it against the section before making further changes.
2. **Landing OG image** — `/conformado` shares `/img/t03-fluids-cover.webp` (1800×900, real filtration hardware, correct `alt`). A purpose-built 1200×630 JPG with campaign framing would be better; the repo has no image tooling, so it needs to come from design. Swap it in the `ogImage` prop in `src/layouts/LandingLayout.astro`.
3. **og-image per locale** — the site-wide `og-image.jpg` works for all three; could add locale-specific overlay text.
4. **Contact form ops** — live via the Resend endpoint (`/api/contact`); to actually send, set `RESEND_API_KEY` in Vercel and publish the GTM container. The landing subject tag (`[Conformado][es] …`) and the UTM rows are worth verifying with one real send after deploy. See `docs/contacto-email.md`.
5. **GTM configuration** — the site pushes one event model on every page and locale (see `docs/MEDICION.md`: `generate_lead` with hashed `user_data`, `whatsapp_click` site-wide, `click_phone`, `email_click`, `cta_click`, form, catalog, language, section and 3D events). The GTM side ships as `docs/gtm/transfil-medicion.json`, built for the existing container: it reuses `CONST - GA4 ID` and `DLV - linea`, adds Google Ads (conversion linker + three conversions) and GA4 tags for the new events, and leaves the three existing GA4 tags (Lead / WhatsApp / Teléfono) to be switched to the dataLayer events by hand — steps in `docs/MEDICION.md` §3. The form also recovers UTMs / click IDs from `tf_attr` and cookies when the URL no longer has them (§8). The v2 events (404, content, social, copy, abandon) ship as `docs/gtm/transfil-medicion-v2.json` (§3, *Medición v2*). The legacy `click_whatsapp` dataLayer push is gone; GA4 still names the WhatsApp event `click_whatsapp`.
6. **PT catalogs** — `/pt/` serves the English PDFs with a caveat under the subtitle. Replace with Portuguese editions when they exist (`catalogs.items[].file` + `.img`, and drop `catalogs.note`).
7. **EN / PT copy review** — the Spanish copy was reviewed against SEO targets; the English and Brazilian-Portuguese versions are professional translations the client should review before those locales are promoted.
8. **Final imagery review** — bullet photos and service photos are an evolving mix of real shots and AI renders. Replace anything still looking placeholder-y when better assets arrive. All paths live in `src/i18n/content.ts`.
9. **Tech section hero per-tech cover** — currently the bento's "hero" tile shows the first bullet's image, not the tech's `t.img` cover. The cover photos exist in `content.tech[i].img` but are unused in the current layout. Decide whether to surface them somewhere (e.g., on a future overview state) or remove from the schema.
10. **Hero LCP further** — the lazy video helps but a dedicated `<link rel="preload" as="image" href="/img/hero-poster.webp" fetchpriority="high">` would shave more time off the first paint.

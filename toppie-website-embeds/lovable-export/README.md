# Toppie — Webflow export (staging only)

Generated from the reviewed Lovable draft by `build.py`. **Do not hand-edit** `embeds/`, `harness/site/`, `assets/`,
`assets.json` or `manifest.json`; change the Lovable source, then run:

```
python3 webflow-export/build.py                 # dev server must be running on :8080
python3 webflow-export/harness/test_harness.py  # Webflow-style assembly vs Lovable app
```

> **Blocker:** `/legal` is a pending-document shell. Daniela's starter T&C have not been received; no terms are drafted.
> Every page carries `noindex, nofollow`. Nothing goes to production until the legal copy arrives and Regina approves.

## Routes (Webflow uses flat legal slugs)

| Page key  | Lovable route | Webflow page slug | html lang |
|-----------|---------------|-------------------|-----------|
| en-home   | `/`           | Home (`/`)        | en        |
| es-home   | `/es`         | `es`              | es-419    |
| pt-home   | `/pt`         | `pt`              | pt-BR     |
| en-legal  | `/legal`      | `legal`           | en        |
| es-legal  | `/es/legal`   | `legal-es`        | es-419    |
| pt-legal  | `/pt/legal`   | `legal-pt`        | pt-BR     |

Webflow cannot make `/es` both a page and a folder, so the export rewrites `/es/legal` → `/legal-es` and
`/pt/legal` → `/legal-pt` in every link (nav, language switch, footer). Home URLs stay `/`, `/es`, `/pt`.
Add 301 redirects in Webflow hosting: `/brands` and `/brands/(.*)` → `/#access`, and optionally `/es/legal` → `/legal-es`,
`/pt/legal` → `/legal-pt`. There is no sign-up, lead or discovery page; `/signup`-style routes simply 404.

## Assembly per page (5 elements, placed directly in the page Body, in this order)

1. HTML Embed ← `embeds/00-site-css-01.html`
2. HTML Embed ← `embeds/00-site-css-02.html`
3. HTML Embed ← `embeds/<page-key>.html` (one complete, balanced embed with the whole page: nav, sections, footer)
4. HTML Embed ← `embeds/99-site-js.html`
5. Page settings → Custom code → Head ← `head_code` from `manifest.json` (noindex meta, `html lang` set before
   interaction, hreflang links, font preconnects). Title/description: `title`/`description` in `manifest.json`.

Each embed is valid on its own: no tag opens in one embed and closes in another (the builder asserts this).
Because the whole page lives inside one `.toppie-site` root, the sticky header's containing block is the full page,
so it never gets confined by a short Webflow parent. The CSS/JS embeds may also go in site-wide custom code.
`harness/site/` is that exact assembly — each embed inside its own `<div class="w-embed">`, plus a copy of Webflow's
base CSS (`harness/webflow-sim.css`) — served with flat routes.

## CSS scoping
All Tailwind output is flattened out of `@layer` (Webflow's unlayered CSS would otherwise win) and prefixed with
`.toppie-site`; `:root`/`html`/`body` rules map to `.toppie-site` itself. Nothing styles elements outside the root.
Global by nature: `@keyframes`, `@property`, and the Poppins `@import` at the top of css-01.

## Assets
`assets.json` maps every one of the 14 referenced files to its source pointer (`src/assets/*.asset.json`), asset id,
exact Lovable path/URL, size and sha256; `assets/` holds the original bytes (sizes verified against the pointers).
Embeds reference `TOPPIE_ASSET_ORIGIN` + the Lovable path (default: the main preview host, publicly reachable).
To use Webflow-hosted copies, upload `assets/` and rebuild with a different origin, or replace URLs by the map.
`manifest.json → embed_sizes` lists real sizes and the size if every asset URL were 250 characters (all < 50,000).

## Runtime (`tools/toppie.js`, no React/TanStack)
Muted autoplay + crossfade loops, logo replay, floating nav with background-tone detection, mobile menu (Escape,
link-close), hash-preserving language switch, scroll reveal, footer intro, scroll-written headline, hero zoom.
Reduced motion: videos hold their first frame, no zoom, headline fully visible. Without JS or IntersectionObserver
nothing is hidden (hidden states are set by the script itself). Each feature is isolated in try/catch.

## Source mapping
`src/components/toppie/HomePage.tsx`, `LegalPage.tsx`, `SiteNav.tsx`, `LoopVideo.tsx`, `Motion.tsx`, `src/lib/i18n.ts`,
`src/styles.css`. Links: sign in `https://app.topsort.com/`, contact `https://www.topsort.com/contact`, footer `https://www.topsort.com`.
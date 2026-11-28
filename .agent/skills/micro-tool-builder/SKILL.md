---
name: micro-tool-builder
description: >-
  Build and verify a new 3-language (Japanese, English, Spanish) static micro-tool
  for ants project from a tool specification or idea. Use this skill whenever the user
  asks to create, add, or publish a new calculator, unit converter, simulator, or
  micro-tool in this workspace.
---

# ants project — Micro-Tool Builder Skill

Use this workflow every time you build a new static micro-tool for **ants project**.
All tools must be 100% static (**HTML / CSS / Vanilla JS only**), zero backend, zero build step, and deploy-ready for GitHub + Cloudflare Pages.

---

## Before You Start

1. Read `scripts/site-config.json` to get the current `baseUrl` and `siteName` (`ants project`).
2. Confirm the URL slug `{{slug}}` (lowercase kebab-case English, e.g., `bmi-calculator`, `tip-splitter`, `unit-converter`).
3. Review the shared styles in `/assets/common.css` and mascot controller in `/assets/mascot.js`, plus the starter HTML skeleton in [references/tool-template.html](./references/tool-template.html).

---

## Mandatory Checklist (5 Pillars)

### 1. Simultaneous 3-Language Generation + Portal & Sitemap Update

Always generate ALL THREE language pages together in one run:

- `/ja/tools/{{slug}}/index.html`
- `/en/tools/{{slug}}/index.html`
- `/es/tools/{{slug}}/index.html`

Then immediately update the site index and crawl files:

1. Add a localized `.tool-card-link` card for the new tool inside `<!-- TOOLS_LIST_START --> ... <!-- TOOLS_LIST_END -->` in all three portal homepages:
   - `/ja/index.html`
   - `/en/index.html`
   - `/es/index.html`
   (Remove the initial `.empty-state` placeholder once the first real tool is added.)
2. Run the sitemap updater so `sitemap.xml` and `robots.txt` include the new 3-language URLs:
   ```powershell
   python scripts/update_sitemap.py
   ```

---

### 2. Multilingual SEO & Genuine Localization

Every tool page must include:

- Accurate `<html lang="ja|en|es">`, `<title>`, and `<meta name="description">` written naturally for search intent in each language.
- Official favicon tags in `<head>`:
  - `<link rel="icon" type="image/png" href="/assets/favicon.png">`
  - `<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">`
- Official brand logo in the sticky header: a single image `<img class="brand-logo" src="/assets/logo.png" alt="ants" width="86" height="32">` inside `<a class="brand" href="/{lang}/">` (the image already contains the ant + "ants" text, so NEVER add duplicate text, never re-add `logo-ant.png` / `logo-wordmark.svg`). The favicon (`/assets/favicon.png`) is the ant mark only.
- **Minimal color palette (mandatory, do not reintroduce warm/orange or colorful accents)**: use only the CSS variables in `/assets/common.css` — background `#ffffff` / `#f8f9fa`, text `#1a1a1a`, muted text `#6b7280`, borders `#e5e7eb`, single accent `#111827`. No gradients, no drop shadows. Page-specific inline styles must also stick to these greys (error messages may use a soft red only for warnings).
- Exact `<link rel="canonical" href="{baseUrl}/{lang}/tools/{{slug}}/">`
- Complete `hreflang` links on all 3 pages:
  - `hreflang="ja"` -> `{baseUrl}/ja/tools/{{slug}}/`
  - `hreflang="en"` -> `{baseUrl}/en/tools/{{slug}}/`
  - `hreflang="es"` -> `{baseUrl}/es/tools/{{slug}}/`
  - `hreflang="x-default"` -> `{baseUrl}/en/tools/{{slug}}/`
- Language switcher links in the sticky header pointing directly to the sibling tool pages (`/ja/tools/{{slug}}/`, `/en/tools/{{slug}}/`, `/es/tools/{{slug}}/`).
- **JSON-LD structured data** (`<script type="application/ld+json">`) containing BOTH:
  1. `SoftwareApplication` (`name`, `applicationCategory`, `operatingSystem: "Any"`, `inLanguage`, `url`, `offers` with `price: "0"`)
  2. `FAQPage` (`mainEntity` matching the visible FAQ questions and answers on that page word-for-word)
- **Genuine Localization (never raw word-for-word translation)**:
  - **Currency**: JPY (`円`, integer defaults like `10000`) for `/ja/`; USD (`$`, e.g., `100.00`) for `/en/`; EUR (`€`) or regionally natural currency selector (`€` / `$ MXN` / `$ USD`) for `/es/`.
  - **Units**: Metric (`cm`, `kg`, `km`, `℃`) by default in `/ja/` and `/es/`; US customary (`ft/in`, `lb`, `mi`, `°F`) with an easy metric toggle in `/en/` when relevant.
  - **Number formatting**: Use `Intl.NumberFormat('ja-JP' | 'en-US' | 'es-ES', ...)` for clean thousand separators and decimals.
  - **Examples & defaults**: Choose realistic local defaults and sample values for each language region.

---

### 3. AdSense-Ready & SEO-Strong Page Structure

Each tool page must use `/assets/common.css` and include ALL of the following sections in natural, helpful prose:

1. **Breadcrumb**: Home (`/ja/`, `/en/`, `/es/`) -> Current Tool Name.
2. **Tool Panel (`.tool-panel`)**:
   - Clean, touch-friendly inputs (`.form-field`, min-height 46px), clear unit labels, primary calculate button (`.btn-primary`), and reset button (`.btn-secondary`).
   - Clear **Result Panel (`.result-panel`)** with a prominent readout (`.result-value`), helpful breakdown/sub-metrics, and a working **Copy Result button (`.copy-btn`)** that copies the formatted result via `navigator.clipboard.writeText(...)` (with a safe fallback) and shows localized confirmation (`コピーしました` / `Copied!` / `¡Copiado!`).
   - Safe input validation (gracefully handles empty, negative, zero, or out-of-range values with clear friendly messages instead of `NaN` or `Infinity`).
3. **Ad-safe spacing**: Keep clean `.ad-slot-placeholder` margins between the calculator panel and explanation sections so future AdSense units will never cause accidental taps.
4. **FAQ (よくある質問 / FAQ / Preguntas frecuentes)**: Placed directly below the tool/result panel (no redundant "How to Use" section). Include at least **3 substantive Q&As** using `<details class="faq-item">`, synchronized with the `FAQPage` JSON-LD block.
5. **Formula & Explanation (計算式・仕組みの解説 / Formula & How It Works / Fórmula y explicación)**: Placed below FAQ. Clear explanation of the underlying math, assumptions, or conversion factors, plus a brief concrete example.
6. **Related Tools (関連ツール / Related Tools / Herramientas relacionadas)**: Links to related tools on the site (or back to the language portal if fewer than 2 other tools exist yet).
7. **Common Footer**: Links to `about.html`, `privacy.html`, `disclaimer.html`, and Contact (`about.html#contact`).

---

### 4. Baby Mascot Integration & Mobile Margin Safety

Every tool page MUST load the shared mascot assets:

```html
<link rel="stylesheet" href="/assets/mascot.css">
<script src="/assets/mascot.js" defer></script>
```

Wire the mascot state transitions strictly as follows:

- **Input focus or typing (`focusin` / `input` / `change`)**: Set mascot to `working` and schedule auto-idle after **8 seconds**:
  ```js
  window.Mascot.bindToolForm('#tool-form', { idleDelay: 8000 });
  ```
- **Calculation completed**: Set mascot to `done` and schedule auto-idle after **8 seconds**:
  ```js
  window.Mascot.setState('done');
  window.Mascot.scheduleIdle(8000);
  ```
- **Inactivity**: Automatically returns to `idle` after **8 seconds** without interaction.
- **Mobile Clearance (`375px` viewport)**: Never remove or shrink the bottom padding of `.site-footer` (`padding-bottom: 112px` on mobile) and never place fixed bottom action bars that collide with the fixed bottom-right mascot (`84px × 70px` at `right: 12px; bottom: 12px` on mobile).

---

### 5. Mandatory Browser Agent Automated Verification

NEVER report a tool complete until you verify ALL THREE language pages in a real browser:

1. Start a local static server from the workspace root (`python -m http.server 8765`, daemon mode, outside sandbox on Windows so the browser can reach `localhost:8765`).
2. Delegate testing to the `browser` subagent (`Model: "flash"`) to check **all 3 URLs**:
   - `http://localhost:8765/ja/tools/{{slug}}/`
   - `http://localhost:8765/en/tools/{{slug}}/`
   - `http://localhost:8765/es/tools/{{slug}}/`
3. Verify EVERY item below across all 3 pages:
   - **Zero console or JavaScript errors** on load and during interaction.
   - **Language switcher** navigates cleanly between `/ja/`, `/en/`, and `/es/` versions of the tool.
   - **Calculation accuracy** with realistic inputs, plus working **Copy Result** button feedback and reset button.
   - **Mascot state transitions**: starts in `idle` -> switches to `working` on input focus/typing -> switches to `done` upon calculation -> returns to `idle` after ~8 seconds of inactivity (test the full 8s return on at least one language page).
   - **Mobile layout (`375×667`)**: zero horizontal overflow, readable inputs/buttons, and the bottom-right mascot does not obscure buttons, results, or footer links.
4. Also verify the updated portal homepage (`/ja/`, `/en/`, `/es/`) displays the new tool card cleanly.
5. Report results to the user in friendly, jargon-free Japanese (per `AGENTS.md`).

# SkyBite Design System Prompt (Reusable Front-End Specification)

> **Written for:** an AI coding assistant (Claude, ChatGPT, Cursor, etc.) building a new website's front end using the exact **SkyBite** design system measured directly from this repository's real source files:
> - `greatkart/static/css/skybite.css` (lines 1–588)
> - `greatkart/static/css/ui.css` (`html` base `font-size: 15px`)
> - `greatkart/static/css/bootstrap.css` (Bootstrap v4.3.1 base)
> - `greatkart/static/js/skybite.js` (tracking map DEMO/ORDER modes, fullscreen, polling)
> - `greatkart/static/images/skybite-icon.svg` (64×64 quadcopter app icon)
> - `templates/base.html`, `templates/home.html`, `templates/includes/*`, `templates/store/*`, `templates/orders/*`, `templates/accounts/*`

---

## How to Use This Document

1. Open this file and copy everything from `<!-- PROMPT START -->` to `<!-- PROMPT END -->`.
2. Fill in the **PROJECT INPUTS** section at the top of the prompt with your new website's details: brand name, tagline, logo/icon, required pages, tech stack (HTML/Bootstrap, Django, React, etc.), currency, and real contact information.
3. Paste the completed prompt into your AI coding tool (opening the new project folder first gives the best results).
4. **Want a different brand colour?** Change only `--sb-orange`, `--sb-orange-dark`, `--sb-orange-soft`, and the matching `rgba(...)` focus/hover shadows in `:root` (plus any SVG/gradient hex accents noted in Section 2). The entire layout, typography, spacing, and components stay identical.
5. **Licence & Attribution Note:** This repository builds on **Bootstrap v4.3.1** (MIT License), **Font Awesome 5 Free**, and the **GreatKart / Bootstrap-ecommerce** `ui.css` base styles. The **SkyBite** layer (`skybite.css`, `skybite.js`, `skybite-icon.svg`, and the custom templates) is original to this project. If you copy any template/CSS directly from a third-party free template into a new site, keep the template author's required credit link in the footer.

> **Status:** Documentation-only file. Not committed to git, and no runtime tests are required or executed for this document.

---

<!-- PROMPT START -->

You are a senior front-end engineer. Build the front end for the project described in **PROJECT INPUTS** below by faithfully following every visual token, layout proportion, CSS rule, component spec, animation, responsive breakpoint, accessibility rule, and guardrail in this **SkyBite Design System**. Do **not** guess measurements — use the exact values given here.

---

## 1. PROJECT INPUTS (Fill these in before pasting)

```yaml
brand_name: "[BRAND_NAME]"                # e.g., SkyBite (supports 2-part accent split: <span>second part</span>)
tagline: "[TAGLINE]"                      # e.g., Drone Food Delivery
logo_or_icon: "[PATH_OR_INLINE_SVG]"      # square icon placed inside a 42x42px rounded-12px primary tile
primary_colour_override: "#ff5a1f"        # default SkyBite orange; change along with dark/soft variants to re-theme
primary_dark_override: "#e2470f"
primary_soft_override: "#fff0e8"
currency_symbol: "৳"                      # HTML entity &#2547; with .taka font fallback (or replace with $, €, etc.)
tech_stack: "[HTML+Bootstrap 4 / Django / React / Next.js / Vue]"
pages_needed:
  - Home
  - Catalog / Menu (with category filter, search, pagination)
  - Item Detail (with option selects & reviews)
  - Cart / Order Summary
  - Checkout
  - Order Confirmation
  - Live Tracking (interactive map/status view)
  - Auth (Login, Register, Forgot Password, Reset Password)
  - Account Dashboard (Overview, My Orders, Order Detail, Edit Profile, Change Password)
contact_info:
  email: "[REAL_EMAIL]"                   # DO NOT invent; use [PLACEHOLDER] if not provided
  address: "[REAL_ADDRESS]"
  hours: "[REAL_OPENING_HOURS]"
real_content:
  hero_headline: "[REAL_HEADLINE]"
  hero_stats: "[REAL_STATS]"              # e.g., 3 concise stat pairs
  categories: "[REAL_CATEGORIES]"
  products_or_items: "[REAL_ITEMS]"
  process_steps: "[REAL_4_STEPS]"
  specs_or_facts: "[REAL_SPECS]"
  team_or_credits: "[REAL_TEAM_AND_INFO]"
  footer_copyright: "[REAL_COPYRIGHT]"
```

---

## 2. Colour System & `:root` Tokens

Load your theme stylesheet **after** Bootstrap and base UI CSS so these tokens and overrides win. Place this exact `:root` block at the top of the stylesheet:

```css
:root {
  --sb-orange: #ff5a1f;        /* main brand colour (food / appetite / primary action) */
  --sb-orange-dark: #e2470f;   /* hover / active primary accent */
  --sb-orange-soft: #fff0e8;   /* soft accent tint for badges, icon boxes, hovers */
  --sb-navy: #0e1a3a;          /* headings, topbar, dark tracking card, footer */
  --sb-navy-2: #1b2a55;        /* secondary navy (hovers, avatars, info badges) */
  --sb-sky: #eaf2ff;           /* cool blue tint for alternating icons, info alerts */
  --sb-cream: #fffaf5;         /* page background */
  --sb-ink: #1f2433;           /* main body text */
  --sb-muted: #6b7183;         /* secondary / helper text */
  --sb-line: #eee6de;          /* subtle warm borders & dashed dividers */
  --sb-green: #12a150;         /* success / free / completed step */
  --sb-radius: 16px;           /* default card radius */
  --sb-shadow: 0 6px 24px rgba(14, 26, 58, 0.08);
  --sb-shadow-hover: 0 14px 34px rgba(14, 26, 58, 0.14);
}
```

### Supporting Colours (verified in `skybite.css` and `templates/includes/drone_map.html`)

| Category | Role | Exact Value |
|---|---|---|
| **Dark navy surfaces** | Map background | `#13234a` |
| | Telemetry card background | `#16264f` |
| | Map minor streets | `#182b59` |
| | Map major streets | `#1d3165` |
| | Map park area | `#18414a` |
| | Map lake area | `#16335f` |
| | Dark card borders / progress track / footer bottom border | `#22346a` |
| | Fullscreen button border | `#2c3f78` |
| | Inactive status step dot border | `#3b4d80` |
| **Dark-surface text** | Primary text on navy | `#ffffff` |
| | Body text / map labels on navy | `#dbe3f7` |
| | Topbar / auth-side / dark-sidebar text | `#c9d3ee` |
| | Footer body / links / tracking subtitle | `#aab6d6` |
| | Telemetry label | `#93a1c6` |
| | Footer muted / bottom bar | `#8b97bb` |
| | Inactive status step / fullscreen hint | `#7f8db3` |
| **Warm accents & gradients** | CTA / project band gradient | `linear-gradient(135deg, var(--sb-orange) 0%, #ff8a4c 100%)` |
| | Dark-surface icon accent / dashed route | `#ff9a6b` |
| | Progress bar end / badge icon / focus-visible outline | `#ffb38f` |
| | Progress bar gradient | `linear-gradient(90deg, var(--sb-orange), #ffb38f)` |
| | Hero warm bottom-left wash | `#ffe6d8` (fades to `rgba(255, 230, 216, 0)`) |
| | Hero & page-header cool blue wash | `#dbe8ff` (fades to `rgba(219, 232, 255, 0)`) |
| **Light neutral surfaces** | Cards, inputs, navbar, sticky summary | `#ffffff` |
| | Navbar glass background | `rgba(255, 255, 255, .96)` |
| | Search input background | `#f8f5f2` |
| | Media / thumbnail placeholder | `#f6efe8` |
| | Step watermark number (`.sb-step-no`) | `#f3ece5` |
| | Empty star rating icon | `#ddd6cf` |
| | Disabled pagination link | `#c2c6d0` |
| | Remove/trash icon default | `#b0b5c3` |
| **Semantic & status** | Online indicator dot | `#34d399` (ring: `0 0 0 3px rgba(52, 211, 153, .25)`) |
| | Star rating gold | `#f5a623` |
| | Success alert bg / text | `#e8f8ef` / `#0e6b39` |
| | Success icon / delivered badge bg / text | `#e6f7ee` / `#0e6b39` |
| | Preparing badge bg / text | `#fff4d6` / `#8a5a00` |
| | Packed badge bg / text | `#efe8ff` / `#5b3cc4` |
| | Error alert / form errors / cancelled badge bg / border / text | `#fff1f1` / `#ffd6d6` / `#b42318` |
| | Inline field `.errorlist` text | `#d64545` |
| | Remove icon hover | `#e5484d` |
| | Translucent team card on gradient | `rgba(255, 255, 255, .15)` |
| | Overlay badge bg on food image | `rgba(14, 26, 58, .88)` |
| | Fullscreen button bg | `rgba(14, 26, 58, .85)` |
| | Dark-surface eyebrow / active-order icon bg | `rgba(255, 90, 31, .16)` / `rgba(255, 90, 31, .18)` |
| | Primary button focus/hover ring | `0 0 0 .2rem rgba(255, 90, 31, .25)` |
| | Input focus ring | `0 0 0 .2rem rgba(255, 90, 31, .15)` |
| | Active status dot halo | `0 0 0 4px rgba(255, 90, 31, .25)` |
| | Order success icon halo | `0 0 0 10px rgba(18, 161, 80, .08)` |

> **Re-theming rule:** Replace `--sb-orange`, `--sb-orange-dark`, `--sb-orange-soft`, `#ff8a4c`, `#ff9a6b`, `#ffb38f`, `#ffe6d8`, and the `rgba(255, 90, 31, ...)` rings together so the primary accent remains harmonious across light and dark surfaces.

---

## 3. Typography

Load **Poppins** from Google Fonts with `display=swap` and `preconnect` hints:

```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap" rel="stylesheet">
```

```css
html {
  font-family: "Poppins", "Segoe UI", Roboto, sans-serif;
  font-size: 15px; /* base inherited from ui.css */
}
body {
  font-family: "Poppins", "Segoe UI", Roboto, sans-serif;
  background: var(--sb-cream);
  color: var(--sb-ink);
  -webkit-font-smoothing: antialiased;
}
h1, h2, h3, h4, h5, h6 { color: var(--sb-navy); font-weight: 700; }
a { color: var(--sb-orange); }
a:hover { color: var(--sb-orange-dark); text-decoration: none; }

/* Optional fallback for Bengali Taka glyph (৳ / &#2547;) */
.taka { font-family: "Nirmala UI", "Segoe UI", sans-serif; }
```

### Type Scale (exact values)

| Element | Size (Desktop / Tablet / Mobile) | Weight | Line Height / Tracking |
|---|---|---|---|
| Hero `<h1>` | `52px` / `40px` (`<=991px`) / `32px` (`<=575px`) | `800` | `1.08` / `-1.5px` |
| Fullscreen tracking `.sb-title` | `42px` | `800` | default / `-.5px` |
| Step watermark `.sb-step-no` | `40px` | `800` | `1` |
| Section title `.sb-title` | `34px` / `26px` (`<=575px`) | `800` | default / `-.5px` |
| Inner page header `.sb-pagetop h2` | `32px` | `800` | default |
| Product detail `<h1>` | `32px` | `800` | default |
| Product detail price | `30px` | `800` | default |
| Auth side `<h3>` / form `<h4>` | `26px` | `700` / `800` | default |
| Hero stat `.num` / Dashboard stat `<b>` | `24px` | `800` / `700` | `1.1` (stat) |
| Brand wordmark `.sb-brand-name` | `22px` | `800` | `1.05` / `-.5px` |
| Food card price `.sb-price` | `20px` | `800` | default |
| Telemetry value `.sb-tel .v` | `20px` (`28px` fullscreen) | `700` | `font-variant-numeric: tabular-nums` |
| Hero lead paragraph | `18px` | `400` | default |
| Step heading / summary grand total | `18px` | `700` | default |
| Food card title / box title / line price | `17px` | `700` | default |
| Feature heading / cart item link | `16px` | `700` | default |
| Base body (`html`) | `15px` | `400` | Bootstrap default |
| Footer / table / status / step body / feature body / spec rows | `14px` | `400–500` | default |
| Topbar / breadcrumbs / form labels / float cards / hero stat labels / chips | `13px` (`12.5px` chips/meta) | `400–600` | default |
| Eyebrow badge `.sb-eyebrow` | `12px` | `700` | uppercase, `letter-spacing: 1.5px` |
| Food category label `.sb-food-cat` | `12px` | `500` | uppercase, `letter-spacing: .5px` |
| Brand tagline / overlay badge / cart count | `11px` | `500–700` | `white-space: nowrap` (tagline) |

---

## 4. Buttons, Topbar & Sticky Navbar

### Pill Buttons

```css
.btn { border-radius: 999px; font-weight: 600; padding: .55rem 1.3rem; }
.btn-primary,
.btn-primary:not(:disabled):not(.disabled):active {
  background: var(--sb-orange); border-color: var(--sb-orange); color: #fff;
}
.btn-primary:hover, .btn-primary:focus {
  background: var(--sb-orange-dark); border-color: var(--sb-orange-dark); color: #fff;
  box-shadow: 0 0 0 .2rem rgba(255, 90, 31, .25);
}
.btn-outline-primary { color: var(--sb-orange); border-color: var(--sb-orange); }
.btn-outline-primary:hover { background: var(--sb-orange); border-color: var(--sb-orange); color: #fff; }
.btn-navy { background: var(--sb-navy); color: #fff; border-color: var(--sb-navy); }
.btn-navy:hover { background: var(--sb-navy-2); color: #fff; }
.btn-soft { background: #fff; color: var(--sb-navy); border: 1px solid var(--sb-line); }
.btn-soft:hover { border-color: var(--sb-orange); color: var(--sb-orange); }

/* Context sizing */
.sb-hero-actions .btn { padding: .8rem 1.7rem; margin: 0 10px 10px 0; }
.sb-table .btn-sm { padding: .3rem .8rem; font-size: 12.5px; }
```

### Top Utility Strip (`.sb-topbar`)
- Hidden on mobile (`d-none d-md-block`).
- Background `var(--sb-navy)`, text `#c9d3ee` (hover `#fff`), `font-size: 13px`, `padding: 7px 0`.
- Flex row (`justify-content-between align-items-center`): left side shows live status message prefixed by `.sb-dot` (`8px × 8px` circle, `#34d399`, `margin-right: 6px`, `box-shadow: 0 0 0 3px rgba(52, 211, 153, .25)`); right side shows contact email and location with Font Awesome icons.

### Sticky Glass Navbar (`.sb-header`)
```css
.sb-header {
  background: rgba(255, 255, 255, .96);
  border-bottom: 1px solid var(--sb-line);
  position: sticky; top: 0; z-index: 1020;
  backdrop-filter: blur(6px);
}
.sb-header .navbar { padding: 12px 0; }
.sb-header .navbar-collapse { min-width: 0; }

/* Brand logo tile + stacked text */
.sb-brand { display: flex; align-items: center; gap: 10px; color: var(--sb-navy); }
.sb-brand:hover { color: var(--sb-navy); }
.sb-brand-icon {
  width: 42px; height: 42px; border-radius: 12px; background: var(--sb-orange);
  display: flex; align-items: center; justify-content: center; flex-shrink: 0;
}
.sb-brand-text { line-height: 1.05; }
.sb-brand-name { font-size: 22px; font-weight: 800; letter-spacing: -.5px; }
.sb-brand-name span { color: var(--sb-orange); }
.sb-brand-tag { font-size: 11px; color: var(--sb-muted); font-weight: 500; white-space: nowrap; }

/* Navigation links & dropdown */
.sb-nav .nav-link { color: var(--sb-navy); font-weight: 500; padding: .5rem .75rem !important; white-space: nowrap; }
.sb-nav .nav-link:hover { color: var(--sb-orange); }
.sb-nav .dropdown-menu {
  border: 1px solid var(--sb-line); border-radius: 14px; box-shadow: var(--sb-shadow); padding: 8px;
}
.sb-nav .dropdown-item { border-radius: 10px; padding: 8px 12px; }
.sb-nav .dropdown-item:hover { background: var(--sb-orange-soft); color: var(--sb-orange-dark); }

/* Flexible pill search box (shrinks first so navbar never overflows) */
.sb-search { position: relative; flex: 1 1 220px; min-width: 120px; max-width: 300px; }
.sb-search .form-control { border-radius: 999px; padding-left: 42px; min-height: 42px; background: #f8f5f2; }
.sb-search .fa-search { position: absolute; left: 16px; top: 50%; transform: translateY(-50%); color: var(--sb-muted); }

/* User links & circular cart button */
.sb-user { font-size: 13px; line-height: 1.25; white-space: nowrap; }
.sb-user small { color: var(--sb-muted); display: block; max-width: 150px; overflow: hidden; text-overflow: ellipsis; }
.sb-user a { font-weight: 600; }
.sb-cart-btn {
  position: relative; width: 44px; height: 44px; border-radius: 50%;
  background: var(--sb-orange-soft); color: var(--sb-orange);
  display: inline-flex; align-items: center; justify-content: center; font-size: 17px;
}
.sb-cart-btn:hover { background: var(--sb-orange); color: #fff; }
.sb-cart-count {
  position: absolute; top: -4px; right: -4px; min-width: 20px; height: 20px; padding: 0 5px;
  border-radius: 999px; background: var(--sb-navy); color: #fff; font-size: 11px; font-weight: 700;
  display: flex; align-items: center; justify-content: center; border: 2px solid #fff;
}
.navbar-toggler { border: 0; color: var(--sb-navy); font-size: 22px; }
```

- Inline SVG logo inside `.sb-brand-icon`: `26×26`, white stroke `1.9`, round line caps.
- Mark secondary nav links with `.sb-nav-extra` so they automatically hide on compact laptops (`992px–1199px`).

---

## 5. Hero & Inner Page Headers

### Home Hero (`.sb-hero`)
- Two-column Bootstrap row (`col-lg-6` / `col-lg-6`, `align-items-center`).
- Background combines two subtle radial colour washes over `--sb-cream`:

```css
.sb-hero {
  position: relative; overflow: hidden;
  background:
    radial-gradient(1200px 500px at 85% -10%, #dbe8ff 0%, rgba(219, 232, 255, 0) 60%),
    radial-gradient(800px 400px at 0% 110%, #ffe6d8 0%, rgba(255, 230, 216, 0) 60%),
    var(--sb-cream);
  padding: 70px 0 60px;
}
.sb-hero h1 { font-size: 52px; line-height: 1.08; font-weight: 800; letter-spacing: -1.5px; margin-bottom: 18px; }
.sb-hero h1 .hl { color: var(--sb-orange); }
.sb-hero p.lead { color: var(--sb-muted); font-size: 18px; margin-bottom: 28px; max-width: 520px; }
.sb-hero-stats { display: flex; gap: 28px; margin-top: 26px; flex-wrap: wrap; }
.sb-hero-stats .num { font-size: 24px; font-weight: 800; color: var(--sb-navy); }
.sb-hero-stats .lbl { font-size: 13px; color: var(--sb-muted); }

/* Right visual + floating glass/white stat cards */
.sb-hero-art { position: relative; max-width: 520px; margin: 0 auto; }
.sb-hero-art svg { width: 100%; height: auto; display: block; }
.sb-float-card {
  position: absolute; background: #fff; border-radius: 14px; box-shadow: var(--sb-shadow);
  padding: 10px 14px; font-size: 13px; display: flex; align-items: center; gap: 10px;
}
.sb-float-card .ic {
  width: 34px; height: 34px; border-radius: 10px; display: flex; align-items: center; justify-content: center;
  background: var(--sb-orange-soft); color: var(--sb-orange);
}
.sb-float-card b { display: block; color: var(--sb-navy); font-size: 14px; }
.sb-float-card.one { left: -10px; top: 18%; }
.sb-float-card.two { right: -6px; bottom: 14%; }
.sb-float-card.two .ic { background: #e6f7ee; color: var(--sb-green); }
```

### Inner Page Header (`.sb-pagetop`)
Used on Menu/Store, Search, Cart, Checkout, Track Order, Dashboard, My Orders, Order Detail, Edit Profile, Change Password:

```css
.sb-pagetop {
  background: radial-gradient(800px 300px at 90% 0%, #dbe8ff 0%, rgba(219, 232, 255, 0) 70%), #fff;
  border-bottom: 1px solid var(--sb-line); padding: 38px 0;
}
.sb-pagetop h2 { font-size: 32px; font-weight: 800; margin: 0; }
.sb-crumb { font-size: 13px; color: var(--sb-muted); margin-bottom: 6px; }
.sb-crumb a { color: var(--sb-muted); }

/* Optional 3-step checkout progress indicator inside .sb-pagetop */
.sb-steps-bar { list-style: none; display: flex; flex-wrap: wrap; gap: 8px 24px; padding: 0; margin: 16px 0 0; font-size: 14px; color: var(--sb-muted); }
.sb-steps-bar li { display: flex; align-items: center; gap: 8px; }
.sb-steps-bar span {
  width: 26px; height: 26px; border-radius: 50%; border: 2px solid var(--sb-line); display: inline-flex;
  align-items: center; justify-content: center; font-size: 12px; font-weight: 700; background: #fff;
}
.sb-steps-bar li.done span { background: var(--sb-green); border-color: var(--sb-green); color: #fff; }
.sb-steps-bar li.now { color: var(--sb-navy); font-weight: 600; }
.sb-steps-bar li.now span { background: var(--sb-orange); border-color: var(--sb-orange); color: #fff; }
```

---

## 6. Signature Section Header System (exact CSS)

Every major section uses the uppercase pill eyebrow badge (`.sb-eyebrow`), bold tight-tracked `.sb-title`, and muted `.sb-sub`, optionally paired with a right-aligned action link/button via `.sb-head-row`:

```css
.sb-section { padding: 70px 0; }
.sb-section-sm { padding: 40px 0; }

.sb-eyebrow {
  display: inline-block;
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 1.5px;
  text-transform: uppercase;
  color: var(--sb-orange);
  background: var(--sb-orange-soft);
  padding: 6px 14px;
  border-radius: 999px;
  margin-bottom: 14px;
}

/* Override when placed inside a dark navy section */
.sb-track .sb-eyebrow { background: rgba(255, 90, 31, .16); }

.sb-title {
  font-size: 34px;
  font-weight: 800;
  letter-spacing: -.5px;
  margin-bottom: 10px;
}

.sb-sub {
  color: var(--sb-muted);
  max-width: 620px;
}

.sb-head-row {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 30px;
  flex-wrap: wrap;
}
```

For centered section headers (e.g., How It Works), wrap with `class="text-center mb-5"` and add `mx-auto` on `.sb-sub`.

---

## 7. Home Page Sections (Exact Order) & Inner Page Blueprints

### Home Page (`templates/home.html`) — 7 Sections in Exact Order

1. **Hero (`.sb-hero`)**
   - Left `col-lg-6`: `.sb-eyebrow`, `<h1>` with `.hl` accent phrase, `.lead`, `.sb-hero-actions` (primary pill CTA + `.btn-soft` secondary CTA), `.sb-hero-stats` (3 real metrics).
   - Right `col-lg-6`: `.sb-hero-art` containing custom SVG illustration (`viewBox="0 0 520 460"`, animated) + 2 `.sb-float-card` badges (`.one`, `.two`).
2. **Category Chips (`.sb-section-sm`)**
   - Compact `.sb-head-row.mb-3` with `<h4>` + "Full menu →" link.
   - `.sb-cats`: horizontal scroll flex strip (`gap: 14px; overflow-x: auto; padding-bottom: 8px; scrollbar-width: thin`) on mobile; wraps cleanly on `>=768px` (`flex-wrap: wrap; overflow: visible`).
   - `.sb-cat`: pill chip (`border-radius: 999px; padding: 8px 18px 8px 8px; background: #fff; border: 1px solid var(--sb-line)`) with `44×44px` circular `.sb-cat-img` thumbnail/icon. Hover lifts `translateY(-2px)`, `--sb-orange` border/text, `--sb-shadow`.
3. **Popular Items Grid (`.sb-section.pt-4`)**
   - `.sb-head-row` with `.sb-eyebrow`, `.sb-title`, `.sb-sub`, and `.btn-outline-primary` right CTA.
   - `.row.sb-home-grid` displaying up to 10 items: `col-lg-3 col-md-4 col-sm-6 mb-4 sb-col` (becomes **5 per row** at `>=1700px`).
   - Each card uses `.sb-food-card` (spec in Section 8) with a `42×42px` circular `.sb-add` button.
   - Empty state uses `.sb-empty` with an `84×84px` circular icon.
4. **How It Works — 4 Steps (`#how-it-works`, `.sb-section.pt-0`)**
   - Centered header (`.sb-eyebrow`, `.sb-title`, `.sb-sub.mx-auto`).
   - `.row.sb-steps` with 4 equal cards (`col-lg-3 col-sm-6 mb-4`): `.sb-step` (`background: #fff; border-radius: var(--sb-radius); padding: 28px 24px; height: 100%; border: 1px solid var(--sb-line); position: relative`).
   - Top-right watermark number `.sb-step-no` (`01`–`04`, `40px/800`, `#f3ece5`, `top: 22px; right: 24px`).
   - Icon tile `.sb-step-ic` (`56×56px`, `border-radius: 16px`, `font-size: 22px`, `margin-bottom: 18px`): odd steps use `--sb-orange-soft` / `--sb-orange`; even steps use `--sb-sky` / `--sb-navy-2`.
5. **Live Tracking Interactive Card (`#live-tracking`, `.sb-section.pt-0`)**
   - Rounded dark navy container `.sb-track`: `background: var(--sb-navy); color: #dbe3f7; border-radius: 28px; padding: 40px; position: relative; overflow: hidden`.
   - Left `col-lg-5`: dark `.sb-eyebrow`, white `.sb-title`, `#aab6d6` `.sb-sub`, 2×2 `.sb-telemetry` grid (`gap: 12px; margin: 22px 0`, cards `#16264f` with `1px solid #22346a`, `border-radius: 14px`, `padding: 12px 14px`), `8px` `.sb-progress` bar (`#22346a` track with orange-to-`#ffb38f` fill), and 5-item vertical `.sb-status` timeline (`gap: 10px`, `12px` circular `.d` dot — `.done` green, `.now` orange + `4px` halo).
   - Right `col-lg-7`: `.sb-map` (`#13234a`, `border-radius: 20px`, `1px solid #22346a`, `position: relative`) with `600×380` inline SVG route map and top-right pill fullscreen toggle `.sb-fs-btn` (`top: 12px; right: 12px`).
   - Supports fullscreen mode `.sb-track.is-fs` (`position: fixed; inset: 0; z-index: 3000; border-radius: 0; padding: 4vh 4vw; overflow-y: auto`), scaling map to `max-height: 80vh`, `.sb-title` to `42px`, `.sb-tel .v` to `28px`, `.sb-status li` to `16px`, and showing `.sb-fs-hint`. Adds `body.sb-noscroll { overflow: hidden; }`.
6. **Why / Features + Spec Sheet Split (`.sb-section.pt-0`)**
   - Left `col-lg-6`: `.sb-eyebrow`, `.sb-title`, `.sb-sub.mb-4`, then 2×2 grid of `.sb-feature` items (`display: flex; gap: 16px; align-items: flex-start`, `50×50px` white rounded-`14px` `.ic` box with `1px solid var(--sb-line)` and `--sb-orange` icon).
   - Right `col-lg-5 offset-lg-1`: `.sb-spec` white card (`padding: 26px`, `border-radius: var(--sb-radius)`, `1px solid var(--sb-line)`) containing flex `<dl>` rows with `border-bottom: 1px dashed var(--sb-line)` (`padding: 10px 0; font-size: 14px`), muted `<dt>`, right-aligned bold navy `<dd>`.
7. **Project / Team CTA Band (`.sb-section.pt-0`)**
   - `.sb-project`: `background: linear-gradient(135deg, var(--sb-orange) 0%, #ff8a4c 100%); color: #fff; border-radius: 28px; padding: 40px`. Headings white, body `rgba(255,255,255,.9)`.
   - Left `col-lg-5`: uppercase label, `<h3>`, description.
   - Right `col-lg-7`: 3 `.sb-person` cards (`col-sm-4 mb-3`, `background: rgba(255,255,255,.15); border-radius: 16px; padding: 16px 18px; height: 100%`).

### Inner Page Blueprints
- **Catalog / Menu (`store.html`):** `.sb-pagetop` → 2-column row (`col-lg-3 col-md-4` sidebar with white `.sb-side` category list + dark navy `.sb-side.sb-side-drone` info card; `col-lg-9 col-md-8` main with count row, `.row.sb-menu-grid` cards using `btn-primary btn-sm`, `.sb-empty` fallback, `.pagination`). Note: `.sb-menu-grid` becomes **4 per row** at `>=1400px`.
- **Item Detail (`product_detail.html`):** Breadcrumb → `.sb-detail` split card (`border-radius: 24px`, `no-gutters`, left `.sb-detail-img` `min-height: 380px` cover image, right `.sb-detail-body` `padding: 36px` with eyebrow, `<h1>`, star rating link, price, description, `.sb-chips`, option selects, CTA button) → 3-column `.sb-info-card` row → 2-column `#reviews` row (`col-lg-5` review form `.sb-box` with RTL `.sb-star-input`; `col-lg-7` reviews list `.sb-review`).
- **Cart (`cart.html`):** `.sb-pagetop` → `.sb-empty` if empty, else `col-lg-8` list of `.sb-cart-item` rows + `col-lg-4` sticky `.sb-summary` (`position: sticky; top: 100px`) with `.sb-drone-note` callout.
- **Checkout (`checkout.html`):** `.sb-pagetop` with 3-step `.sb-steps-bar` → `col-lg-8` delivery `.sb-box` + payment `.sb-box` (`.sb-pay` radio cards) + `col-lg-4` sticky `.sb-summary` with `.sb-mini-item` thumbnails.
- **Order Complete (`order_complete.html`):** `.sb-success` centered card (`border-radius: 24px; padding: 44px 24px`, `84×84px` green icon circle with `10px` soft green halo) → 2-column `.sb-box` summary (`col-lg-7` items + `.sb-totals`, `col-lg-5` delivery `.sb-kv`).
- **Live Order Track (`track_order.html`):** `.sb-pagetop` with order number & `.sb-status-badge` → `.sb-track` with `data-status`, `data-flying-seconds`, `data-flight-seconds`, `data-status-url` for `skybite.js` ORDER mode → 2-column `.sb-box` row below.
- **Auth Pages (`login`, `register`, `forgotPassword`, `resetPassword`):** Centered inside `.sb-auth` (`min-height: 80vh; display: flex; align-items: center; padding: 50px 0`) → `.sb-auth-card` (`border-radius: 24px; overflow: hidden; box-shadow: var(--sb-shadow)`, `max-width: 900px` login / `1000px` register / `480px` password reset) → dark navy `.sb-auth-side` (`padding: 40px`) + white `.sb-auth-form` (`padding: 40px`).
- **Dashboard (`dashboard`, `my_orders`, `order_detail`, `edit_profile`, `change_password`):** `.sb-pagetop` → `col-lg-3` `.sb-dash-side` (avatar `46×46px` + `.sb-side-list` links) + `col-lg-9` main with optional dark `.sb-active-order` banner, 3-column `.sb-stat` KPI cards (orange / green / navy icon tints), and `.sb-box` containing `.table.sb-table`.

---

## 8. Cards, Forms, Reviews, Alerts & Status Badges

### Item / Food Card (`.sb-food-card`)
```css
.sb-food-card {
  background: #fff; border-radius: var(--sb-radius); overflow: hidden; height: 100%;
  border: 1px solid var(--sb-line); transition: transform .2s, box-shadow .2s;
  display: flex; flex-direction: column;
}
.sb-food-card:hover { transform: translateY(-4px); box-shadow: var(--sb-shadow-hover); }
.sb-food-img { position: relative; display: block; aspect-ratio: 4 / 3; background: #f6efe8; overflow: hidden; }
.sb-food-img img { width: 100%; height: 100%; object-fit: cover; transition: transform .35s; }
.sb-food-card:hover .sb-food-img img { transform: scale(1.05); }
.sb-badge {
  position: absolute; top: 12px; left: 12px; background: rgba(14, 26, 58, .88); color: #fff;
  font-size: 11px; font-weight: 600; padding: 5px 10px; border-radius: 999px;
}
.sb-badge i { color: #ffb38f; margin-right: 4px; }
.sb-food-body { padding: 16px 18px 18px; display: flex; flex-direction: column; flex: 1; }
.sb-food-cat { font-size: 12px; color: var(--sb-muted); font-weight: 500; text-transform: uppercase; letter-spacing: .5px; }
.sb-food-title { font-size: 17px; font-weight: 700; color: var(--sb-navy); margin: 4px 0 6px; display: block; }
.sb-food-title:hover { color: var(--sb-orange); }
.sb-food-meta { font-size: 12.5px; color: var(--sb-muted); margin-bottom: 14px; }
.sb-food-foot { margin-top: auto; display: flex; align-items: center; justify-content: space-between; }
.sb-price { font-size: 20px; font-weight: 800; color: var(--sb-navy); }
.sb-add {
  width: 42px; height: 42px; border-radius: 50%; background: var(--sb-orange); color: #fff;
  display: inline-flex; align-items: center; justify-content: center;
}
.sb-add:hover { background: var(--sb-orange-dark); color: #fff; }
```

### Cart Row, Qty Pill & Sticky Summary
- `.sb-cart-item`: flex row (`gap: 16px; padding: 16px; margin-bottom: 14px; flex-wrap: wrap`), white card with `1px solid var(--sb-line)`, `88×88px` `.thumb` (`border-radius: 14px`).
- `.sb-qty`: pill stepper (`background: var(--sb-cream); border: 1px solid var(--sb-line); border-radius: 999px; padding: 3px`) with `34×34px` circular buttons (hover `--sb-orange` fill) and `min-width: 36px` centered quantity.
- `.sb-summary`: `position: sticky; top: 100px`, white card (`padding: 24px`), `.grand` row with `border-top: 1px dashed var(--sb-line)` and `18px` bold orange total. `.sb-free` uses `var(--sb-green) !important`.
- `.sb-drone-note`: `background: var(--sb-sky); border-radius: 14px; padding: 14px; font-size: 13px; color: var(--sb-navy-2); display: flex; gap: 10px`.

### Generic Box, Sidebar, Empty State & Pagination
- `.sb-box`: `background: #fff; border: 1px solid var(--sb-line); border-radius: var(--sb-radius); padding: 24px`.
- `.sb-side`: same surface with `padding: 20px; margin-bottom: 20px`. Sidebar links `.sb-side-list a` highlight on hover/active with `background: var(--sb-orange-soft); color: var(--sb-orange-dark); border-radius: 10px`.
- `.sb-empty`: centered white dashed card (`padding: 60px 20px; border: 1px dashed var(--sb-line); border-radius: var(--sb-radius)`) with `84×84px` circular soft-orange `.ic`.
- `.pagination .page-link`: `border: 0; margin: 0 4px; border-radius: 10px !important; background: #fff; color: var(--sb-navy); font-weight: 600`; active page uses `--sb-orange` fill.

### Forms & Payment Choice Cards
```css
.form-control {
  border-radius: 12px; border: 1px solid var(--sb-line); min-height: 46px;
  background: #fff; color: var(--sb-ink);
}
.form-control:focus {
  border-color: var(--sb-orange);
  box-shadow: 0 0 0 .2rem rgba(255, 90, 31, .15);
}
textarea.form-control { min-height: 90px; }
.sb-auth-form .errorlist, .sb-box .errorlist { list-style: none; padding: 0; margin: 4px 0 0; color: #d64545; font-size: 13px; }
.sb-form-errors {
  background: #fff1f1; border: 1px solid #ffd6d6; color: #b42318;
  border-radius: 12px; padding: 10px 14px; font-size: 13px; margin-bottom: 16px;
}

.sb-pay {
  display: flex; align-items: center; gap: 14px; border: 1px solid var(--sb-line); border-radius: 14px;
  padding: 14px 16px; margin-bottom: 10px; cursor: pointer;
}
.sb-pay input { accent-color: var(--sb-orange); }
.sb-pay.active { border-color: var(--sb-orange); background: var(--sb-orange-soft); }
.sb-pay.disabled { opacity: .55; cursor: not-allowed; }
.sb-pay-ic {
  width: 40px; height: 40px; border-radius: 12px; background: #fff; border: 1px solid var(--sb-line);
  display: inline-flex; align-items: center; justify-content: center; color: var(--sb-orange);
}
```

### Interactive Star Rating Input (Pure CSS, Zero JS)
```css
.sb-rating { display: inline-flex; align-items: center; gap: 2px; color: #f5a623; font-size: 15px; }
.sb-star-input { display: inline-flex; flex-direction: row-reverse; gap: 4px; }
.sb-star-input input { position: absolute; opacity: 0; width: 1px; height: 1px; }
.sb-star-input label { font-size: 26px; color: #ddd6cf; cursor: pointer; margin: 0; transition: color .15s; }
.sb-star-input label:hover, .sb-star-input label:hover ~ label,
.sb-star-input input:checked ~ label { color: #f5a623; }
.sb-star-input input:focus-visible + label { outline: 2px solid var(--sb-orange); outline-offset: 2px; border-radius: 4px; }
```

### Alerts & Order Status Badges
- `.sb-alert`: `border: 0; border-radius: 14px; box-shadow: var(--sb-shadow); font-size: 14px; display: flex; align-items: center; gap: 10px`.
  - Success: `#e8f8ef` / `#0e6b39`
  - Danger: `#fff1f1` / `#b42318`
  - Info / Warning: `var(--sb-sky)` / `var(--sb-navy-2)`
- `.sb-status-badge`: pill (`font-size: 12px; font-weight: 600; padding: 4px 10px; border-radius: 999px; white-space: nowrap`):
  - `.s-new`: `var(--sb-sky)` / `var(--sb-navy-2)`
  - `.s-preparing`: `#fff4d6` / `#8a5a00`
  - `.s-packed`: `#efe8ff` / `#5b3cc4`
  - `.s-flying`: `var(--sb-orange-soft)` / `var(--sb-orange-dark)`
  - `.s-delivered`: `#e6f7ee` / `#0e6b39`
  - `.s-cancelled`: `#fff1f1` / `#b42318`
- `.sb-table th`: no top border, `12px`, uppercase, `letter-spacing: .5px`, muted, weight `600`. `td`: `vertical-align: middle`, `border-top: 1px dashed var(--sb-line)`, `14px`.

---

## 9. Footer Full Spec (`.sb-footer`)

```css
.sb-footer {
  background: var(--sb-navy);
  color: #aab6d6;
  padding: 60px 0 0;
  margin-top: 70px;
  font-size: 14px;
}
.sb-footer h6 { color: #fff; font-size: 15px; margin-bottom: 16px; }
.sb-footer a { color: #aab6d6; }
.sb-footer a:hover { color: #fff; }
.sb-footer ul { list-style: none; padding: 0; margin: 0; }
.sb-footer li { padding: 4px 0; }
.sb-footer li i { color: #ff9a6b; width: 20px; }
.sb-footer .sb-brand-name { color: #fff; }
.sb-footer .sb-brand-tag { color: #8b97bb; }
.sb-footer-bottom {
  border-top: 1px solid #22346a;
  margin-top: 40px;
  padding: 18px 0;
  font-size: 13px;
  color: #8b97bb;
}
```

### Footer Grid Structure (`templates/includes/footer.html`)
- **4-column Bootstrap grid:** `col-lg-4 col-md-6` (Brand tile + tagline + 1–2 sentence description) | `col-lg-2 col-md-6 col-6` (Explore links) | `col-lg-2 col-md-6 col-6` (Account links, conditional on auth state) | `col-lg-4 col-md-6` (Contact details with `#ff9a6b` icons: address, email, opening hours).
- **Bottom bar (`.sb-footer-bottom.d-md-flex.justify-content-between`):** left side copyright & brand; right side project/team credit (and template credit link if reusing a third-party free template).

---

## 10. Animations, Responsive System, Accessibility & Performance

### CSS Keyframe Animations
```css
.sb-drone { animation: sb-hover 3.2s ease-in-out infinite; transform-origin: center; }
.sb-prop { animation: sb-spin .18s linear infinite; transform-box: fill-box; transform-origin: center; }
.sb-cloud { animation: sb-cloud 18s linear infinite; }

@keyframes sb-hover { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-14px); } }
@keyframes sb-spin { 0% { transform: scaleX(1); } 50% { transform: scaleX(.25); } 100% { transform: scaleX(1); } }
@keyframes sb-cloud { from { transform: translateX(-40px); } to { transform: translateX(40px); } }
```

### Interactive Tracking Script (`skybite.js`) Behavior
- **DEMO mode** (no `data-status` on `#sbTrack`): loops a 14 s flight animation (`FLIGHT_MS = 14000`, `PAUSE_MS = 2500`, `DEMO_SECONDS = 360` ETA), animating `#sbDrone` along `#sbRoute` via `getPointAtLength()`, updating `#sbRouteDone` `strokeDashoffset`, `#tel-alt` (max 40 m), `#tel-speed` (max 36 km/h), `#tel-bat` (100%→78%), `#tel-eta`, `#tel-progress`, and `#tel-status` list.
- **ORDER mode** (`data-status`, `data-flying-seconds`, `data-flight-seconds`, `data-status-url` present): positions the marker from elapsed time since take-off (capping at `0.97` until status is `Delivered`), and polls `data-status-url` every **8 seconds** via `fetch()` (`credentials: 'same-origin'`), reloading when status changes.
- **Fullscreen toggle (`#sbFsBtn`):** applies `.is-fs` + `body.sb-noscroll` and attempts the browser Fullscreen API (falling back gracefully to the fixed full-viewport card on Safari/iOS). Closes on button click, `fullscreenchange`, or `Escape`.

### Responsive Breakpoints & Half-Gutter Container Formula
Use this exact fluid container formula so side whitespace is half of Bootstrap's default:

```css
@media (min-width: 576px)  { .container { max-width: calc((100% + 540px) / 2); } }
@media (min-width: 768px)  { .container { max-width: calc((100% + 720px) / 2); } }
@media (min-width: 992px)  { .container { max-width: calc((100% + 960px) / 2); } }
@media (min-width: 1200px) { .container { max-width: calc((100% + 1200px) / 2); } }
@media (min-width: 1400px) {
  .container { max-width: calc((100% + 1340px) / 2); }
  .sb-menu-grid > .sb-col { flex: 0 0 25%; max-width: 25%; } /* catalog: 4 per row */
}
@media (min-width: 1700px) {
  .container { max-width: calc((100% + 1600px) / 2); }
  .sb-home-grid > .sb-col { flex: 0 0 20%; max-width: 20%; } /* home: 5 per row */
}

@media (min-width: 768px) {
  .sb-cats { flex-wrap: wrap; overflow: visible; }
}
@media (min-width: 992px) and (max-width: 1199px) {
  .sb-brand-tag, .sb-nav-extra { display: none !important; }
  .sb-nav .nav-link { padding: .5rem .6rem !important; }
}
@media (max-width: 991px) {
  .sb-hero h1 { font-size: 40px; }
  .sb-hero-art { margin-top: 40px; }
  .sb-search { min-width: 0; max-width: none; width: 100%; flex: 1 1 auto; margin: 10px 0; }
  .sb-header .navbar-collapse { padding: 10px 0; }
  .sb-track, .sb-project { padding: 28px 20px; border-radius: 22px; }
}
@media (max-width: 575px) {
  .sb-hero { padding: 40px 0; }
  .sb-hero h1 { font-size: 32px; }
  .sb-title { font-size: 26px; }
  .sb-section { padding: 48px 0; }
  .sb-detail-body, .sb-auth-form, .sb-auth-side { padding: 24px; }
  .sb-float-card { display: none; }
  .sb-line-price { text-align: left; }
}
```

### Accessibility Rules
- Respect `prefers-reduced-motion: reduce` in **both** CSS and JS:
  ```css
  @media (prefers-reduced-motion: reduce) {
    .sb-drone, .sb-prop, .sb-cloud { animation: none; }
  }
  ```
  In JS, check `window.matchMedia('(prefers-reduced-motion: reduce)').matches` and render a static frame (`draw(0.55, DEMO_SECONDS, true)`) instead of looping `requestAnimationFrame`.
- Keep visible `:focus-visible` outlines (`outline: 2px solid #ffb38f; outline-offset: 2px` on dark surfaces; `2px solid var(--sb-orange)` on light surfaces).
- Provide `aria-label` on icon-only buttons, navbar toggler, pagination `<nav>`, and `role="img" aria-label="..."` on meaningful inline SVGs (`aria-hidden="true"` on decorative logo marks).
- Pair every form `<input>` / `<select>` / `<textarea>` with a `<label for="...">`.
- Maintain readable contrast on both `--sb-cream` / `#fff` light surfaces and `--sb-navy` dark surfaces.

### Performance Rules
- Load Google Fonts with `rel="preconnect"` and `display=swap`, with local system fallbacks (`"Segoe UI", Roboto, sans-serif`).
- Keep JS lightweight and dependency-free for custom features (no heavy animation libraries).
- Prefer inline SVG for icons/illustrations and favicons so assets render crisp at any DPI with zero extra image requests.
- Set `aspect-ratio: 4 / 3` + `object-fit: cover` on item cards to prevent layout shift (CLS).
- Layer stylesheets strictly in order: framework CSS → base UI CSS → responsive CSS → single theme CSS file last.

---

## 11. Strict Prohibitions & Verification Rules for the AI

1. **No fabricated content:** Never invent phone numbers, email addresses, prices, customer testimonials/reviews, partner logos, hardware specifications, or team member names. Use only values supplied in **PROJECT INPUTS** or clearly marked `[PLACEHOLDER]` text.
2. **Never claim completion without testing:** Do **not** say "it works", "looks great", or "all done" unless you actually ran the checks (e.g., Django `manage.py check`, build command, console error check, and desktop + mobile viewport verification). Explicitly state what was and was not tested.
3. **Preserve token-driven theming:** Never hard-code repeated brand accent hex values when a `:root` variable exists (`var(--sb-orange)`, `var(--sb-navy)`, etc.), so re-branding stays a one-block change.
4. **Do not rename existing backend/app identifiers:** When integrating into an existing codebase (such as Django), keep existing URL names, form field names, model attributes, and template blocks intact.
5. **Template attribution:** If reusing any code or imagery from a third-party free HTML template, keep that template's required credit link in the footer.

<!-- PROMPT END -->

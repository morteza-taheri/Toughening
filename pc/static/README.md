# Static assets — TOUGHENING MACHINE operator console

These local assets are served by the PC FastAPI application from `/static/`.
The console is offline-capable: it uses local JavaScript modules, local fonts,
and no CDN or external runtime resources.

## Actual file layout

| Path | Responsibility |
|---|---|
| `index.html` | Document shell, theme prepaint, mount points and cache-versioned entry point |
| `console.css` | Responsive UI, RTL/LTR layouts, themes, charts and shared-temperature cards |
| `js/app.js` | Application bootstrap, routing, navigation and page lifecycle |
| `js/core.js` | Formatting, preferences, localisation access and DOM helpers |
| `js/i18n.js` | Persian and English operator-facing strings |
| `js/components.js` | Live detail, history charts, shared temperature panel and statistics |
| `js/pages-monitor.js` | Dashboard, station list, cycle history table and station CSV |
| `js/pages-data.js` | Events, report preview and database-derived exports |
| `js/pages-settings.js` | Appearance, language, dashboard, station and system preferences |
| `js/store.js` | Live device state, WebSocket updates and shared-temperature accessors |
| `js/chart.js` | History chart rendering |
| `js/icons.js` | Inline icon catalogue |
| `fonts/` | Local Vazirmatn font files |
| `README.md` | This file |

## Current sensor model

The console follows DR-51 and Protocol Contract v1.2.0:

- 16 stations, each with an upper and a lower nozzle.
- 32 individual pressure channels: one per nozzle.
- One line-wide upper temperature sensor (logical channel 33).
- One line-wide lower temperature sensor (logical channel 34).
- Temperature is shown once as a shared pair; it is not duplicated as a per-nozzle measurement.
- The legacy v1.1.1 per-nozzle-temperature shape remains readable during migration, but is not the current display or emission model.

## Localisation and layout rules

- Add every new operator-facing string to both `fa` and `en` in `js/i18n.js`.
- Use translation keys through `t(key)`; do not hardcode visible text in page templates.
- Keep layouts responsive and use CSS logical properties for RTL/LTR compatibility.
- Reuse components from `components.js` in the page modules.
- Do not add a CDN, remote font, external framework, or Internet dependency.
- When changing a JavaScript module referenced by `index.html`, increment the cache query version if the browser could otherwise retain stale assets.

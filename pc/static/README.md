# PC operator console — static assets

These local assets are served by the PC-side FastAPI application. The console is self-contained and does not use a CDN.

## Main files

| File | Purpose |
|---|---|
| `index.html` | RTL/LTR document shell, theme pre-paint and module entry point. |
| `console.css` | Operator-console layout, dashboard, station cards, charts and responsive styling. |
| `js/app.js` | Application bootstrap and page routing. |
| `js/core.js` | Preferences, formatting, localisation and shared DOM helpers. |
| `js/store.js` | Live WebSocket state, station state and API access. |
| `js/components.js` | Shared temperature cards, nozzle-pressure cards, charts and history panels. |
| `js/pages-monitor.js` | Dashboard, station detail, cycle history and station CSV. |
| `js/pages-data.js` | Events, reports, aggregate statistics and report export. |
| `js/pages-settings.js` | Operator preferences and system information. |
| `js/i18n.js` | Persian and English user-facing strings. |

## Active measurement model

- Each of 16 stations has two nozzles; each nozzle reports its own pressure.
- The dashboard shows two line-wide temperature values once: shared upper and shared lower.
- The station cards show pressure only; shared temperatures are not represented as 32 per-nozzle sensors.
- Station history receives per-nozzle pressure statistics plus a separate `shared_temperatures.upper/lower` pair.
- Legacy history with per-nozzle temperature aggregates remains displayable as a migration fallback.

## Editing rules

- Keep all user-facing labels in `js/i18n.js` and add both Persian and English strings.
- Keep the layout responsive and compatible with RTL and LTR.
- Do not add external fonts, CDNs, remote scripts or frameworks.
- Do not reintroduce per-nozzle temperature fields into the current v1.2.0 live data model.

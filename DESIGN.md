# DESIGN.md — Sporttery Cloud OS Visual Design System

## 1. Atmosphere & Direction
**Swiss Editorial Ledger meets Physical Sporttery Thermal Ticket Slip.**
Airy, tactile, calm, and high-trust. Designed to feel like an architectural sports almanac and physical lottery slip laid on a warm cream desk—eliminating generic "AI dark neon SaaS" clichés, glowing rainbow borders, preset purples, and cartoon emoji clutter.

## 2. Material Color Palette
- **Warm Desk Ledger Paper (`#F4F1EA`)**: Primary page canvas background (`--bg-base`), reducing eye glare while giving physical warmth.
- **Soft Ivory Folio (`#FAF8F3`)**: Secondary panel & diagram canvas background (`--bg-panel`), used directly as the background of all inline SVG charts per `cathrynlavery/diagram-design`.
- **Thermal Slip Pure White (`#FFFFFF`)**: Primary card and perforated ticket surface (`--bg-card`).
- **Pressed Paper Well (`#EFECE3`)**: Segmented control tracks and recessed containers (`--bg-elevated`).
- **Carbon Ink (`#181715`)**: Primary display headlines, match teams, odds numerals, and primary CTA fill (`--text-main`).
- **Graphite Pencil (`#5C574F`)**: Supporting plain-Chinese explanations and table metadata (`--text-muted`).
- **Vermilion Seal Red (`#C43227`)**: Strictly reserved for Red-Ticket wins (`红单`), positive net P&L, equity curve stroke, and unread live alerts (`--accent-red`).
- **Pitch Turf Pine (`#1B6B50`)**: Strictly scoped to China Sporttery Football (`竞彩足球`) and positive-EV signals (`--accent-green`).
- **Hardwood Terracotta (`#B85518`)**: Strictly scoped to China Sporttery Basketball (`竞彩篮球`) (`--accent-orange`).
- **Ochre Official Stamp (`#9A6519`)**: Official Single-Match (`官方单关`) stamp and discipline indicators (`--accent-gold`).
- **Optional Night-Flight Ink Mode (`body[data-theme="dark"]`)**: Deep matte carbon (`#0D0F12` / `#1A1E25`) toggleable in 1 click for late-night match viewing.

## 3. Typography & Tabular Precision
- **Editorial Display Headings**: `"Songti SC", "STSong", "Noto Serif SC", Georgia, serif` with `-0.02em` tracking for section titles, P&L hero figures, and radar headlines.
- **UI & Plain-Chinese Body**: `"Inter", "PingFang SC", system-ui, sans-serif` at `14px` with `1.55` line height.
- **Quantitative Numerals**: `"JetBrains Mono", ui-monospace, monospace` with `font-variant-numeric: tabular-nums` on all SP odds, probabilities, countdowns, scores, and currency figures.

## 4. Concentric Geometry & Whisper-Soft Elevation (Jakub's Skills)
- **Outer Containers**: Gently curved `16px` corners (`--radius-lg`) with `14px–18px` padding.
- **Nested Cards & Drawers**: Concentric `10px` corners (`--radius-md`).
- **Interactive Buttons & Inputs**: Crisp `7px` corners (`--radius-sm`), minimum `34px` tap target, subtle `scale(0.985)` tactile press, and `2px` high-contrast `:focus-visible` ring.
- **Elevation**: `1px solid rgba(24, 23, 21, 0.085)` hairline borders paired with `0 1px 2px rgba(24, 23, 21, 0.03), 0 4px 14px rgba(24, 23, 21, 0.02)` diffused paper shadow. **Zero shadows** inside inline SVG diagrams.

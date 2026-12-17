# PLP full-bleed interrupter

Working prototype of a product listing page (PLP) that compares ways to place a full-bleed interrupter in 2, 3 and 4
column grids. Brand-neutral, with sample products.

Page: https://ryan-dammay.github.io/artifacts/plp-interrupter/

## The options

A full-bleed interrupter spans the whole grid width, so it can only sit on a row break. 12 is the smallest number that
divides by 2, 3 and 4, so any multiple of 12 is a row break in every layout.

| Option | First interrupter | Repeats | Trade-off |
| --- | --- | --- | --- |
| Developer proposal: every 12 | After 12 products (row 3 / 4 / 6 in 4 / 3 / 2 columns) | 12, 24, 36… | No per-layout logic; first banner is 6 rows down on mobile and listings of 12 or fewer get none |
| Middle ground: flexible first, then every 12 | Brand picks per layout, from row breaks only (default 4 / 6 / 4) | Every 12 or 24 | Early banner and the developer cadence; a small lookup per layout, no rounding |
| Row based (exploration) | After row N | Every M rows | Product count before the banner changes by layout |

In the middle ground, a repeat that would land less than 2 rows after the previous banner is skipped. Every option
shows the interrupter only when a full row of products follows it, recalculates on filter and breakpoint changes, and
counts across the whole list when more products load.

## What you can try

- Switch between the options with the cards at the top.
- Columns: Auto (2 under 640px, 3 under 1024px, 4 above) or a fixed 2, 3 or 4.
- Middle ground: the first slot for each layout and the repeat interval.
- Category filters, sort, Load more, and labels that number every item and row.

## Files

- `index.html` – the standalone page.
- `source/Main.dc.html`, `source/canvas.json` – the board and canvas layout as they are in the Claude design canvas.
- `source/dc-lite.js` – the small runtime that renders the board outside Claude, patched with
  [morphdom](https://github.com/patrick-steele-idem/morphdom) (MIT). Same as the one in `coach-contextual-search`, plus
  support for a `<select>` whose value comes from state.

## Updating

The Claude canvas is the source of truth: https://claude.ai/artifact/WXKWNqE5VdRTGrZ8jxCnzH. To refresh this copy,
replace the files in `source/` with the canvas's current board and rebuild `index.html` from it.

# PLP full-bleed interrupter

Working prototype of a product listing page (PLP) that compares ways to place a full-bleed interrupter in 2, 3 and 4
column grids. Brand-neutral, with sample products.

Page: https://ryan-dammay.github.io/artifacts/plp-interrupter/

## Recommendation

**Middle ground: flexible first, then every 12.** It gives the brand the flexibility it asked for, keeps the developers'
every-12 cadence for repeats, and needs no rounding logic, only 3 config values (one per layout).

## The options

A full-bleed interrupter spans the whole grid width, so it can only sit on a row break. 12 is the smallest number that
divides by 2, 3 and 4, so any multiple of 12 is a row break in every layout.

| Option | First interrupter | Repeats | Trade-off |
| --- | --- | --- | --- |
| Developer proposal: every 12 | After 12 products (row 3 / 4 / 6 in 4 / 3 / 2 columns) | 12, 24, 36… | No per-layout logic; first banner is 6 rows down on mobile and listings of 12 or fewer get none |
| Middle ground: flexible first, then every 12 | Brand picks per layout, from row breaks only (default 4 / 6 / 4) | Every 12 or 24 | Early banner and the developer cadence; a small lookup per layout, no rounding |
| Row based (exploration) | After row N | Every M rows | Product count before the banner changes by layout |

### Pros and cons

**Developer proposal: every 12**

- Pro: same position in every layout, with no per-layout logic or config.
- Pro: the same 12 products sit above the banner on every device, so merchandising and analytics compare cleanly.
- Pro: fastest to build and QA, with one position to test.
- Con: the first banner comes late, at row 6 on mobile, where fewer shoppers scroll.
- Con: listings with fewer than 12 products plus a full row get no banner.
- Con: density differs, every 3 rows on desktop and every 6 on mobile.
- Con: no flexibility for the brand to move it.

**Middle ground: flexible first, then every 12**

- Pro: the brand sets an early first slot for each layout, the flexibility it asked for.
- Pro: only row breaks can be picked, so there's no rounding logic and the grid never breaks.
- Pro: repeats keep the developer cadence of 12 or 24.
- Pro: short, filtered listings still get a banner when the first slot is early.
- Con: needs 3 config values (one per layout) in the CMS or code.
- Con: products above the first banner differ by layout (for example 4, 6, 4), so analytics must log the column count.
- Con: QA covers 3 first positions plus the repeat.
- Con: a repeat less than 2 rows after the first banner is skipped, which merchandisers need to know.

**Row based (exploration)**

- Pro: easy to explain: "after row 2, then every 3 rows".
- Pro: spacing looks the same on every device.
- Pro: rows per layout are easy to tune.
- Con: products above the banner change by layout (8, 6, 4), so merchandising can't say which products sit above it.
- Con: repeat positions drift against product count, so reporting is harder.
- Con: needs the live column count to place it.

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

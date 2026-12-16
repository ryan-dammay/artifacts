# PLP full-bleed interrupter

Working prototype of a product listing page (PLP) with a full-bleed interrupter at item 5, snapped to a row break in 2, 3
and 4 column grids. Brand-neutral, with sample products.

Page: https://ryan-dammay.github.io/artifacts/plp-interrupter/

## The rule

The interrupter takes the slot of item 5, so 4 products come before it. Because it spans the full grid width, it can
only sit on a row break:

```
insertIndex = ceil((slot - 1) / columns) × columns
```

| Columns | Products before the interrupter | Shows as |
| --- | --- | --- |
| 2 | 4 (end of row 2) | Item 5 |
| 3 | 6 (end of row 2), moved down from mid-row | Item 7 |
| 4 | 4 (end of row 1) | Item 5 |

It shows only when a full row of products follows it. Positions are worked out again on filter and breakpoint changes,
and rows are counted across the whole list when more products load.

## What you can try

- Rule: item position (the rule above) or row based (after row N, then every M rows).
- Columns: Auto (2 under 640px, 3 under 1024px, 4 above) or a fixed 2, 3 or 4.
- If it lands mid-row: move to the next row (default) or the previous one.
- Repeat: once, or every 8, 12 or 16 products.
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

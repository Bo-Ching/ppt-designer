# Controlled Component Library
A components slide must set layout="components" and contain registered components. Coordinates use zero-based region {col,row,colSpan,rowSpan}; columns and rows are 0–11. Spans are positive integers and must fit inside the body grid. No sibling regions may overlap. Custom may instead provide box {x,y,w,h} in inches within body bounds (theme margin to width-margin, y=1.12 to 6.95). Each component must have exactly one placement. The renderer calculates physical gaps from the existing theme.

| type | required content (see schema for exact constraints) |
|---|---|
| card | title, body (string or array of strings) |
| bullet-list | title, items |
| code-block | title, code; optional highlight line numbers |
| text | text |
| process-flow | steps, horizontal connectors |
| kpi | label, value, optional detail |
| table | headers, rows (same number of cells as headers) |
| chart | chart.type, chart.series (name, labels, values), optional approved options |

Use examples/technical-learning-enterprise.json for a complete deck covering all eight components and examples/custom-single.json for absolute placement. Approved chart types and options are enumerated by the schema. Series must share categories, one series for pie/doughnut. Use real units in labels/footer and never fabricate metrics.
Strict mode only uses legacy layouts except custom; title, agenda, single-column, two-column, comparison, card-grid, architecture, timeline, summary, chart are available. Layout geometry is deterministic but card count and content vary, so strict is not a fixed corporate Slide Master. In strict two-column and comparison need exactly two cards.
Use concise text; example sizes are illustrative. Static checks do not model every native PowerPoint chart/table text metric. Inspect every full-size render and shorten/rearrange before shrinking. Legacy custom elements are text, rect, arrow, card, code; restricted options follow schema. Do not introduce new behavior without administrator review of renderer/schema/lint/test changes.

# Deck spec (JSON)

```json
{
  "footer": "BMGT 240IS · Session 1",
  "author": "Xuying W. Swift",
  "slides": [ { "type": "cover", "title": "...", "subtitle": "...", "detail": "..." } ]
}
```

Every slide takes `type`, `title` and `notes` (speaker notes).
Content slides also take `subtitle` and `takeaway` (a one-line "so what"), except where noted.

| type | Use it for | Fields |
|---|---|---|
| `cover` | First slide, always | `subtitle`, `detail` (chapter and date) |
| `section` | Start of a new part | `text` |
| `bullets` | Definitions, steps | `items`, up to 6. Nest with `["text", ["sub", "sub"]]` |
| `two_column` | Compare two ideas | `left`, `right`: each `heading` + up to 5 `items`. No `subtitle` |
| `table` | Small data tables | `columns`, `rows` (up to 8), `highlight_rows` (0 = first), `alt` |
| `chart` | Real numbers | `chart`, `series`, `x_title`, `y_title`, `alt`; see below |
| `cards` | 2 to 4 parallel ideas | `cards`: each `heading`, `text`, optional `value` (big number) |
| `question` | Votes, discussion | title is the question; `options` (up to 4), `prompt` |
| `image` | Screenshots, photos | `path`, `alt` |

- `**double stars**` make a key term bold, in `bullets` and `two_column`.
- Chart kinds: `column`, `bar`, `histogram`, `line`, `scatter`.
  - `categories` + `series: [{"name", "values"}]`
  - scatter: `series: [{"name", "points": [[x, y]]}]`
  - optional: `number_format` (like `"0%"`), `y_min`, `y_max`, `x_min`, `data_labels`
- Charts are real PowerPoint charts, so the numbers stay editable.
- Titles: 46 characters at most. `question` titles: 130.
- Working example: `../examples/day1_bonus.json`.
- The builder stops if a slide holds too much. Split the slide. Don't shrink the text.

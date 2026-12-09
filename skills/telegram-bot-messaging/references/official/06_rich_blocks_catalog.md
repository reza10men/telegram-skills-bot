# Rich Blocks Catalog (Bot API 10.1–10.5)
> Verified against official Telegram Bot API 10.5 (`InputRichBlock`, released Nov 22, 2026)

This document catalogs all 24 official `InputRichBlock` types supported in Telegram Rich Messages, including their exact JSON `type` discriminator strings for `blocks` mode.

## All 24 Official `InputRichBlock` Types

| Block Class | JSON `type` (exact) | HTML / Markdown Syntax | Purpose & Key Properties |
| :--- | :--- | :--- | :--- |
| `InputRichBlockParagraph` | `paragraph` | `<p>` | Standard text paragraph (`text: RichText`) |
| `InputRichBlockSectionHeading` | `heading` | `<h1>`–`<h6>` / `#`–`######` | Section heading (`text`, `size: 1–6`) |
| `InputRichBlockPreformatted` | `pre` | `<pre><code>` / ` ``` ` | Code block (`text`, optional `language`) |
| `InputRichBlockFooter` | `footer` | `<footer>` | Muted footer text (`text: RichText`) |
| `InputRichBlockDivider` | `divider` | `<hr/>` / `---` | Horizontal dividing line |
| `InputRichBlockMathematicalExpression` | `mathematical_expression` | `<tg-math-block>` / `$$...$$` | Display LaTeX equation (`expression`) |
| `InputRichBlockAnchor` | `anchor` | `<a name="..."></a>` | Jump target anchor (`name`, `text`) |
| `InputRichBlockList` | `list` | `<ul>`, `<ol>` | Bulleted or ordered list (`items: InputRichBlockListItem[]`) |
| `InputRichBlockBlockQuotation` | `blockquote` | `<blockquote>` / `>` | Block quotation (`blocks: InputRichBlock[]`, optional `credit`) |
| `InputRichBlockExpandableBlockQuotation` | `expandable_blockquote` | `<blockquote expandable>` | Collapsible quote (10.3; **10.5 breaking:** `blocks`, not `text`; optional `credit`) |
| `InputRichBlockPullQuotation` | `pullquote` | `<aside>` with `<cite>` | Magazine pull-quote (`text: RichText`, optional `credit`) |
| `InputRichBlockCollage` | `collage` | `<tg-collage>` | Mosaic multi-media grid (`items`, optional `caption`) |
| `InputRichBlockSlideshow` | `slideshow` | `<tg-slideshow>` | Swipeable gallery (`items`, optional `caption`) |
| `InputRichBlockTable` | `table` | `<table>` | Structured table (`rows`, `caption`, `is_bordered`, `is_striped`, `is_compact`) |
| `InputRichBlockDetails` | `details` | `<details>` & `<summary>` | Accordion disclosure (`summary`, `blocks`, `is_open`) |
| `InputRichBlockMap` | `map` | `<tg-map>` | Vector map (`latitude`, `longitude`, `zoom`, `width`, `height`, `caption`) |
| `InputRichBlockButtons` | `buttons` | `<tg-button-row>` | Row of 1–8 inline rich buttons (`buttons`, `align`) |
| `InputRichBlockAnimation` | `animation` | `<video>` / `.gif` | Looping animation/GIF block |
| `InputRichBlockAudio` | `audio` | `<audio>` / `.mp3` | Audio/music player block |
| `InputRichBlockDocument` | `document` | `<tg-document>` | General document file block (added in 10.3) |
| `InputRichBlockPhoto` | `photo` | `<img>` / `![](...)` | Photo image block |
| `InputRichBlockVideo` | `video` | `<video>` / `![](...)` | Video player block |
| `InputRichBlockVoiceNote` | `voice_note` | `<audio>` / `.ogg` | Voice message block |
| `InputRichBlockThinking` | `thinking` | `<tg-thinking>` | Animated AI reasoning status (**ONLY in `sendRichMessageDraft`**) |

## Detailed Block Specifications

### 1. `InputRichBlockTable` (`type: "table"`)
- Boolean flags: `is_bordered` (`bordered` in HTML), `is_striped` (`striped` in HTML), `is_compact` (`compact` in HTML — added in 10.3).
- `caption`: optional `RichText` table title.
- Max 20 columns.
- `RichBlockTableCell` fields:
  - `text`: optional `RichText` (if omitted, cell is invisible/empty).
  - `is_header`: optional Boolean.
  - `colspan`, `rowspan`: optional Integer (default 1).
  - `align`: **Required** String — `"left"`, `"center"`, or `"right"`.
  - `valign`: **Required** String — `"top"`, `"middle"`, or `"bottom"`.

### 2. `InputRichBlockDocument` (`type: "document"`)
- Added in Bot API 10.3. Embeds downloadable files (`.zip`, `.pdf`, `.tar.gz`, `.csv`) directly in a rich message.
- HTML: `<tg-document src="https://example.com/data.zip"></tg-document>`
- Markdown: `![](https://example.com/data.zip "Dataset archive")`
- Internal reference: `tg://document?id=<file_id>` or `attach://<name>`

### 3. `InputRichBlockExpandableBlockQuotation` (`type: "expandable_blockquote"`)
- Added in Bot API 10.3. Collapses long quotes by default with a native expand toggle.
- **Bot API 10.5 (BREAKING):** In `blocks` mode, `text` was replaced by `blocks: InputRichBlock[]` (plus optional `credit: RichText`). HTML mode (`<blockquote expandable>`) is unchanged.
- Exact `blocks` JSON: `{"type": "expandable_blockquote", "blocks": [{"type": "paragraph", "text": "..."}], "credit": "..."}`

### 4. `InputRichBlockMap` (`type: "map"`)
- Constraints: `width` and `height` each `0–10000`, `width + height <= 10000`, `width / height <= 20`.
- `zoom`: Integer, optional, **0–24** (official `InputRichBlockMap`; ignore unofficial mirrors claiming 13–20).
- HTML: `<tg-map lat="35.6892" long="51.3890" zoom="15" width="600" height="400"/>`

### 5. `InputRichBlockListItem` and Quotation Field Summary
- `InputRichBlockListItem` (items inside `InputRichBlockList.items` — **never** use `"type": "list_item"`):
  - `blocks`: **Required** `InputRichBlock[]`
  - `has_checkbox`: optional Boolean
  - `is_checked`: optional Boolean
  - `value`: optional Integer (starting index for ordered lists)
  - `type`: optional String — `"a"`, `"A"`, `"i"`, `"I"`, or `"1"` (all strings). A list is ordered if any item specifies `value` or `type`.
- `InputRichBlockBlockQuotation` (`type: "blockquote"`): `blocks: InputRichBlock[]`, optional `credit: RichText`.
- `InputRichBlockPullQuotation` (`type: "pullquote"`): **`text: RichText`** (not `blocks`), optional `credit: RichText`.
- `InputRichBlockDetails` (`type: "details"`): `summary: RichText`, `blocks: InputRichBlock[]`, optional `is_open: Boolean`.
- `InputRichBlockCollage` / `InputRichBlockSlideshow` / `InputRichBlockMap`: optional `caption` (`RichBlockCaption`: `text` + optional `credit`).

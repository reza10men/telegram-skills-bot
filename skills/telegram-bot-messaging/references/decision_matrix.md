# Decision Matrix & UX Guidelines (Telegram Bot Messaging)

Use this guide when choosing between message formats, layouts, button systems, and UX patterns. Hard API limits live in [../SKILL.md](../SKILL.md) and [api_reference.md](api_reference.md).

---

## 1. Scenario-to-Pattern Matrix

| Use Case | Recommended Method & Mode | Key Building Blocks |
| :--- | :--- | :--- |
| Short status ping, OTP, or 1–2 line confirmation | `sendMessage` (`parse_mode: "HTML"`) | Plain HTML + optional `reply_markup` |
| Invoice / payment receipt / order summary | `sendRichMessage` (`html`) | `<h2>`, `<table bordered striped>`, `<footer>` above `<tg-button-row>` |
| Product card / catalog item | `sendRichMessage` (`html`) | `<img>` or `<tg-slideshow>`, `<mark>` price badge, `<details>` specs, `<tg-button-row>` |
| Exchange rates / KPI dashboard | `sendRichMessage` (`html`) | `<table bordered compact>`, `<tg-time>`, `<tg-button-row>` refresh |
| Long article, changelog, or Persian/RTL report | `sendRichMessage` (`markdown` or `html`, `is_rtl: true`) | Headings, GFM tables, `<blockquote expandable>`, `<a name="...">` anchors |
| Scientific / math explanation | `sendRichMessage` (`markdown`) | Inline `$...$`, display `$$...$$`, code blocks, tables |
| Live LLM / AI chat response | `sendRichMessageDraft` → `sendRichMessage` | `<tg-thinking>` in draft only, `can_stop: true`, finalize without `<tg-thinking>` |
| Private per-user help, error, or confirmation in a group | `sendRichMessage` + `ephemeral_parameters` | `callback_query_id` (no `chat_id` needed) or `receiver_user_id` + `duration` |
| Interactive calculator / live chart in chat | **Production:** `sendRichMessage` + Mini App (`type="webapp"`) | Do **not** rely on `sendWidget` in production (blocked since Nov 13, 2026) |
| Programmatic AST from CMS / structured database | `sendRichMessage` (`blocks`) | Exact 24 `InputRichBlock` `type` strings; validate with `converter.py --blocks` |

---

## 2. When to Use Which Button System

| Need | Best Button System | Why |
| :--- | :--- | :--- |
| Buttons placed *between* sections or inside a rich card | Rich Message Buttons (`<tg-button-row>`) | Native inline placement, `style="link"` option, `copy` / `webapp` / `url` / `callback`, `align="left\|center\|right"` |
| Persistent action buttons below a plain or rich message | Inline Keyboard (`reply_markup.inline_keyboard`) | Works on both `sendMessage` and `sendRichMessage`; supports colored `primary`/`success`/`danger` styles (Bot API 9.4) and `icon_custom_emoji_id` |
| Persistent menu shortcuts replacing the user's text keyboard | Reply Keyboard (`reply_markup.keyboard`) | Best for main-menu navigation, contact/location sharing; also supports colored `primary`/`success`/`danger` styles (Bot API 9.4) |
| Combining in-body links with a bottom reply keyboard | `<tg-button-row>` + `reply_markup.keyboard` | Rich buttons stay inside the card while the reply keyboard guides chat input |

---

## 3. Unofficial Skill UX Heuristics (Not Telegram API Limits)

> **Important:** The items below are **unofficial UX recommendations** from this skill for mobile readability. Official Telegram Bot API hard caps are 32,768 rendered characters, 500 blocks, 16 nesting levels, 20 table columns, and 8 buttons per `<tg-button-row>`.

- **Long-document readability *(unofficial heuristic)*:** Consider splitting content above **~8,000 rendered characters** into multiple messages or collapsing secondary sections inside `<details>` / `<blockquote expandable>` so mobile readers aren't overwhelmed.
- **Button density *(unofficial heuristic)*:** Aim for **≤ 10 button rows** per message and **2–3 buttons per row** on mobile so labels don't truncate.
- **Mobile table columns *(unofficial heuristic)*:** Even though Telegram allows up to 20 columns, **3–5 columns** with `compact` read cleanly on narrow screens.
- **Bottom action bar convention *(unofficial heuristic)*:** Keep `<footer>` (timestamps, order IDs, attribution) **above** the final `<tg-button-row>` so the primary CTA sits cleanly at the bottom edge of the card.
- **Draft streaming cadence *(unofficial heuristic)*:** Throttle `sendRichMessageDraft` updates to roughly every **300–500 ms** (or ~50–100 new characters) to avoid hitting Bot API flood limits (`429 Too Many Requests`).

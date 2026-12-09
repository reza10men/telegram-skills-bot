// ============================================================================
// tgcloud/lib/rich.js — Telegram Rich Messages helpers for Telegram Serverless
// ----------------------------------------------------------------------------
// Drop this into a Serverless project's `tgcloud/lib/` folder and import it
// from your handlers and endpoints. Encodes the hard rules from
// `telegram-bot-messaging` SKILL.md §2 as runtime guards.
//
// Runtime constraints: NO filesystem, NO npm packages, relative imports MUST
// include `.js`, and every `db` call is async.
// ============================================================================

import { api } from 'sdk';

// ── Limits (Bot API 10.1–10.5) ──────────────────────────────────────────────
export const MAX_CHARS  = 32768; // Official Telegram hard limit (rendered UTF-8 chars)
export const SAFE_CHARS = 8000;  // Unofficial skill heuristic (NOT an official Telegram limit)

// ── HTML escaping (always escape user-supplied data before interpolating) ───
export const esc = (s) =>
  String(s ?? '').replace(/[&<>"]/g, (c) =>
    ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

// ── RTL detection (threshold = 1, matching converter.py) ────────────────────
// Covers Hebrew, Arabic, Persian, and Urdu Unicode blocks.
const RTL_CHARS = /[\u0590-\u05FF\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]/;

export function needsRtl(text) {
  return RTL_CHARS.test(String(text ?? ''));
}

// ── Payload validation ──────────────────────────────────────────────────────
/**
 * Validate content destined for a Rich Message.
 * @throws {Error} on a violation that would produce HTTP 400 or broken rendering.
 */
export function assertRichContent(content, { type = 'html', isDraft = false } = {}) {
  const str = String(content ?? '');

  // Rule 1: exactly ONE of html | markdown | blocks
  if (!['html', 'markdown'].includes(type)) {
    throw new Error('type must be "html" or "markdown"; for blocks, call api.sendRichMessage directly (Rule 1)');
  }

  // Rule 3: rendered character count (strip HTML tags for HTML mode)
  const rendered = type === 'html' ? str.replace(/<[^>]+>/g, '') : str;
  const chars = [...rendered].length;
  if (chars > MAX_CHARS) {
    throw new Error(`Rich content is ${chars} chars, over the ${MAX_CHARS} hard limit (Rule 3)`);
  }
  if (chars > SAFE_CHARS) {
    console.warn(`[rich] ${chars} chars exceeds the ${SAFE_CHARS}-char skill heuristic — wrap secondary sections in <details>`);
  }

  // Rule 2: <tg-thinking> is drafts-only
  if (!isDraft && /<tg-thinking[\s>]/i.test(str)) {
    throw new Error('<tg-thinking> is permitted ONLY in sendRichMessageDraft, never in sendRichMessage (Rule 2)');
  }

  // Rule 4: never standard web <button>
  if (/<button[\s>/]/i.test(str)) {
    throw new Error('Use <tg-button> inside <tg-button-row> or <p>, never standard HTML <button> (Rule 4)');
  }

  // Rule 5: style="link" is strictly restricted to type="callback_data"
  for (const [tag] of str.matchAll(/<tg-button\b[^>]*>/gi)) {
    const btnType  = tag.match(/\btype=["']([^"']*)["']/i)?.[1]?.toLowerCase();
    const btnStyle = tag.match(/\bstyle=["']([^"']*)["']/i)?.[1]?.toLowerCase();
    if (btnStyle === 'link' && btnType !== 'callback_data') {
      throw new Error(`style="link" is valid ONLY on type="callback_data" — found type="${btnType}" (Rule 5)`);
    }
  }

  // Rule 8: boolean table attributes & max 20 columns (accounting for colspan)
  if (type === 'html') {
    if (/\bis_(?:bordered|striped|compact)\s*=/i.test(str)) {
      console.warn('[rich] Use HTML boolean attributes (<table bordered striped compact>) instead of JSON keys (Rule 8)');
    }
    for (const [row] of str.matchAll(/<tr\b[\s\S]*?<\/tr>/gi)) {
      let cols = 0;
      for (const [cell] of row.matchAll(/<(?:td|th)\b[^>]*>/gi)) {
        const span = Number(cell.match(/\bcolspan=["'](\d+)["']/i)?.[1] ?? 1);
        cols += Number.isFinite(span) && span > 0 ? span : 1;
      }
      if (cols > 20) {
        throw new Error(`Table row has ${cols} columns, over Telegram's 20-column hard limit (Rule 8)`);
      }
    }
  }
  return chars;
}

// ── InputRichMessage builder ────────────────────────────────────────────────
export function rich(content, { type = 'html', isRtl, isDraft = false, skipEntityDetection = false } = {}) {
  assertRichContent(content, { type, isDraft });

  const msg = { is_rtl: isRtl ?? needsRtl(content) };
  msg[type] = content;
  if (skipEntityDetection) msg.skip_entity_detection = true;
  return msg;
}

// ── Senders ─────────────────────────────────────────────────────────────────

/** sendRichMessage — permanent message. Throws BotApiError on failure. */
export async function sendRich(chatId, content, opts = {}) {
  return api.sendRichMessage({
    chat_id: chatId,
    rich_message: rich(content, opts),
    disable_notification: opts.silent ?? false,
    protect_content: opts.protect ?? false,
    ...(opts.threadId ? { message_thread_id: opts.threadId } : {}),
    ...(opts.replyMarkup ? { reply_markup: opts.replyMarkup } : {}),
  });
}

/** sendRichMessageDraft — ephemeral ~30s preview. <tg-thinking> is legal here only. */
export async function sendDraft(chatId, draftId, content, opts = {}) {
  return api.sendRichMessageDraft({
    chat_id: chatId,
    draft_id: draftId,
    rich_message: rich(content, { ...opts, isDraft: true }),
    can_stop: opts.canStop ?? true,
    keep_on_stop: opts.keepOnStop ?? true,
  });
}

/**
 * Stream partial documents into one animated draft, then persist via sendRichMessage.
 */
export async function streamRich(chatId, draftId, chunks, finalize = {}) {
  let latest = '';
  for await (const partial of chunks) {
    latest = partial;
    await sendDraft(chatId, draftId, latest, finalize).catch((e) =>
      console.warn('[rich] draft update dropped:', e.description ?? e.message));
  }
  const finalHtml = latest.replace(/<tg-thinking\b[^>]*>[\s\S]*?<\/tg-thinking>/gi, '');
  return sendRich(chatId, finalHtml, finalize);
}

// ── Level 0: reactions ──────────────────────────────────────────────────────
export async function react(chatId, messageId, emoji = '👍') {
  return api.setMessageReaction({
    chat_id: chatId,
    message_id: messageId,
    reaction: [{ type: 'emoji', emoji }],
  });
}

// ── Templates (functions in lib/ replace static template files) ─────────────

export const invoice = ({ id, items, total }) => `
<h1>🧾 Official Invoice #<code>${esc(id)}</code></h1>
<p>Dear customer, your order has been registered and verified successfully.</p>
<table bordered striped compact>
  <caption>Order Summary &amp; Breakdown</caption>
  <tr>
    <th align="center">#</th>
    <th align="left">Item Description</th>
    <th align="center">Qty</th>
    <th align="right">Amount</th>
  </tr>
  ${items.map((it, i) => `<tr>
    <td align="center">${i + 1}</td>
    <td>${esc(it.title)}</td>
    <td align="center">${esc(it.qty ?? 1)}</td>
    <td align="right">$${esc(it.amount)}</td>
  </tr>`).join('')}
  <tr>
    <td colspan="3" align="left"><b>Total Charged:</b></td>
    <td align="right"><b>$${esc(total)}</b></td>
  </tr>
</table>
<details>
  <summary>ℹ️ Delivery &amp; Activation Instructions</summary>
  <ul>
    <li>The subscription is provisioned automatically to your Telegram ID.</li>
    <li>No phone number or account password is ever required.</li>
  </ul>
</details>
<hr/>
<footer>Enterprise Digital Services — Instant Cloud Delivery</footer>
<tg-button-row align="center">
  <tg-button type="url" style="success" url="https://t.me/ExampleShopBot?start=order_${esc(id)}">📦 Track My Order</tg-button>
  <tg-button type="copy_text" style="primary" text="${esc(id)}">📋 Copy Invoice ID</tg-button>
</tg-button-row>`;

export const rates = ({ syncedAt, rows }) => `
<h2>⚡️ Live Market Exchange Rates</h2>
<p>Last synced: <tg-time unix="${Math.floor(syncedAt.getTime() / 1000)}" format="wDT">just now</tg-time></p>
<table bordered compact striped>
  <caption>24-Hour Spot Prices &amp; Price Action</caption>
  <tr><th align="center">Asset</th><th align="right">Price (USD)</th><th align="center">24h Change</th></tr>
  ${rows.map((r) => `<tr>
    <td>${esc(r.asset)}</td>
    <td align="right">${esc(r.price)}</td>
    <td align="center">${r.change >= 0 ? '🟢 +' : '🔴 '}${esc(r.change)}%</td>
  </tr>`).join('')}
</table>
<footer>Automated Market Feed — Real-Time Liquidity Pool</footer>`;

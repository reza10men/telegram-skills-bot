[🇬🇧 English Documentation](README.md)

# مهارت‌های ساخت بات تلگرام — Telegram Bot Skills (Bot API 10.5)

> **[راهنمای نصب](docs/install.md)** • **[نصب سریع](docs/QUICK_START.txt)** • **[تغییرات (CHANGELOG)](CHANGELOG.md)** • **[گزارش بازبینی (REVIEW_REPORT)](REVIEW_REPORT.md)**

مجموعه اسکیل‌های آماده تولید، اعتبارسنج، ابزار ارسال CLI و قالب‌های استاندارد برای ساخت بات‌های **Telegram Bot API 10.5** و میزبانی آن‌ها روی **Telegram Serverless (`tgcloud`)**.

> **اطلاعیه تغییر نام اسکیل (۹ دسامبر ۲۰۲۶):** اسکیل پیام‌رسانی که پیش‌تر در `skills/telegram-skills-bot/` قرار داشت به **`skills/telegram-bot-messaging/`** تغییر نام داده است تا با نام مخزن (`reza10men/telegram-skills-bot`) تداخل نداشته باشد. راهنمای مهاجرت در [CHANGELOG.md](CHANGELOG.md) آمده است.

---

## دو اسکیل مکمل

| اسکیل | پوشه | کاربرد |
| :--- | :--- | :--- |
| **`telegram-bot-messaging`** | `skills/telegram-bot-messaging/` | **آنچه بات ارسال می‌کند و تنظیمات Bot API 10.5:** پیام‌های غنی (`html`، `markdown`، `blocks`)، دکمه‌های رنگی در هر ۳ سیستم دکمه تلگرام، جداول، فرمول‌های LaTeX، استریم زنده AI (`can_stop`/`keep_on_stop`)، پاسخ‌های موقت (Ephemeral)، ویجت‌های HTML (همراه با جایگزین تولید)، `setMySettings` و `BotFullInfo`، اعتبارسنج (`converter.py`) و ناشر CLI (`publish.py`). |
| **`telegram-serverless`** | `skills/telegram-serverless/` | **محل اجرای بات:** ابزار `tgcloud` CLI، هندلرهای ایزوله V8، اندپوینت‌های Mini App (`Telegram.WebApp.Serverless.call`)، دیتابیس مدیریت‌شده SQLite (`sdk/db`) و کتابخانه بدون وابستگی پیام غنی (`serverless_rich_lib.js`). |

---

## ویژگی‌های کلیدی Bot API 10.5 و وضعیت تولید

- **تنظیمات بات (`setMySettings` و `BotFullInfo`):** تنظیم برنامه‌نویسی حالت اینلاین، حریم خصوصی، عضویت در گروه‌ها، `has_topic_sidebar` و `callback_query_mode` (`message` یا `inline_message_id`). متد `getMe` اکنون `BotFullInfo` برمی‌گرداند.
- **پیام‌های غنی (`10.1` تا `10.5`):** حداکثر **۳۲٬۷۶۸ کاراکتر رندر شده**، **۵۰۰ بلوک**، **۱۶ سطح تودرتویی**، **۲۰ ستون جدول** و **۸ دکمه در هر `<tg-button-row>`**.
  - *تغییر ناسازگار Bot API 10.5 در حالت `blocks`:* نوع `InputRichBlockExpandableBlockQuotation` (`type: "expandable_blockquote"`) اکنون به جای `text` فیلد `blocks: InputRichBlock[]` دریافت می‌کند.
  - *پیشنهادهای غیررسمی تجربه کاربری:* تقسیم پیام‌های بالای ~۸٬۰۰۰ کاراکتر یا محدود کردن به ~۱۰ ردیف دکمه صرفاً راهنمای خوانایی موبایل این اسکیل هستند و محدودیت رسمی تلگرام نیستند.
- **هر سه سیستم دکمه رنگی هستند:** دکمه‌های پیام غنی (`<tg-button-row>` با استایل‌های `default|primary|success|danger|link`)، کیبورد اینلاین (`reply_markup.inline_keyboard`) و کیبورد ریپلای (`reply_markup.keyboard`). هر دو سیستم `reply_markup` از **Bot API 9.4** از استایل‌های رنگی `primary`/`success`/`danger` پشتیبانی می‌کنند (تک‌رنگ نیستند).
- **پیام‌های موقت و موجودیت‌های جدید (`10.4`):** پاسخ خصوصی به کاربر در گروه (`ephemeral_parameters`؛ در صورت ارسال `callback_query_id` فیلد `chat_id` اختیاری است)، `editEphemeralMessageText` با `rich_message` و موجودیت‌های `ton_address` و `bank_card_number` (۲۷ نوع رسمی `RichText`؛ موجودیت `iban` وجود ندارد).
- **وضعیت تولید ویجت‌های HTML (`sendWidget`):** از **۱۳ نوامبر ۲۰۲۶** برای بات‌های عادی در محیط تولید **مسدود است** (`400 INPUT_MEDIA_WIDGET_NOT_ALLOWED`؛ در نسخه **10.5 نیز بازنگشته است**). از `sendWidget` فقط در سرور تست استفاده کنید و در تولید همیشه جایگزین `sendRichMessage` قرار دهید.

---

## شروع سریع

### ۱. نصب در Claude Code (یا Cursor / Codex / OpenClaw)

```bash
# لینوکس / مک / Git Bash
bash install/install.sh

# ویندوز PowerShell (از ریشه مخزن)
.\install\install.ps1

# ویندوز Command Prompt یا دوبار کلیک
install\install.bat
```

### ۲. اعتبارسنجی محلی قالب‌ها

```bash
python3 skills/telegram-bot-messaging/scripts/converter.py skills/telegram-bot-messaging/scripts/templates/invoice_receipt.html
python3 skills/telegram-bot-messaging/scripts/converter.py skills/telegram-bot-messaging/scripts/templates/ai_streaming_draft.html --draft
python3 skills/telegram-bot-messaging/scripts/converter.py skills/telegram-bot-messaging/scripts/templates/blocks_example.json --blocks
python3 skills/telegram-bot-messaging/scripts/converter.py skills/telegram-bot-messaging/scripts/templates/widget.html --widget
```

### ۳. ارسال با CLI یا اجرا روی Telegram Serverless

| روش | مناسب برای | نقطه شروع |
| :--- | :--- | :--- |
| **ناشر CLI (`publish.py`)** | تست قالب‌ها، اعلان‌های CI، ارسال سریع، `setMySettings` | `skills/telegram-bot-messaging/scripts/publish.py` |
| **Telegram Serverless (`tgcloud`)** | بات‌های دائمی، وب‌هوک، اندپوینت‌های Mini App، SQLite | `skills/telegram-serverless/templates/starter/` و `serverless_rich_lib.js` |

### ۴. ساخت بسته‌های زیپ اسکیل‌ها

```bash
python3 package.py
# خروجی: dist/telegram-bot-messaging-skill.zip و dist/telegram-serverless-skill.zip
```

---

## قالب‌های آماده (۱۳ نمونه اعتبارسنجی‌شده)

در مسیر `skills/telegram-bot-messaging/scripts/templates/`:
- **پیام‌های غنی HTML:** `invoice_receipt.html`، `ecommerce_product.html`، `coupon_card.html`، `rates_dashboard.html`، `ai_report.html`، `ephemeral_callback_reply.html`، `ton_bank_card.html`
- **پیش‌نویس استریم (`--draft`):** `ai_streaming_draft.html`
- **پیام‌های غنی Markdown:** `article_fa.md`، `scientific_paper.md`، `quote_rich_message.md`
- **بلوک‌های JSON (`--blocks`):** `blocks_example.json`
- **ویجت HTML (`--widget`، فقط سرور تست):** `widget.html`

---

## ساختار مخزن

```text
telegram-skills-bot/
├── skills/
│   ├── telegram-bot-messaging/   # SKILL.md, references/, scripts/, templates/
│   └── telegram-serverless/      # SKILL.md, references/serverless.md, templates/
├── install/                      # install.sh, install.ps1, install.bat
├── docs/                         # install.md, QUICK_START.txt, Rich Messages.md, plans/
├── package.py                    # ساخت بسته‌های dist/*-skill.zip
├── CHANGELOG.md                  # تاریخچه تغییرات و راهنمای مهاجرت
├── REVIEW_REPORT.md              # گزارش کامل بازبینی و بازسازی مطابق Bot API 10.5
└── LICENSE                       # مجوز MIT
```

---

## مجوز

MIT — فایل [LICENSE](LICENSE) را ببینید.

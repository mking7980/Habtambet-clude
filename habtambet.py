import os
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update, WebAppInfo
from telegram.error import TelegramError
from telegram.ext import (
    ApplicationBuilder,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
)

​BOT_TOKEN = os.environ.get("BOT_TOKEN")
WEB_APP_URL = "https://habtambet.ai.studio"
BANNER_PATH = "habtambet.jpg"

# የቻናልህ username (ለምሳሌ "@HabtamBetChannel") ወይም ID (ለምሳሌ -1001234567890)
CHANNEL = "@habtam_Bet"
CHANNEL_URL = "https://t.me/habtam_Bet"

CAPTION = """🎰 <b>ወደ Habtam Bet እንኳን በደህና መጡ!</b> 🎮

<blockquote>
✨ <b>ለአዳዲስ ተጫዋቾች 50% ቦነስ</b>

💸 <b>በየቀኑ እስከ 20% የገንዘብ ተመላሽ (Cashback)</b>

⚡ <b>97% RTP እና ያሸነፉትን ብር ወዲያውኑ የሚቀበሉበት!</b>
</blockquote>

<b>ለመጫወት ዝግጁ ነዎት? 🔥</b>"""


async def is_user_joined(
    user_id: int, context: ContextTypes.DEFAULT_TYPE
) -> bool:
  try:
    member = await context.bot.get_chat_member(chat_id=CHANNEL, user_id=user_id)
    return member.status in ("member", "administrator", "creator")
  except TelegramError:
    return False


async def send_welcome_banner(update: Update, context: ContextTypes.DEFAULT_TYPE):
  keyboard = InlineKeyboardMarkup(
      [[InlineKeyboardButton("🎮 Play Now", web_app=WebAppInfo(url=WEB_APP_URL))]]
  )
  target_message = update.effective_message
  with open(BANNER_PATH, "rb") as photo:
    await target_message.reply_photo(
        photo=photo, caption=CAPTION, parse_mode="HTML", reply_markup=keyboard
    )


async def send_join_prompt(update: Update):
  join_keyboard = InlineKeyboardMarkup([
      [InlineKeyboardButton("📢 Join Channel", url=CHANNEL_URL)],
      [InlineKeyboardButton("✅ Joined", callback_data="check_join")],
  ])
  text = (
      "⚠️ <b>መጀመሪያ ቻናላችንን Join ያድርጉ!</b>\n\n"
      "ቦቱን እና ጨዋታውን ለመጠቀም እባክዎ መጀመሪያ የቴሌግራም ቻናላችንን ይቀላቀሉ፣ "
      "ከዚያ <b>✅ Joined</b> የሚለውን ይጫኑ።"
  )
  await update.effective_message.reply_text(
      text, parse_mode="HTML", reply_markup=join_keyboard
  )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
  user_id = update.effective_user.id
  if await is_user_joined(user_id, context):
    await send_welcome_banner(update, context)
  else:
    await send_join_prompt(update)


async def check_join_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE
):
  query = update.callback_query
  user_id = query.from_user.id

  if await is_user_joined(user_id, context):
    await query.answer("እንኳን ደህና መጡ! ✅")
    try:
      await query.message.delete()
    except TelegramError:
      pass
    await send_welcome_banner(update, context)
  else:
    await query.answer(
        "ገና አልገቡም! መጀመሪያ ቻናሉን Join ያድርጉ።", show_alert=True
    )


def main():
  app = ApplicationBuilder().token(BOT_TOKEN).build()
  app.add_handler(CommandHandler("start", start))
  app.add_handler(CallbackQueryHandler(check_join_callback, pattern="^check_join$"))
  app.run_polling()


if __name__ == "__main__":
  main()


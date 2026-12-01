from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes
from PIL import Image
import io
import os

# 从 Zeabur 的环境变量里拿 Token，不用写死在代码里
TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    raise ValueError("没有找到 BOT_TOKEN，请在 Zeabur 环境变量里设置")

async def auto_compress(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    file = None
    if msg.photo:
        file = await msg.photo[-1].get_file()
    elif msg.document:
        file = await msg.document.get_file()
    else:
        return

    data = io.BytesIO()
    await file.download_to_memory(data)
    orig_kb = len(data.getvalue()) / 1024
    data.seek(0)

    img = Image.open(data)
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")
    
    out = io.BytesIO()
    # quality 80 可以自己改，70更小，90更清晰
    img.save(out, format='JPEG', quality=80, optimize=True)
    out.seek(0)
    comp_kb = len(out.getvalue()) / 1024

    await msg.reply_document(
        document=out,
        filename="compressed.jpg",
        caption=f"✅ 自动压缩\n{orig_kb:.0f}KB → {comp_kb:.0f}KB 节省 {100-comp_kb/orig_kb*100:.0f}%"
    )

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(MessageHandler(filters.PHOTO | filters.Document.IMAGE, auto_compress))
print("机器人已在 Zeabur 启动...")
app.run_polling()
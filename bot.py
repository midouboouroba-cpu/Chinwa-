import asyncio
import logging
import os
from aiogram import Bot, Dispatcher
from aiogram.filters import Command, CommandStart
from aiogram.types import Message
from database import add_result, get_stats, get_history, reset_results

TOKEN = os.getenv("BOT_TOKEN")
if not TOKEN:
    raise RuntimeError("Set BOT_TOKEN in the hosting environment.")

logging.basicConfig(level=logging.INFO)
bot = Bot(token=TOKEN)
dp = Dispatcher()

HELP = """🎮 أهلاً بك في بوت كلاش شنو
يسجل النتائج التي تدخلها يدوياً ويعرض إحصائياتها فقط.
لا يتنبأ بالجولة القادمة ولا ينفذ رهانات.

الأوامر:
/add 2.35 — تسجيل نتيجة
/stats — الإحصائيات
/history — آخر النتائج
/signals — ملخص وصفي
/reset — طلب مسح السجل
/confirm_reset — تأكيد المسح"""

@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(HELP)

@dp.message(Command("add"))
async def add(message: Message):
    parts = (message.text or "").split(maxsplit=1)
    if len(parts) != 2:
        await message.answer("اكتب هكذا: /add 2.35")
        return
    try:
        value = float(parts[1].lower().replace("x", "").replace(",", "."))
        if not 1 <= value <= 100000:
            raise ValueError
    except ValueError:
        await message.answer("أدخل رقماً صحيحاً أكبر من أو يساوي 1. مثال: /add 1.75")
        return
    add_result(message.from_user.id, value)
    await message.answer(f"✅ تم تسجيل {value:.2f}x")

@dp.message(Command("stats"))
async def stats(message: Message):
    s = get_stats(message.from_user.id)
    if not s["count"]:
        await message.answer("السجل فارغ. أضف نتيجة بالأمر /add 2.35")
        return
    await message.answer(
        f"📊 عدد النتائج: {s['count']}\nالمتوسط: {s['average']:.2f}x"
        f"\nالأعلى: {s['maximum']:.2f}x\nالأقل: {s['minimum']:.2f}x"
        f"\nأقل من 2x: {s['below_two']} ({s['below_pct']:.1f}%)"
    )

@dp.message(Command("history"))
async def history(message: Message):
    rows = get_history(message.from_user.id, 15)
    if not rows:
        await message.answer("السجل فارغ. استعمل /add لإضافة نتيجة.")
        return
    await message.answer("🧾 آخر النتائج (الأحدث أولاً):\n" +
                         "\n".join(f"{i}. {v:.2f}x" for i, v in enumerate(rows, 1)))

@dp.message(Command("signals"))
async def signals(message: Message):
    s = get_stats(message.from_user.id)
    if not s["count"]:
        await message.answer("أضف نتائج أولاً باستعمال /add 2.35")
        return
    await message.answer(
        f"📈 ملخص السجل: {s['count']} نتيجة\n"
        f"المتوسط التاريخي: {s['average']:.2f}x\n"
        f"نسبة النتائج الأقل من 2x: {s['below_pct']:.1f}%\n\n"
        "⚠️ هذه إحصائيات للماضي وليست توقعاً أو إشارة رهان. لا توجد ضمانات للربح."
    )

@dp.message(Command("reset"))
async def reset(message: Message):
    await message.answer("لتأكيد مسح سجلك أرسل /confirm_reset")

@dp.message(Command("confirm_reset"))
async def confirm_reset(message: Message):
    reset_results(message.from_user.id)
    await message.answer("تم مسح سجل نتائجك.")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

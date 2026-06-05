import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
import google.generativeai as genai

TOKEN = "8962611658:AAErildiEbbB6TstoxWWC-9xuDWNiaShDUw"
GOOGLE_API_KEY = "AQ.Ab8RN6LFpbeQdoW7Ye9A6ASZoNWB8HrrTU6PRBajAAgKlerPGg"

logging.basicConfig(level=logging.INFO)
bot = Bot(token=TOKEN)
dp = Dispatcher()

genai.configure(api_key=GOOGLE_API_KEY)
model = genai.GenerativeModel('gemini-2.5-flash')

user_sessions = {}

def get_genre_keyboard():
    """10 ta janrni tanlash uchun tugmalar."""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📚 Sarguzasht", callback_data="genre_sarguzasht"), InlineKeyboardButton(text="💡 Ilm-fan", callback_data="genre_ilm")],
        [InlineKeyboardButton(text="🎭 Roman", callback_data="genre_roman"), InlineKeyboardButton(text="✨ Motivatsiya", callback_data="genre_motivatsiya")],
        [InlineKeyboardButton(text="🕰 Tarixiy", callback_data="genre_tarixiy"), InlineKeyboardButton(text="🔍 Detektiv", callback_data="genre_detektiv")],
        [InlineKeyboardButton(text="🐉 Fantastika", callback_data="genre_fantastika"), InlineKeyboardButton(text="💼 Biznes", callback_data="genre_biznes")],
        [InlineKeyboardButton(text="🧠 Psixologiya", callback_data="genre_psixologiya"), InlineKeyboardButton(text="👶 Bolalar adabiyoti", callback_data="genre_bolalar")]
    ])
    return keyboard

async def get_ai_response(user_id: int, user_text: str):
    """AI orqali javob olish va suhbat tarixini boshqarish."""
    try:
        if user_id not in user_sessions:
            user_sessions[user_id] = model.start_chat(history=[
                {"role": "user", "parts": "Sen kitoblar maslahatchisisan. Foydalanuvchiga qiziqarli va foydali kitoblar tavsiya qil. O'zbek tilida javob ber."}
            ])
        
        chat = user_sessions[user_id]
        response = await asyncio.to_thread(chat.send_message, user_text)
        return response.text
    except Exception as e:
        logging.error(f"AI xatosi: {e}")
        return "Kechirasiz, hozir AIning javobini olishda xatolik yuz berdi."

@dp.message(Command("start"))
async def start_handler(message: types.Message):
    await message.answer(
        "Assalomu alaykum! Men sizning kitob maslahatchisiman.\n"
        "Janrlardan birini tanlang yoki menga istalgan savolingizni yozing:",
        reply_markup=get_genre_keyboard()
    )

@dp.callback_query(F.data.startswith("genre_"))
async def callback_handler(callback: types.CallbackQuery):
    genre = callback.data.split("_")[1]
    
    msg = await callback.message.answer("🔍 Qidiryapman...")
    
    # Prompt creation based on selected genre
    prompt = f"Men {genre} janridagi kitoblar haqida tavsiyalar olmoqchiman. Menga bir nechta yaxshi kitob nomini va qisqacha ma'lumotni tavsiya qil."
    
    ai_answer = await get_ai_response(callback.from_user.id, prompt)
    
    await bot.edit_message_text(
        chat_id=callback.message.chat.id, 
        message_id=msg.message_id, 
        text=ai_answer
    )
    await callback.answer()

@dp.message()
async def text_handler(message: types.Message):
    msg = await message.answer("🔍 O'ylayapman...")
    ai_answer = await get_ai_response(message.from_user.id, message.text)
    
    await bot.edit_message_text(
        chat_id=message.chat.id, 
        message_id=msg.message_id, 
        text=ai_answer
    )

async def main():
    print("Bot ishga tushdi...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Bot to'xtatildi.")
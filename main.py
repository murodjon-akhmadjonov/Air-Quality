import asyncio
from imaplib import Commands
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart, Command
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message, ReplyKeyboardMarkup, KeyboardButton
import random
import requests

API_TOKEN = '8500914656:AAF8z8rGgKWIhSm9dc73HXYfe3IPOzd-1_I'

WEATHER_TOKEN = 'c3fbeec55848a5aa59f22fe98d31e315'
WEATHERS_TOKEN = '580bd54a547f14b4b9a008190ff02eea'

  

bot = Bot(token=API_TOKEN)
dp = Dispatcher()



def start_keyboard():
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="🌤 Ob-havo"),
                KeyboardButton(text="🌫 Havo sifati")
            ],
            [
                KeyboardButton(text="❓ Yordam")
            ]
        ],
        resize_keyboard=True
    )
    return keyboard

async def send_weather(message_or_callback, city):
    coords = get_coordinates(city)
    if coords is None:
        await message_or_callback.answer("❗ Shahar topilmadi! Iltimos, to‘g‘ri nom kiriting.")
        return
    lat, lon = coords
    weather_data = get_weather(lat, lon)

    description = weather_data["weather"][0]["description"].capitalize()
    temp = weather_data["main"]["temp"]
    humidity = weather_data["main"]["humidity"]
    wind_speed = weather_data["wind"]["speed"]

    text = (
        f"🌤 *{city.title()}* bo‘yicha ob-havo:\n\n"
        f"   *Tavsif:* {description}\n"
        f"🌡 *Harorat:* {temp}°C\n"
        f"💧 *Namlik:* {humidity}%\n"
        f"💨 *Shamol tezligi:* {wind_speed} m/s\n"
    )

    await message_or_callback.answer(text, parse_mode="Markdown")

def get_coordinates(city):
    url = (
        f"http://api.openweathermap.org/geo/1.0/direct"
        f"?q={city}&limit=1&appid={WEATHER_TOKEN}"
    )
    response = requests.get(url).json()

    if not response:
        return None
    return response[0]["lat"], response[0]["lon"]


def get_air_quality(lat, lon):
    url = (
        f"http://api.openweathermap.org/data/2.5/air_pollution"
        f"?lat={lat}&lon={lon}&appid={WEATHER_TOKEN}"
    )
    return requests.get(url).json()

def get_weathers(city):
    coords = get_coordinates(city)
    if coords is None:
        return None
    lat, lon = coords
    return get_weather(lat, lon)

def get_weather(lat, lon):
    url = (
        f"http://api.openweathermap.org/data/2.5/weather"
        f"?lat={lat}&lon={lon}&appid={WEATHER_TOKEN}&units=metric&lang=uz"
    )
    return requests.get(url).json()


def aqi_meaning(aqi):
    meanings = {
        1: "Yaxshi 😊",
        2: "Qoniqarli 🙂",
        3: "Nozik guruhlar uchun zararli 😕",
        4: "Zararli 😷",
        5: "Juda zararli ☠️"
    }
    return meanings.get(aqi, "Noma'lum")





@dp.message(CommandStart())
async def start(msg: types.Message):
    await msg.answer(
        "👋 *Salom! Bu havo sifati aniqlovchi bot.*\n\n"
        "Shunchaki *shahar nomini yuboring*, men esa sizga quyidagilarni chiqarib beraman:\n"
        "• AQI darajasi\n"
        "• PM2.5, PM10\n"
        "• CO, NO₂, O₃ va boshqalar\n\n"
        "Boshlash uchun shahar kiriting:",
        parse_mode="Markdown"
    )

@dp.message(Command("help"))
async def help_command(msg: types.Message):
    await msg.answer(
        "❓ *Yordam bo‘limi*\n\n"
        "Ushbu bot yordamida siz shahar nomini yuborib, uning havo sifati haqida ma'lumot olishingiz mumkin.\n\n"
        "• Shahar nomini aniq kiriting (masalan: Tashkent, London).\n"
        "• Bot sizga AQI darajasi va asosiy ifloslantiruvchi moddalar haqida ma'lumot beradi.\n\n"
        "Agar savollaringiz bo‘lsa, iltimos, murojaat qiling!"
    )



@dp.message(Command("air_quality"))
async def air_quality_info(msg: types.Message):
    city = msg.text
    coords = get_coordinates(city)

    if coords is None:
        await msg.answer("❗ Shahar topilmadi! Iltimos, to‘g‘ri nom kiriting.")
        return

    lat, lon = coords
    data = get_air_quality(lat, lon)

    aqi = data["list"][0]["main"]["aqi"]
    comp = data["list"][0]["components"]

    text = (
        f"🌍 *{city.title()}* bo‘yicha havo sifati:\n\n"
        f"🌫 *AQI:* {aqi} — {aqi_meaning(aqi)}\n\n"
        f"🧪 *PM2.5:* {comp['pm2_5']} µg/m³\n"
        f"🧪 *PM10:* {comp['pm10']} µg/m³\n"
        f"🧪 *NO₂:* {comp['no2']} µg/m³\n"
        f"🧪 *O₃:* {comp['o3']} µg/m³\n"    
        f"🧪 *CO:* {comp['co']} µg/m³\n"
        f"🧪 *SO₂:* {comp['so2']} µg/m³\n" 
        f"🧪 *NH₃:* {comp['nh3']} µg/m³\n\n"
        f"🔄 Ma'lumot real vaqt rejimida."
    )

    await msg.answer(text, parse_mode="Markdown")



@dp.message(Command("weather"))
async def weather_info(msg: types.Message):
    city = msg.text
    coords = get_coordinates(city)

    if coords is None: 
        return

    lat, lon = coords
    weather_url = (
        f"http://api.openweathermap.org/data/2.5/weather"
        f"?lat={lat}&lon={lon}&appid={WEATHERS_TOKEN}&units=metric&lang=uz"
    )
    weather_data = requests.get(weather_url).json()

    description = weather_data["weather"][0]["description"].capitalize()
    temp = weather_data["main"]["temp"]
    humidity = weather_data["main"]["humidity"]
    wind_speed = weather_data["wind"]["speed"]

    text = (
        f"🌤 *{city.title()}* bo‘yicha ob-havo:\n\n"
        f"   *Tavsif:* {description}\n"
        f"🌡 *Harorat:* {temp}°C\n"
        f"💧 *Namlik:* {humidity}%\n"
        f"💨 *Shamol tezligi:* {wind_speed} m/s\n"
    )

    await msg.answer(text, parse_mode="Markdown")

@dp.callback_query()
async def callback(callback: CallbackQuery):
    data = callback.data
    if data == "weather":
        await callback.message.answer("Shahar nomini kiriting:")
        dp.message.register(weather_info)
    elif data == "air_quality":
        await callback.message.answer("Shahar nomini kiriting:")
        dp.message.register(air_quality_info)


async def main():
      await dp.start_polling(bot)

if __name__ == "__main__":
      asyncio.run(main())



import asyncio
from aiogram import Bot, Dispatcher, types,F
from aiogram.filters import CommandStart,Command
from aiogram.types import Message
from aiogram.utils.keyboard import ReplyKeyboardBuilder

import requests
import os

API_TOKEN = '8500914656:AAF8z8rGgKWIhSm9dc73HXYfe3IPOzd-1_I'

WEATHER_TOKEN = 'c3fbeec55848a5aa59f22fe98d31e315'


TELEGRAM_TOKEN = "8500914656:AAF8z8rGgKWIhSm9dc73HXYfe3IPOzd-1_I"   
OWM_TOKEN = "c3fbeec55848a5aa59f22fe98d31e315"        

bot = Bot(token=TELEGRAM_TOKEN)
dp = Dispatcher()


def get_coordinates(city):
    url = (
        f"http://api.openweathermap.org/geo/1.0/direct"
        f"?q={city}&limit=1&appid={OWM_TOKEN}"
    )
    response = requests.get(url).json()

    if not response:
        return None
    return response[0]["lat"], response[0]["lon"]


def get_air_quality(lat, lon):
    url = (
        f"http://api.openweathermap.org/data/2.5/air_pollution"
        f"?lat={lat}&lon={lon}&appid={OWM_TOKEN}"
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


@dp.message(F.text)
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



async def main():
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())

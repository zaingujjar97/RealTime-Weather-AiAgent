import os
import aiohttp
import asyncio
from dotenv import load_dotenv, find_dotenv
from openai import AsyncOpenAI
from agents import Agent, OpenAIChatCompletionsModel, Runner, function_tool, ItemHelpers, set_tracing_disabled


set_tracing_disabled(True)

load_dotenv(find_dotenv())




OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")
if not OPENWEATHER_API_KEY:
    raise ValueError("❌ Missing API key! Please set 'OPENWEATHER_API_KEY' in your .env file.")





@function_tool
async def get_weather(city):
    """  
    🌦️ Get real-time weather data for a given city.
    Returns detailed information including temperature, humidity, weather condition, and wind speed. 
    """
    
    async with aiohttp.ClientSession() as session:
        url = (
            f"https://api.openweathermap.org/data/2.5/weather"
            f"?q={city}&appid={OPENWEATHER_API_KEY}&units=metric"
        )

        async with session.get(url) as response:
            data = await response.json()

            # ✅ Check for API-level errors
            if response.status != 200 or data.get("cod") != 200:
                message = data.get("message", "Unknown error")
                return f"⚠️ Unable to fetch weather data for '{city}'. ({message.capitalize()})"

            main = data["main"]
            weather = data["weather"][0]
            wind = data.get("wind", {})

            # ✅ Formatted response
            return (
                f"🌍 **City:** {data['name']}\n"
                f"🌡️ **Temperature:** {main['temp']}°C\n"
                f"☁️ **Condition:** {weather['description'].title()}\n"
                f"💧 **Humidity:** {main['humidity']}%\n"
                f"🌬️ **Wind Speed:** {wind.get('speed', '?')} m/s\n"
                f"🕒 **Data Source:** Real-time from OpenWeatherMap"
            )



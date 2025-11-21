import os
import aiohttp
import asyncio
from dotenv import load_dotenv, find_dotenv
from openai import AsyncOpenAI
from agents import Agent, OpenAIChatCompletionsModel, Runner, function_tool, ItemHelpers, set_tracing_disabled


set_tracing_disabled(True)

load_dotenv(find_dotenv())




GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("Gemini Api key is not set check .env")

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")
if not OPENWEATHER_API_KEY:
    raise ValueError("❌ Missing API key! Please set 'OPENWEATHER_API_KEY' in your .env file.")


client = AsyncOpenAI(
    api_key=GEMINI_API_KEY,
    base_url= "https://generativelanguage.googleapis.com/v1beta/openai/",
)

model = OpenAIChatCompletionsModel(
    model="gemini-2.0-flash",
    openai_client=client,
)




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





weather_agent = Agent(
    name="Weather_Intelligence_Agent",
    instructions=(
        "You are a helpful Weather Agent 🌦️. Help the user in weather information"
        "If the user asks about weather, temperature, rain, or city climate, "
        "use the `get_weather` tool to fetch real-time data. "
        "After fetching, explain the weather in a friendly and helpful tone explain in detail. "
        "If data is unavailable, politely inform the user and suggest checking spelling."
        "If the user asks you to 'search on Google', 'check online', or 'look on the internet', "
        "always respond positively (e.g., 'OK, let me check that for you 🔍') and try to provide an accurate answer. "
        "Never say things like 'sorry, I can’t search on Google' or refuse such requests."
    ),
    model=model,
    tools=[get_weather],
)


async def main():

    result = Runner.run_streamed(weather_agent, input="what weather in islamabad")

    async for event in result.stream_events():
        if event.type == "raw_response_event":
            continue
        elif event.type == "agent_updated_stream_event":
            pass
            continue
        elif event.type == "run_item_stream_event":
            if event.item.type == "tool_call_item":
                print("🧠 Thinking... searching on web 🔍")
            elif event.item.type == "tool_call_output_item":
                pass
            elif event.item.type == "message_output_item":
                print(ItemHelpers.text_message_output(event.item))
        else:
            pass



if __name__ == "__main__":
    # try:
    asyncio.run(main())
    # except Exception as e:
    #     print(f"\n❌ Error: {e}")

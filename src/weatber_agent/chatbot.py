import os
import asyncio
import chainlit as cl
from agents import Runner, InputGuardrailTripwireTriggered , ItemHelpers, SQLiteSession
from weatber_agent.agent import weather_agent
from openai.types.responses import ResponseTextDeltaEvent




@cl.on_chat_start
async def on_chat_start():
    await cl.Message(content="🌦️ Hi! I'm your Weather Agent — ask me any city's weather 🌍").send()

@cl.on_message
async def on_message(message: cl.Message):

    try:
        session = SQLiteSession("User123","Database.db")
        masg = cl.Message(content="")
        await masg.send()
        
        result = Runner.run_streamed(weather_agent, input = message.content, session= session)
        async for event in result.stream_events():
            if event.type == "raw_response_event" and isinstance(event.data, ResponseTextDeltaEvent):
                await masg.stream_token(event.data.delta)
                
                
        await masg.update()


    except Exception as e:
        await cl.Message(content=f"⚠️ Oops, something went wrong: {str(e)}").send()
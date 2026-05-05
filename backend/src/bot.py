import discord
import os
import asyncio
from dotenv import load_dotenv
from config import SYSTEM_PROMPT
from ai_engine import get_session, chat_step
from database import init_db

# ─── Discord config ────────────────────────────────

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)

# ─── Discord events ────────────────────────

@client.event
async def on_ready():
    init_db()
    print(f"Bot connected as {client.user}!")

@client.event
async def on_message(message):
    if message.author.bot:
        return

    user_id = str(message.author.id)

    if message.content == "/reset":
        session = get_session(user_id)
        session["cart"].clear()
        session["history"] = {"role": "system", "content": SYSTEM_PROMPT}
        await message.channel.send("Session has been reset.")
        return

    async with message.channel.typing():
        try:
            response = await asyncio.to_thread(chat_step, user_id, message.content)
            if response and response.strip():
                if len(response) > 2000:
                    for i in range(0, len(response), 2000):
                        await message.channel.send(response[i:i+2000])
                else:
                    await message.channel.send(response)
            else:
                await message.channel.send("I didn't understand that.")
        except Exception as e:
            print("Erreur:", e)
            await message.channel.send("An error occurred while processing your request.")

if __name__ == "__main__":
    print("Launching Discord bot...")
    client.run(TOKEN)

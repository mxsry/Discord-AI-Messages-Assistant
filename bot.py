import sys
import time
import discord
from discord import app_commands
from discord.ext import commands
import asyncio

from config.settings import DISCORD_TOKEN, MAX_SUMMARY_MESSAGES, MAX_CONTEXT_MESSAGES, SUMMARY_CONTEXT_MESSAGES, MAX_PROMPT_CHARS
from services.gemini_service import GeminiService
from database.message import save_message
from webserver import start_web_server

# BOT Configs
intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(
    command_prefix="!",
    intents=intents,
)

gemini = GeminiService()

def split_message(text: str, limit: int = 2000) -> list[str]:
    """
    Split long text into multiple Discord messages.
    Tries to split on newlines instead of cutting words.
    """
    chunks = []
    current = ""
    for paragraph in text.split("\n"):
        if len(current) + len(paragraph) + 1 > limit:
            chunks.append(current)
            current = paragraph
        else:
            if current:
                current += "\n"
            current += paragraph
    if current:
        chunks.append(current)
    return chunks

async def send_response(interaction: discord.Interaction, text: str):
    """ Send one or more Discord messages depending on length. """
    for chunk in split_message(text):
        await interaction.followup.send(chunk)

async def get_recent_messages(channel: discord.TextChannel) -> tuple[str, str]:
    """ Get recent messages split into context and recent chat. """
    history = []
    current_size = 0

    async for message in channel.history(limit=MAX_SUMMARY_MESSAGES):
        if message.author.bot:
            continue
        if not message.content.strip():
            continue

        timestamp = message.created_at.strftime("%H:%M")
        text = (
            f"[{timestamp}] "
            f"{message.author.display_name}: "
            f"{message.content}"
        )

        if current_size + len(text) > MAX_PROMPT_CHARS:
            break

        history.append(text)
        current_size += len(text)
        
    history.reverse()

    context = history[:-SUMMARY_CONTEXT_MESSAGES]
    recent = history[-SUMMARY_CONTEXT_MESSAGES:]

    return (
        "\n".join(context),
        "\n".join(recent),
    )

async def get_recent_context(channel):
    """ Get recent user messages for context. """
    messages = []

    async for message in channel.history(limit=MAX_CONTEXT_MESSAGES):
        if message.author.bot:
            continue

        messages.append(f"{message.author.display_name}: {message.content}")
    messages.reverse()
    
    return "\n".join(messages)

@bot.event
async def on_ready():
    print(f"Logged in as: {bot.user}", flush=True)
    print(f"Bot ID: {bot.user.id}", flush=True)
    print(f"Guilds connected: {len(bot.guilds)}", flush=True)

    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} command(s).")
    except Exception as e:
        print(e)

@bot.event
async def on_message(message: discord.Message):
    """ Save normal text messages from servers. """
    if (message.guild is not None 
        and not message.author.bot
        and message.content.strip()):
        try:
            inserted = await asyncio.to_thread(
                save_message,
                message_id=str(message.id),
                guild_id=str(message.guild.id),
                channel_id=str(message.channel.id),
                user_id=str(message.author.id),
                content=message.content,
                created_at=message.created_at
            )

            if inserted:
                print(f"Saved message: {message.id}")

        except Exception as error:
            print(f"Failed to save message: {error}")

    await bot.process_commands(message)

# Slash Commands
@bot.tree.command(name="ask", description="Ask Minh anything.") # Ask
@app_commands.describe(prompt="Your question")

async def ask(interaction: discord.Interaction, prompt: str):
    await interaction.response.defer(thinking=True)
    try:
        context = await get_recent_context(interaction.channel)
        response = await asyncio.to_thread(gemini.ask, prompt, context)
        await send_response(
            interaction,
            response,
        )
    except Exception as e:
        await interaction.followup.send(
            f"Error: {e}"
        )


@bot.tree.command(name="summary", description="Summarize discussion") # Summary
async def summary(interaction: discord.Interaction):
    await interaction.response.defer(thinking=True)
    try:
        context, messages = await get_recent_messages(
            interaction.channel
        )
        summary = await asyncio.to_thread(
            gemini.summarize,
            context,
            messages,
        )

        print(summary)
        print(type(summary))

        await send_response(
            interaction,
            summary,
        )

    except Exception as e:
        await interaction.followup.send(str(e))

start_web_server()

# Rate Limited (429)
try:
    bot.run(DISCORD_TOKEN)
except discord.errors.HTTPException as e:
    if e.status == 429:
        raw_retry = e.response.headers.get("Retry-After")
        wait_seconds = int(float(raw_retry)) + 30 if raw_retry else 900

        print(f"Rate limited, retry-After: {raw_retry}s.")
        print("Waiting {wait_seconds}s...")

        time.sleep(wait_seconds)
        sys.exit(1)
    raise
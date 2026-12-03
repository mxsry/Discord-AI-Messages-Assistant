# Discord AI Messages Assistant
Have you ever felt left behind trying to catch up with messages in your friend's group chats? Imagine opening Discord after a few hours away, only to find 100+ unread messages. Your friends have been making plans to hang out, grab some food, or even watch a movie tonight.And now, you have to scroll through all those messages just to figure out what’s going on. Sounds exhausting, doesn’t it? That’s exactly why I came up with Discord AI Messages Assistant! 

Discord AI Messages Assistant is an AI-powered Discord bot built with **Python**, **discord.py**, and **Google Gemini** that helps communities interact with their conversations through AI.

## Features
- 💬 **/ask** — Ask Gemini anything directly from Discord.
- 📝 **/summary** — Summarize recent channel discussions.
- 🧠 Prompt-based architecture for easy customization.
- ☁️ Deployed on Railway/Render + Flask for 24/7 availability.

## Tech Stack
- Python 3.11
- discord.py
- Google Gemini API
- Render + Flask

## Project Structure

```text
.
├── bot.py
├── config/
├── prompts/
├── services/
├── rag/
├── requirements.txt
└── .env
```

## Quick Start

```bash
git clone https://github.com/mxsry/Discord-AI-Messages-Assistant.git
cd Discord-AI-Messages-Assistant

python -m venv .venv
pip install -r requirements.txt

python bot.py
```

Create a `.env` file:

```env
DISCORD_TOKEN= discord_token
GEMINI_API_KEY= gemini_api_key
DATABASE_URL= database_connection_string
MONGODB_URI = atlas_connection_string
MONGODB_DATABASE = db_name
```

Create a Discord Bot:
[Discord Developer Portal](https://discord.com/developers/applications)

## Commands

| Command | Description |
|---------|-------------|
| `/ask` | Ask the AI a question |
| `/summary` | Summarize recent channel messages |

## Roadmap

- [x] AI Chat
- [x] Conversation Summarization
- [x] Render + Flask Deployment
- [ ] Server Knowledge Base
- [ ] Semantic Search (RAG)

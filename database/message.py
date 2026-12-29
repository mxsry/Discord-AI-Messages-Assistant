import re
from threading import Lock
from pymongo.errors import DuplicateKeyError
from database.database import collection

_index_lock = Lock()
_index_created = False

def _ensure_indexes():
    """Create a unique index for Discord message IDs."""
    global _index_created

    if _index_created:
        return

    with _index_lock:
        if not _index_created:
            collection.create_index(
                "message_id",
                unique=True,
                name="unique_message_id"
            )
            _index_created = True

def clean_discord_content(content: str) -> str:
    """
    Turn raw Discord message text into clean text for chunking and embedding.
    The raw text is not changed, the caller still saves it as `content`.
    """
    if not content:
        return ""

    text = re.compile(r"<@!?(\d+)>").sub(r"[USER:\1]", content) # User Mention
    text = re.compile(r"<@&(\d+)>").sub(r"[ROLE:\1]", text) # Role Mention
    text = re.compile(r"<#(\d+)>").sub(r"[CHANNEL:\1]", text) # Channel Mention
    text = re.compile(r"<a?:\w+:\d+>").sub("[EMOJI]", text) # Custom/Animated Emoji

    return text.strip()

def save_message(message_id: str, guild_id: str, channel_id: str, user_id: str, content: str, created_at):
    """
    Save a Discord message to MongoDB.

    Returns:
        True: Message was inserted.
        False: Message already exists.
    """
    _ensure_indexes()

    document = {
        "message_id": str(message_id),
        "guild_id": str(guild_id),
        "channel_id": str(channel_id),
        "user_id": str(user_id),
        "content": content,
        "clean_content": clean_discord_content(content),
        "created_at": created_at
    }

    try:
        result = collection.update_one(
            {"message_id": str(message_id)},
            {"$setOnInsert": document},
            upsert=True
        )

        return result.upserted_id is not None

    except DuplicateKeyError:
        return False

def get_messages(guild_id: str, channel_id: str, limit: int = 500):
    """
    Retrieve messages from a specific Discord channel.
    Messages are returned in chronological order.
    """
    messages = collection.find(
        {
            "guild_id": str(guild_id),
            "channel_id": str(channel_id)
        }
    ).sort("created_at", 1).limit(limit)

    return list(messages)
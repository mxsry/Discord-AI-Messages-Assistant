from datetime import timedelta

def chunk_messages(messages, max_chars=3000, max_messages=20, time_gap_minutes=30):
    chunks = []
    current_messages = []
    current_text = ""

    for message in messages:
        content = message.get("content", "").strip()

        if not content:
            continue

        author = message.get("author_name") or message.get("author_id", "Unknown")
        created_at = message.get("created_at")

        timestamp = (
            created_at.strftime("%Y-%m-%d %H:%M:%S")
            if created_at else "Unknown time"
        )

        formatted_message = f"[{timestamp}] {author}: {content}"

        # Check time gap between consecutive messages.
        time_gap = False

        if current_messages and created_at:
            previous_time = current_messages[-1].get("created_at")

            if previous_time:
                time_gap = created_at - previous_time > timedelta(minutes=time_gap_minutes)

        # Check whether adding this message exceeds the limits.
        exceeds_limit = (
            len(current_messages) >= max_messages
            or len(current_text) + len(formatted_message) + 1 > max_chars
        )

        # Start a new chunk when necessary.
        if current_messages and (time_gap or exceeds_limit):
            chunks.append(create_chunk(current_messages, current_text))

            current_messages = []
            current_text = ""

        current_messages.append(message)

        if current_text:
            current_text += "\n"
        current_text += formatted_message

    # Save the remaining messages.
    if current_messages:
        chunks.append(create_chunk(current_messages, current_text))
    return chunks

def create_chunk(messages, text):
    return {
        "text": text,
        "guild_id": messages[0].get("guild_id"),
        "channel_id": messages[0].get("channel_id"),
        "message_ids": [str(message["_id"]) for message in messages],
        "message_count": len(messages),
        "start_time": messages[0].get("created_at"),
        "end_time": messages[-1].get("created_at")
    }
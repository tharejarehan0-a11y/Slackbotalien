
import os
import re

from dotenv import load_dotenv
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler

# Load credentials
load_dotenv()

BOT_TOKEN = os.getenv("SLACK_BOT_TOKEN")
APP_TOKEN = os.getenv("SLACK_APP_TOKEN")
CHANNEL_ID = os.getenv("TARGET_CHANNEL_ID")

# Initialize Slack app
app = App(token=BOT_TOKEN)

# Keywords to monitor
KEYWORDS = [
    "south korea",
]

@app.event("message")
def monitor_messages(event, client, logger):

    # Ignore messages from other channels
    if event.get("channel") != CHANNEL_ID:
        return

    # Ignore bot messages and message subtypes
    if event.get("bot_id") or event.get("subtype"):
        return

    message = event.get("text", "")

    # Check for matching keywords
    matches = [
        word for word in KEYWORDS
        if re.search(re.escape(word), message, re.IGNORECASE)
    ]

    if not matches:
        return

    # Reply inside the original message's thread
    client.chat_postMessage(
        channel=CHANNEL_ID,
        thread_ts=event.get("thread_ts") or event["ts"],
        text=f"Detected keyword(s): {', '.join(matches)}"
    )

    logger.info(f"Detected: {matches}")


# Start the bot
if __name__ == "__main__":
    handler = SocketModeHandler(app, APP_TOKEN)
    handler.start()

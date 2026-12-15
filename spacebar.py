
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
    "help",
    "game",
    "games",
]

@app.event("message")
def monitor_messages(event, client, logger):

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

    if "help" in matches:

        original_ts = event.get("thread_ts") or event["ts"]

        response = client.chat_postMessage(
            channel=CHANNEL_ID,
            thread_ts=original_ts,
            text="Hi there! Someone will help you shortly. Meanwhile, read this FAQ: https://hackclub.enterprise.slack.com/docs/T0266FRGM/F0CKYDAEBMX",
        blocks=[
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": "Hi there! Someone will help you shortly. Meanwhile, read this FAQ: https://hackclub.enterprise.slack.com/docs/T0266FRGM/F0CKYDAEBMX"
                }
            },
            {
                "type": "actions",
                "elements": [
                    {
                        "type": "button",
                        "text": {
                            "type": "plain_text",
                            "text": "Resolve"
                        },
                        "action_id": "resolve_help",
                        "value": original_ts,
                        "style": "primary"
                    }
                ]
            }
        ]
    )
        client.reactions_add(
           channel=CHANNEL_ID,
           timestamp=original_ts,
           name="cat-think"
        )

        
    elif matches == ["game","games"]:
        client.chat_postMessage(
            channel=CHANNEL_ID,
            thread_ts=event.get("thread_ts") or event["ts"],
            text=f"yummmy games :drooling_face:"
        )
    elif matches == ["game"]:
        client.chat_postMessage(
            channel=CHANNEL_ID,
            thread_ts=event.get("thread_ts") or event["ts"],
            text=f"yummmy games :drooling_face:"
        )
    else:
        client.chat_postMessage(
            channel=CHANNEL_ID,
            thread_ts=event.get("thread_ts") or event["ts"],
            text=f":southkoreaparrot:"
        )

    logger.info(f"messaged")

@app.action("resolve_help")
def handle_resolve(ack, body, client):

    ack()

    original_ts = body["actions"][0]["value"]
    channel = body["channel"]["id"]

    client.chat_update(
        channel=channel,
        ts=body["message"]["ts"],
        text="Help request resolved!",
        blocks=[
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": "Hi there! Someone will help you shortly. Meanwhile, read this FAQ: https://hackclub.enterprise.slack.com/docs/T0266FRGM/F0CKYDAEBMX"
                }
            },
            {
                "type": "actions",
                "elements": [
                    {
                        "type": "button",
                        "text": {
                            "type": "plain_text",
                            "text": "Resolved ✓"
                        },
                        "action_id": "already_resolved",
                        "value": original_ts,
                        "style": "primary"
                    }
                ]
            }
        ]
    )
    client.reactions_remove(
       channel=channel,
       timestamp=original_ts,
       name="cat-think"
    )

    client.reactions_add(
       channel=channel,
       timestamp=original_ts,
       name="done"
    )


@app.action("already_resolved")
def already_resolved(ack):
    ack()

# Start the bot
if __name__ == "__main__":
    handler = SocketModeHandler(app, APP_TOKEN)
    handler.start()

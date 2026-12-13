import os
import logging
from dotenv import load_dotenv
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from get_data import get_data

load_dotenv()

app_token=os.environ.get("SLACK_APP_TOKEN")
bot_token=os.environ.get("SLACK_BOT_TOKEN")
signing_secret=os.environ.get("SLACK_SIGNING_SECRET")
base_url=os.environ.get("BASE_URL")
endpoint=f"{base_url}/api/v1/projects"
channel_id=os.environ.get("SLACK_NOTIFICATION_CHANNEL_ID")

old_projects=None
new_project_notifications=True
queue_empty_notifications=True

app=App(token=bot_token, signing_secret=signing_secret)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("queue_tracker.log"),
        logging.StreamHandler()
    ]
)

def get_queue_message(reply_fn, logger):
    data=get_data(reply_fn, logger, endpoint)

    if data is None:
        return

    message=(
        f":hammer_and_wrench: *Forge Review Queue*\n"
        f"Project Queue: *{data['pending']}* \n"
        f"Unique People: *{data['unique_people']}*\n"
        f"Pending Pitches: *{data['pending_pitches']}*\n"
        f"Oldest Waiting: *{data['oldest_days']} days*\n"
        f"Updated: *{data['age']}*\n"
    )
    reply_fn(message)
    return message

@app.command("/forge")
def handle_some_command(ack, respond, command, logger):
    ack()
    logger.info(f"Queue called by {command['user_name']}({command['user_id']}) in channel {command['channel_name']}({command['channel_id']}) using command {command['command']}")

    get_queue_message(respond, logger)

@app.event("app_mention")
def handle_bot_ping(event, say, logger):
    logger.info(f"Queue called by {event["user"]} in channel {event['channel']} using app mention")

    thread_timestamp = event.get("ts")
    def reply_in_thread(text):
        say(text, thread_ts=thread_timestamp)

    get_queue_message(reply_in_thread, logger)

if __name__ == "__main__":
    if app_token:
        SocketModeHandler(app, app_token).start()
    else:
        app.start(port=int(os.environ.get("PORT", 3000)))

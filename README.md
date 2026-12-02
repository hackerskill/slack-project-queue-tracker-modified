# slack-project-queue-tracker-modified
A slack bot to track number of project in queue, but now summarising and compiling queue out of general project data.

## Description
This is a Slack Bot which fetches general project data from a base url and using such data, it calculated various things like how long is the queue, oldest project in queue, etc. This can be called using both slash command and app mentions.

## Features

1. This can be called using both slash command and app mention.
2. Fetches data directly from official API and compiles the data to provide accurate reponses.
3. Catches the responses for 5 mins, which can be configured in code.
4. Can run in both socket mode and HTTP URLs.
5. Automatically threads message when app is used using app mention.

## How does this work

1. Fetches project data from base url based on status such as `pending`.

2. Data is used to compile stats.

3. Stats are delivered using a slack bot which can be used using both slack command as well as app mention.

## Setup

1. Create a New App on [Slack API Dashboard](https://api.slack.com/apps).

2. Under `OAuth & Permissions`, provide `commands`, `app_mentions:read`, `channels:read`, and `chat:write` Bot Token Scopes.

3. Under `Slash Commands`, create a new command and ensure `Escape channels, users, and links sent to your app` is checked.

4. Install the app from `Install App`

5. Clone the repo

6. **Change `.env.example` to `.env` with the following keys-**
    * Bot User OAuth Token which can be obtained from `OAuth & Permissions`
    * App-Level Tokens which can be obtained from `Basic Information`
    * Signing Secret
    * Base URL

7. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

The bot can be used in 2 ways-
1. App mention, pinging the bot gives the response. This reponse is viewable to everyone and is threaded.
2. Using the slash command set in the code like `/forge`, this returns a ephemeral reponse, only visible to the person who used the command.

### Running the Application

Once setup is verified, `main.py` can be run to start the slack bot.

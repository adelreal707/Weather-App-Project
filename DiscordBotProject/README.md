# Discord Bot Project

A lightweight Python Discord bot with fun commands, moderation tools, and welcome/farewell events for your server.

## Features
- Friendly commands such as !hello, !meme, !joke, and !profile
- Welcome and farewell messages for new and leaving members
- Moderation tools including !ban, !kick, !mute, !unmute, !purge, !warn, and !slowmode
- A built-in help command with paged command information

## Project Structure
- bot.py - Main bot logic and command definitions
- tests/test_bot.py - Basic syntax verification test
- requirements.txt - Python dependencies

## Setup
1. Install Python 3.10 or newer.
2. Make sure you have a Discord account and access to the Discord app or website.
3. Create a Discord server where you can invite and test the bot.
4. Install the required dependencies:
   ```bash
   py -m pip install -r requirements.txt
   ```
5. Create a Discord bot application and get a bot token:
   - Go to the Discord Developer Portal: https://discord.com/developers/applications
   - Create a new application
   - Navigate to the Bot section
   - Click "Add Bot"
   - Copy the bot token
   - Helpful guide: https://discordpy.readthedocs.io/en/stable/discord.html
6. Invite the bot to your server:
   - In the Developer Portal, open the OAuth2 section
   - Select the "bot" scope
   - Under Bot Permissions, choose the permissions your bot needs, such as Send Messages, Read Message History, Kick Members, Ban Members, Manage Messages, and Manage Channels
   - Generate the invite link and use it to add the bot to your server
   - Bot invite guide: https://support.discord.com/hc/en-us/articles/360028717192
7. Create a .env file in the project root and add your Discord bot token:
   ```env
   DISCORD_TOKEN=YOUR_BOT_TOKEN_HERE
   ```
8. Start the bot:
   ```bash
   py bot.py
   ```

## Notes
- Keep your token private and never share your .env file.
- This project is a solid base if you want to expand it with more features later.
- Some commands require the bot to have the appropriate permissions in your server.

## Verification
The project includes a simple syntax test that can be run with:
```bash
python -m unittest discover -s tests -q
```

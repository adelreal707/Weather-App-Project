import os
import random
from typing import Dict, List, Optional

import aiohttp
import discord
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")
if not TOKEN:
    raise RuntimeError("DISCORD_TOKEN is not set. Add it to your .env file before starting the bot.")

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents, help_command=None)

warnings: Dict[int, List[str]] = {}

help_pages = [
    {
        "title": "Fun & XP Commands",
        "description": """
**!hello** - Say hello
**!meme** - Get a meme
**!joke** - Get a joke
**!profile [@User]** - Show a user's avatar
""",
    },
    {
        "title": "Moderation Commands",
        "description": """
**!ban @User [reason]** - Ban a user
**!kick @User [reason]** - Kick a user
**!mute @User [reason]** - Mute a user
**!unmute @User [reason]** - Unmute a user
**!purge [amount]** - Delete messages
**!warn @User [reason]** - Warn a user
**!viewwarnings @User** - Check warnings
**!clearwarns @User** - Clear warnings
**!slowmode [seconds]** - Set slowmode in a channel
""",
    },
]


@bot.event
async def on_ready() -> None:
    print(f"All systems are a go.. Logged in as {bot.user}")


@bot.event
async def on_message(message: discord.Message) -> None:
    if message.author == bot.user:
        return

    if "crazy" in message.content.lower():
        msg_lower = message.content.lower()
        index = msg_lower.find("crazy") + len("crazy")
        rest_of_message = message.content[index:].strip()
        reply = f"Crazy? I was crazy once... {rest_of_message}"
        await message.channel.send(reply)

    await bot.process_commands(message)


@bot.event
async def on_member_join(member: discord.Member) -> None:
    welcome_channel = discord.utils.get(member.guild.text_channels, name="general")
    if welcome_channel:
        await welcome_channel.send(f"Welcome to the server, {member.mention}! Feel free to introduce yourself.")


@bot.event
async def on_member_remove(member: discord.Member) -> None:
    farewell_channel = discord.utils.get(member.guild.text_channels, name="general")
    if farewell_channel:
        await farewell_channel.send(f"{member.mention} has left the server. We'll miss you!")


@bot.command(name="help")
async def help_command(ctx: commands.Context) -> None:
    page = 0
    message = await ctx.send(embed=discord.Embed(title=help_pages[page]["title"], description=help_pages[page]["description"], color=0x00FF00))

    await message.add_reaction("◀️")
    await message.add_reaction("▶️")

    def check(reaction: discord.Reaction, user: discord.User) -> bool:
        return user == ctx.author and str(reaction.emoji) in ["◀️", "▶️"] and reaction.message.id == message.id

    while True:
        try:
            reaction, user = await bot.wait_for("reaction_add", timeout=60.0, check=check)
            if str(reaction.emoji) == "▶️":
                page = (page + 1) % len(help_pages)
            elif str(reaction.emoji) == "◀️":
                page = (page - 1) % len(help_pages)

            new_embed = discord.Embed(title=help_pages[page]["title"], description=help_pages[page]["description"], color=0x00FF00)
            await message.edit(embed=new_embed)
            await message.remove_reaction(reaction, user)
        except Exception:
            break


@bot.command()
async def hello(ctx: commands.Context) -> None:
    await ctx.send(f"Greetings {ctx.author.mention}!")


@bot.command()
async def meme(ctx: commands.Context) -> None:
    async with aiohttp.ClientSession() as session:
        async with session.get("https://www.reddit.com/r/memes/hot.json?limit=50", headers={"User-agent": "MemeBot"}) as resp:
            if resp.status == 200:
                data = await resp.json()
                posts = data[0]["data"]["children"]
                image_posts = [p for p in posts if p["data"]["url"].endswith((".jpg", ".png", ".gif"))]

                if image_posts:
                    meme_url = random.choice(image_posts)["data"]["url"]
                    await ctx.send(meme_url)
                else:
                    await ctx.send("⚠️ No memes found at the moment. Please try again later!")
            else:
                await ctx.send(f"⚠️ API error {resp.status}")


@bot.command()
async def joke(ctx: commands.Context) -> None:
    async with aiohttp.ClientSession() as session:
        async with session.get("https://www.reddit.com/r/jokes/hot.json?limit=50", headers={"User-agent": "JokeBot"}) as resp:
            if resp.status == 200:
                data = await resp.json()
                posts = data[0]["data"]["children"]
                text_posts = [p for p in posts if not p["data"]["url"].endswith((".jpg", ".png", ".gif"))]

                if text_posts:
                    joke_post = random.choice(text_posts)["data"]
                    joke = f"**{joke_post['title']}**\n\n{joke_post['selftext']}"
                    await ctx.send(joke)
                else:
                    await ctx.send("⚠️ No jokes found at the moment. Please try again later!")
            else:
                await ctx.send(f"⚠️ API error {resp.status}")


@bot.command(aliases=["pfp", "avatar"])
async def profile(ctx: commands.Context, member: Optional[discord.Member] = None) -> None:
    member = member or ctx.author

    embed = discord.Embed(title=f"{member.name}'s Avatar", color=discord.Color.blurple())
    embed.set_image(url=member.display_avatar.url)
    embed.set_footer(text=f"Requested by {ctx.author}", icon_url=ctx.author.avatar.url)

    await ctx.send(embed=embed)


@bot.command()
@commands.has_permissions(manage_messages=True)
async def purge(ctx: commands.Context, amount: int) -> None:
    if amount <= 0:
        await ctx.send("⚠️ Please provide a number greater than 0.", delete_after=5)
        return

    deleted = await ctx.channel.purge(limit=amount)
    await ctx.send(f"Deleted {len(deleted)} message(s).", delete_after=5)


@bot.command()
@commands.has_permissions(ban_members=True)
async def ban(ctx: commands.Context, member: discord.Member, *, reason: Optional[str] = None) -> None:
    try:
        await member.ban(reason=reason)
        await ctx.send(f"{member.mention} has been banned. Reason: {reason if reason else 'No reason provided.'}")
    except discord.Forbidden:
        await ctx.send("⚠️ I do not have permission to ban this user.")
    except discord.HTTPException:
        await ctx.send("⚠️ Failed to ban the user due to an API error.")


@bot.command()
@commands.has_permissions(kick_members=True)
async def kick(ctx: commands.Context, member: discord.Member, *, reason: str = "No reason provided") -> None:
    try:
        if member == ctx.author:
            await ctx.send("❌ You can’t kick yourself!")
            return
        if member.bot:
            await ctx.send("🤖 You can’t kick another bot.")
            return

        await member.kick(reason=reason)
        await ctx.send(f"👢 {member.mention} has been kicked. Reason: {reason}")
        await member.send(f"👢 You were kicked from **{ctx.guild.name}**. Reason: {reason}")
    except discord.Forbidden:
        await ctx.send("⚠️ I don’t have permission to kick this user.")
    except discord.HTTPException:
        await ctx.send("⚠️ Something went wrong while trying to kick this user.")


@bot.command()
@commands.has_permissions(manage_messages=True)
async def warn(ctx: commands.Context, member: discord.Member, *, reason: str = "No reason provided") -> None:
    if member.bot:
        await ctx.send("🤖 You can’t warn a bot.")
        return

    warnings.setdefault(member.id, []).append(reason)
    await ctx.send(f"⚠️ {member.mention} has been warned. Reason: {reason}")
    await member.send(f"⚠️ You were warned in **{ctx.guild.name}**. Reason: {reason}")


@bot.command()
@commands.has_permissions(manage_messages=True)
async def viewwarnings(ctx: commands.Context, member: discord.Member) -> None:
    if member.id not in warnings or not warnings[member.id]:
        await ctx.send(f"✅ {member.mention} has no warnings.")
    else:
        reasons = "\n".join(f"{index + 1}. {reason}" for index, reason in enumerate(warnings[member.id]))
        await ctx.send(f"⚠️ Warnings for {member.mention}:\n{reasons}")


@bot.command()
@commands.has_permissions(mute_members=True)
async def mute(ctx: commands.Context, member: discord.Member, *, reason: Optional[str] = None) -> None:
    try:
        await member.edit(mute=True, reason=reason)
        await ctx.send(f"{member.mention} has been muted. Reason: {reason if reason else 'No reason provided.'}")
    except discord.Forbidden:
        await ctx.send("⚠️ I do not have permission to mute this user.")
    except discord.HTTPException:
        await ctx.send("⚠️ Failed to mute the user due to an API error.")


@bot.command()
@commands.has_permissions(manage_channels=True)
async def slowmode(ctx: commands.Context, seconds: int = 0) -> None:
    try:
        await ctx.channel.edit(slowmode_delay=seconds)
        if seconds == 0:
            await ctx.send("✅ Slowmode disabled.")
        else:
            await ctx.send(f"⏱ Slowmode set to {seconds} seconds.")
    except discord.Forbidden:
        await ctx.send("❌ I don’t have permission to manage this channel.")
    except discord.HTTPException:
        await ctx.send("⚠️ Something went wrong while setting slowmode.")


@bot.command()
@commands.has_permissions(mute_members=True)
async def unmute(ctx: commands.Context, member: discord.Member, *, reason: Optional[str] = None) -> None:
    try:
        await member.edit(mute=False, reason=reason)
        await ctx.send(f"{member.mention} has been unmuted. Reason: {reason if reason else 'No reason provided.'}")
    except discord.Forbidden:
        await ctx.send("⚠️ I do not have permission to unmute this user.")
    except discord.HTTPException:
        await ctx.send("⚠️ Failed to unmute the user due to an API error.")


@bot.command()
@commands.has_permissions(manage_messages=True)
async def clearwarns(ctx: commands.Context, member: discord.Member) -> None:
    if member.id in warnings:
        warnings[member.id] = []
        await ctx.send(f"✅ All warnings for {member.mention} have been cleared.")
    else:
        await ctx.send(f"✅ {member.mention} has no warnings to clear.")


@purge.error
async def purge_error(ctx: commands.Context, error: Exception) -> None:
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("⚠️ You do not have permission to use this command.", delete_after=5)
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("⚠️ Please specify the number of messages to purge.", delete_after=5)
    elif isinstance(error, commands.BadArgument):
        await ctx.send("⚠️ Please provide a valid number.", delete_after=5)


@kick.error
async def kick_error(ctx: commands.Context, error: Exception) -> None:
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("⚠️ You must mention a user to kick. Example: `!kick @User reason`")


@ban.error
async def ban_error(ctx: commands.Context, error: Exception) -> None:
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("⚠️ You must mention a user to ban. Example: `!ban @User reason`")


@warn.error
async def warn_error(ctx: commands.Context, error: Exception) -> None:
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("⚠️ You must mention a user to warn. Example: `!warn @User reason`")


@viewwarnings.error
async def viewwarnings_error(ctx: commands.Context, error: Exception) -> None:
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("⚠️ You must mention a user to view warnings. Example: `!viewwarnings @User`")


@mute.error
async def mute_error(ctx: commands.Context, error: Exception) -> None:
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("⚠️ You must mention a user to mute. Example: `!mute @User reason`")


@unmute.error
async def unmute_error(ctx: commands.Context, error: Exception) -> None:
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("⚠️ You must mention a user to unmute. Example: `!unmute @User reason`")


@slowmode.error
async def slowmode_error(ctx: commands.Context, error: Exception) -> None:
    if isinstance(error, commands.BadArgument):
        await ctx.send("⚠️ Please provide a valid number of seconds for slowmode. Example: `!slowmode 10`")


@clearwarns.error
async def clearwarns_error(ctx: commands.Context, error: Exception) -> None:
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("⚠️ You must mention a user to clear warnings. Example: `!clearwarns @User`")


if __name__ == "__main__":
    bot.run(TOKEN)


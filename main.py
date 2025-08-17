import os
import discord
from discord.ext import commands, tasks
from discord import app_commands
import asyncio
import random
from datetime import datetime, timezone, timedelta
from database import Database
from keep_alive import keep_alive

# Start keep-alive server for Replit
keep_alive()

intents = discord.Intents.all()
bot = commands.Bot(command_prefix='!', intents=intents, help_command=None)
db = Database()

# Check for Discord token
DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')
if not DISCORD_TOKEN:
    print("ERROR: DISCORD_TOKEN environment variable not set!")
    print("Please set your Discord bot token in the Secrets tab.")
    exit(1)

# Global error handler to prevent crashes
@bot.event
async def on_error(event, *args, **kwargs):
    print(f"Bot error in {event}: {args}")
    # Don't crash the bot, just log the error

COLORS = {
    'red': 0xFF0066,
    'green': 0x00FF7F,
    'blue': 0x5865F2,
    'yellow': 0xFFD700,
    'purple': 0x800080,
    'pink': 0xFF69B4,
    'orange': 0xFFAA00
}

EMOJIS = {
    'wave': '👋',
    'trophy': '🏆',
    'party': '🎉',
    'chart': '📊',
    'arrow_up': '⬆️',
    'arrow_down': '⬇️',
    'gift': '🎁',
    'tada': '🎊',
    'ticket': '🎫',
    'check': '✅',
    'cross': '❌',
    'warning': '⚠️'
}

TICKET_LINK = "https://discord.com/channels/1369990699042213918/1384085106561515560"

# Available commands for permission management
AVAILABLE_COMMANDS = [
    'invites', 'claimcheck', 'addclaims', 'removeclaims', 'leaderboard', 'syncinvites',
    'promote', 'demote', 'setstafflog', 'testwelcome',
    'gcreate', 'glist', 'gend', 'greroll', 'ping',
    'setwelcome', 'setmodlogs'
]

async def check_command_permission(interaction: discord.Interaction, command_name: str) -> bool:
    """Check if user has permission to use a command based on role permissions"""
    if interaction.user == interaction.guild.owner:
        return True

    user_role_ids = [role.id for role in interaction.user.roles]
    has_permission = await db.check_role_permission(interaction.guild.id, user_role_ids, command_name)

    if not has_permission:
        command_permissions = await db.get_command_permissions(interaction.guild.id, command_name)
        if not command_permissions:
            return True

    return has_permission

# (All your other commands and class definitions remain unchanged)

# --- Modified persistent channel commands ---
class InviteBot(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.db = db
        self.invite_cache = {}
        self.check_giveaways.start()

    # (unchanged methods skipped for brevity)

    @app_commands.command(name="setwelcome", description="Set the welcome channel")
    @app_commands.describe(channel="Channel for welcome messages")
    async def set_welcome(self, interaction: discord.Interaction, channel: discord.TextChannel):
        if not interaction.user.guild_permissions.manage_guild:
            await interaction.response.send_message("You need Manage Server permission!", ephemeral=True)
            return

        await self.db.set_welcome_channel(interaction.guild.id, channel.id)

        embed = discord.Embed(
            title=f"{EMOJIS['wave']} Welcome Channel Set",
            description=f"Welcome messages will always be sent to {channel.mention} (persistent).",
            color=COLORS['green']
        )
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="setmodlogs", description="Set the mod log channel")
    @app_commands.describe(channel="Channel for moderation logs")
    async def set_mod_logs(self, interaction: discord.Interaction, channel: discord.TextChannel):
        if not interaction.user.guild_permissions.manage_guild:
            await interaction.response.send_message("You need Manage Server permission!", ephemeral=True)
            return

        await self.db.set_mod_log_channel(interaction.guild.id, channel.id)

        embed = discord.Embed(
            title=f"{EMOJIS['check']} Mod Log Channel Set",
            description=f"Moderation logs will always be sent to {channel.mention} (persistent).",
            color=COLORS['green']
        )
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="setstafflog", description="Set the staff log channel")
    @app_commands.describe(channel="Channel for staff action logs")
    async def set_staff_log(self, interaction: discord.Interaction, channel: discord.TextChannel):
        if not interaction.user.guild_permissions.manage_guild:
            await interaction.response.send_message("You need Manage Server permission!", ephemeral=True)
            return

        await self.db.set_staff_log_channel(interaction.guild.id, channel.id)

        embed = discord.Embed(
            title=f"{EMOJIS['check']} Staff Log Channel Set",
            description=f"Staff actions will always be logged to {channel.mention} (persistent).",
            color=COLORS['green']
        )
        await interaction.response.send_message(embed=embed)

# Add the cog and run the bot
async def main():
    await bot.add_cog(InviteBot(bot))
    await bot.start(DISCORD_TOKEN)

if __name__ == "__main__":
    asyncio.run(main())

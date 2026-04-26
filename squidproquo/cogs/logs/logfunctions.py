from datetime import datetime, timezone
import discord
from discord.ext import commands
from squidproquo.database import SessionLocal
from squidproquo.models import Logger
from squidproquo.cogs.logs.logmodifications import LogModifications
from sqlalchemy import select

class LogFunctions(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    def shared_guild_ids(self, bot: commands.Bot, user: discord.User) -> set[int]:
        ids = set()
        for guild in bot.guilds:
            if guild.get_member(user.id):
                ids.add(guild.id)
        return ids

    async def send_log_to_all_guilds(self, bot: commands.Bot, user: discord.User, embed: discord.Embed):
        guild_ids = LogFunctions.shared_guild_ids(self, bot, user)
        for gid in guild_ids:
            is_active = await LogModifications.check_status(gid, "log_members")
            if is_active:
                await LogFunctions.send_log(self, embed, gid)
            else:
                print(f"{gid} doesn't have Member Logging Enabled.")
    
    async def send_log(self, embed: discord.Embed, guild_id: int):
        try:
            async with SessionLocal() as session:
                result = await session.execute(
                    select(Logger)
                    .where(
                        Logger.guild_id == guild_id
                    )
                )

                logger = result.scalars().first()

                if not logger:
                    return print(f"[{datetime.now()}] - {guild_id} doesn't have a log channel set!")
                
                if guild_id == 1:
                    return
                
                channel = self.bot.get_channel(logger.channel_id)
                if channel is None:
                    channel = await self.bot.fetch_channel(logger.channel_id)
                try:
                    await channel.send(embed=embed)
                except Exception as e:
                    print(f"[{datetime.now()}] - {e}")
        except Exception as e:
            print(e)
    
    @staticmethod
    def create_embed(title: str, color: discord.Color) -> discord.Embed:
        return discord.Embed(
            title=title,
            color=color,
            timestamp=datetime.now(timezone.utc),
        )

    def diff_overwrites(before_map, after_map):
        PERM_ATTRS = [
        "add_reactions", "administrator", "attach_files", "ban_members", "change_nickname",
        "connect", "create_instant_invite", "deafen_members", "embed_links", "external_emojis",
        "manage_channels", "manage_emojis", "manage_guild", "manage_messages", "manage_nicknames",
        "manage_permissions", "manage_roles", "manage_webhooks", "mention_everyone", "move_members",
        "mute_members", "priority_speaker", "read_messages", "read_message_history", "read_messages",
        "send_messages", "send_tts_messages", "speak", "stream", "use_application_commands",
        "use_external_emojis", "use_external_stickers", "use_slash_commands", "view_channel",
        "view_guild_insights", "view_audit_log", "view_guild"
        ]
        diffs = []
        keys = set(before_map.keys()) | set(after_map.keys())
        for target in keys:
            bo = before_map.get(target)
            ao = after_map.get(target)
            if bo is None and ao is not None:
                diffs.append((target, "added", ao))
                continue
            if bo is not None and ao is None:
                diffs.append((target, "removed", bo))
                continue
            perm_changes = {}
            for perm in PERM_ATTRS:
                bval = getattr(bo, perm, None)
                aval = getattr(ao, perm, None)
                if bval != aval:
                    perm_changes[perm] = (bval, aval)
            if perm_changes:
                diffs.append((target, "changed", perm_changes))
        return diffs

async def setup(bot: commands.Bot):
    await bot.add_cog(LogFunctions(bot))

    
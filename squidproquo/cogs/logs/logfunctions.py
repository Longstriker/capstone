from datetime import datetime, timezone
import discord
from discord.ext import commands
from squidproquo.database import SessionLocal
from squidproquo.models import Logger
from sqlalchemy import select

class LogFunctions(commands.Cog):
    def __init__(self, bot):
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
            await LogFunctions.send_log(self, embed, gid)
    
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

async def setup(bot):
    await bot.add_cog(LogFunctions(bot))

    
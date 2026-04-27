import discord
from discord.ext import commands
from squidproquo.database import SessionLocal
from squidproquo.models import Logger
from sqlalchemy import select, update

class LogModifications(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot


    @staticmethod
    async def toggle_logging(ctx: commands.Context, toggle: bool, log_type: str, display_name: str):
        async with SessionLocal() as session:
            result = await session.execute(
                select(Logger.guild_id,
                    getattr(Logger, log_type)
                )
                .where(
                    Logger.guild_id == ctx.guild.id,
                    getattr(Logger, log_type) == toggle
                )
            )
            log = result.scalar_one_or_none()
            msg = "Enabled" if toggle else "Disabled"  
            if log is None:
                await session.execute(
                    update(Logger)
                    .where(Logger.guild_id == ctx.guild.id)
                    .values(**{log_type:toggle})
                )
                await session.commit()
                return await ctx.send(f"`{display_name}` has been `{msg}` for `{ctx.guild.name}`", delete_after=15)
            return await ctx.send(f"`{display_name}` is already `{msg}` for `{ctx.guild.name}`", delete_after=15)
    

    @staticmethod
    async def check_status(guild_id: int, log_type: str) -> bool:
        async with SessionLocal() as session:
            result = await session.execute(
                select(
                    getattr(Logger, log_type)
                )
                .where(
                    Logger.guild_id == guild_id
                )
            )
            log_status = result.scalar_one_or_none()
            return log_status
    
async def setup(bot: commands.Bot):
    await bot.add_cog(LogModifications(bot))
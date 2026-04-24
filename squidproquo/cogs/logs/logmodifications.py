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
        try:
            async with SessionLocal() as session:
                result = await session.execute(
                    select(
                        Logger.guild_id,
                        getattr(Logger, log_type)
                    )
                    .where(
                        Logger.guild_id == ctx.guild.id,
                        getattr(Logger, log_type) == toggle
                    )

                )
                msg = "Enabled" if toggle else "Disabled"

                log = result.scalar_one_or_none()

                if log is None:
                    await session.execute(
                        update(Logger)
                        .where(Logger.guild_id == ctx.guild.id)
                        .values(**{log_type:toggle})
                    )
                    await session.commit()
                    return await ctx.send(f"`{display_name}` has been `{msg}` for `{ctx.guild.name}`")

                return await ctx.send(f"`{display_name}` is already `{msg}` for `{ctx.guild.name}`")
        except Exception as e:
            print(e)
    
async def setup(bot: commands.Bot):
    await bot.add_cog(LogModifications(bot))
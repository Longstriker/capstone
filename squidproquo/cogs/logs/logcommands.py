from discord.ext import commands
from squidproquo.database import SessionLocal
from squidproquo.models import Logger
from sqlalchemy import select, delete

class LogCommands(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="setlogchannel")
    @commands.has_guild_permissions(manage_channels=True)
    @commands.bot_has_guild_permissions(manage_channels=True, view_audit_log=True)
    async def set_log_channel(self, ctx):
        await ctx.message.delete(delay=1)

        async with SessionLocal() as session:
            result = await session.execute(
                select(Logger)
                .where(
                    Logger.guild_id == ctx.guild.id
                )
            )

            logger = result.scalars().first()

            if logger:
                return await ctx.send(f"[ERROR] This server already has a log channel set! \nCurrent Log Channel: https://discord.com/channels/{logger.guild_id}/{logger.channel_id}")

            session.add(Logger(
                channel_id=ctx.channel.id,
                guild_id=ctx.guild.id
            ))

            await session.commit()
            await ctx.send(f"**{ctx.channel.mention}** has been made the log channel for **{ctx.guild.name}**!")       

    @commands.command(name="dellogchannel")
    @commands.has_guild_permissions(manage_channels=True)
    @commands.bot_has_guild_permissions(manage_channels=True, view_audit_log=True)
    async def delete_log_channel(self, ctx):
        await ctx.message.delete(delay=1)

        async with SessionLocal() as session:
            result = await session.execute(
                select(Logger)
                .where(
                    (Logger.guild_id == ctx.guild.id) |
                    (Logger.channel_id == ctx.channel.id)
                )
            )

            logger = result.scalars().first()

            if logger is None:
                return await ctx.send("[ERROR] This server doesn't have a log channel configured! \nPlease use **`!setlogchannel`** to create one.")
            
            await session.execute(
                delete(Logger)
                .where(
                    (Logger.guild_id == ctx.guild.id) |
                    (Logger.channel_id == ctx.channel.id)
                )
            )

            await session.commit()

            await ctx.send(f"https://discord.com/channels/{logger.guild_id}/{logger.channel_id} is no longer the log channel. \nPlease use **`!setlogchannel`** to set a new one!")

async def setup(bot):
    await bot.add_cog(LogCommands(bot))
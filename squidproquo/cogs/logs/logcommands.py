import discord
from discord.ext import commands
from squidproquo.database import SessionLocal
from squidproquo.models import Logger
from sqlalchemy import select, delete

class LogCommands(commands.Cog):
    def __init__(self, bot: commands.Cog):
        self.bot = bot

    @staticmethod
    async def set_log_channel(ctx: commands.Context):   
        async with SessionLocal() as session:
            result = await session.execute(
                select(Logger)
                .where(
                    Logger.guild_id == ctx.guild.id
                )
            )

            logger = result.scalars().first()

            if logger:
                return await ctx.send(f"### [ERROR] This server already has a log channel set!\n-# Current Log Channel: https://discord.com/channels/{logger.guild_id}/{logger.channel_id}", delete_after=15)

            session.add(Logger(
                channel_id=ctx.channel.id,
                guild_id=ctx.guild.id,
                log_channels=True,
                log_emojis=True,
                log_members=True,
                log_messages=True,
                log_moderation=True,
                log_server=True
            ))

            await session.commit()
            await ctx.send(f"**{ctx.channel.mention}** has been made the log channel for **{ctx.guild.name}**!", delete_after=15)       

    @staticmethod
    async def delete_log_channel(ctx: commands.Context):   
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
                return await ctx.send("### [ERROR] This server doesn't have a log channel configured!\n-# Please use **`!set logchannel`** to create one.", delete_after=15)
            
            await session.execute(
                delete(Logger)
                .where(
                    (Logger.guild_id == ctx.guild.id) |
                    (Logger.channel_id == ctx.channel.id)
                )
            )

            await session.commit()
            await ctx.send(f"https://discord.com/channels/{logger.guild_id}/{logger.channel_id} is no longer the log channel. \nPlease use **`!set logchannel`** to set a new one!", delete_after=15)


async def setup(bot: commands.Bot):
    await bot.add_cog(LogCommands(bot))
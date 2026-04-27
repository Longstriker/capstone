import discord 
from discord.ext import commands
import requests
from squidproquo.database import SessionLocal
from squidproquo.models import StreamNotify
from sqlalchemy import select, delete

class StreamerNotifications(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @staticmethod
    async def add_twitch_streamer(ctx: commands.Context, streamer: str, channel: discord.TextChannel = None):
        channel = channel or ctx.channel
        streamer = streamer.lower()
        async with SessionLocal() as session:
            result = await session.execute(
                select(StreamNotify)
                .where(
                    StreamNotify.guild_id == ctx.guild.id,
                    StreamNotify.streamer == streamer       
                )
            )

            db_result = result.scalar_one_or_none()
            if db_result:
                channel = ctx.guild.get_channel(db_result.channel_id)
                return await ctx.reply(f"### [ERROR] !add streamer Error.\nThis server already has a Notification set for {db_result.streamer} ({channel.mention})", delete_after=15)

            content = requests.get(f"https://twitch.tv/{streamer}").content.decode("utf-8")
            if "isLiveBroadcast" in content:
                is_live = True
            else:
                is_live = False

            new_streamer = StreamNotify(
                channel_id=channel.id,
                guild_id=ctx.guild.id,
                streamer=streamer,
                is_live=is_live
            )
            
            session.add(new_streamer)
            await session.commit()
        await ctx.send(f"### `{streamer}'s` Live Notifications will now be sent in {channel.mention}", delete_after=15)
    
    @staticmethod
    async def list_twitch_streamers(ctx: commands.Context):
        async with ctx.channel.typing():
            async with SessionLocal() as session:
                result = await session.execute(
                    select(StreamNotify)
                    .where(StreamNotify.guild_id == ctx.guild.id)
                )
                streamers = result.scalars().all()

                if streamers is None:
                    return await ctx.reply(f"### [ERROR] Streamer Notifications Error.\nThis server doesn't have any Twitch Notifications Enabled! Use `!help add streamer` for command syntax", delete_after=15)
                
                embed = discord.Embed(
                    title="Twitch Channels",
                    color=discord.Color.purple()
                )

                stream_list = []
                for s in streamers:
                    channel = await ctx.guild.fetch_channel(s.channel_id)
                    if s.is_live is True:
                        is_live = "Live"
                    else:
                        is_live = "Offline"
                    stream_list.append(f"[{is_live}] {s.streamer} - {channel.mention}")

                streamer_list = "\n".join(stream_list)

                embed.add_field(
                    name="",
                    value=streamer_list
                )
            await ctx.reply(embed=embed)
    
    @staticmethod
    async def delete_twitch_streamer(ctx: commands.Context, streamer: str):
        async with SessionLocal() as session:
            result = await session.execute(
                select(StreamNotify)
                .where(
                    StreamNotify.guild_id == ctx.guild.id,
                    StreamNotify.streamer == streamer
                )
            )

            stream_notify = result.scalar_one_or_none()

            if stream_notify is None:
                return await ctx.reply(f"### [ERROR] `!delete streamer` Error.\n-# `{streamer}` doesn't exist! Use `!list streamers` for available Streamers!", delete_after=15)

            await session.execute(
                delete(StreamNotify)
                .where(
                    StreamNotify.guild_id == ctx.guild.id,
                    StreamNotify.streamer == streamer
                )
            )
            await session.commit()
            channel = await ctx.guild.fetch_channel(stream_notify.channel_id)
        await ctx.send(f"### `{streamer}` Live Notifications have been removed from {channel.mention}", delete_after=15)


async def setup(bot: commands.Bot):
    await bot.add_cog(StreamerNotifications(bot))
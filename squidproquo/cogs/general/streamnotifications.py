import discord 
from discord.ext import commands
import requests
from squidproquo.database import SessionLocal
from squidproquo.models import StreamNotify
from sqlalchemy import select, delete


class StreamerNotifications(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.command(name="addstreamer")
    @commands.has_guild_permissions(manage_channels=True)
    @commands.bot_has_guild_permissions(send_messages=True)
    async def add_twitch_streamer(self, ctx: commands.Context, streamer: str, channel: discord.TextChannel = None):
        channel = channel or ctx.channel
        streamer = streamer.lower()
        async with ctx.channel.typing():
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
                    return await ctx.reply(f"### [ERROR] !addstreameer Error.\nThis server already has a Notification set for {db_result.streamer} ({channel.mention})")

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
    
    @commands.command(name="liststreamers")
    @commands.has_guild_permissions(manage_channels=True)
    @commands.bot_has_guild_permissions(send_messages=True)
    async def list_twitch_streamers(self, ctx: commands.Context):
        async with ctx.channel.typing():
            async with SessionLocal() as session:
                result = await session.execute(
                    select(StreamNotify)
                    .where(StreamNotify.guild_id == ctx.guild.id)
                )
                streamers = result.scalars().all()

                if streamers is None:
                    return await ctx.reply(f"### [ERROR] Twitch Error.\nThis server doesn't have any Twitch Notifications Enabled! Use `!help twitch` for command syntax")
                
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
    
    @commands.command(name="delstreamer")
    @commands.has_guild_permissions(manage_channels=True)
    @commands.bot_has_guild_permissions(send_messages=True)
    async def delete_twitch_streamer(self, ctx: commands.Context, streamer: str):
        async with ctx.channel.typing():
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
                    return await ctx.reply(f"### [ERROR] !delstreamer Error.\n-# `{streamer}` doesn't exist! Use `!liststreamers` for available Streamers!", delete_after=15)

                await session.execute(
                    delete(StreamNotify)
                    .where(
                        StreamNotify.guild_id == ctx.guild.id,
                        StreamNotify.streamer == streamer
                    )
                )
                await session.commit()
            
            await ctx.send(f"### `{streamer}` has been removed from Live Notifications", delete_after=15)

    @add_twitch_streamer.error
    @list_twitch_streamers.error
    @delete_twitch_streamer.error
    async def role_errors(self, ctx: commands.Context, error: discord.DiscordException):
        async with ctx.channel.typing():
            if isinstance(error, commands.MissingPermissions):
                await ctx.message.delete(delay=5)
                await ctx.reply("### [ERROR] Access Denied.\n-# You don't have permission to modify Streamer Notifications.", delete_after=15)
            elif isinstance(error, commands.BadArgument) or isinstance(error, commands.MissingRequiredArgument):
                await ctx.message.delete(delay=5)
                await ctx.reply("### [ERROR] Incorrect Syntax.\n-# Use '!help streamers' for command syntax!", delete_after=15)
            else:
                print(error)


async def setup(bot: commands.Bot):
    await bot.add_cog(StreamerNotifications(bot))
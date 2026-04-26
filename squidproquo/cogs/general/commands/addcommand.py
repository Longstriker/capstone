import discord
from discord.ext import commands
from squidproquo.cogs.general.streamnotifications import StreamerNotifications

class AddCommand(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.command(name="add")
    @commands.has_guild_permissions(manage_guild=True)
    @commands.has_permissions(send_messages=True)
    async def add_command(self, ctx: commands.Context, *args):
        try:
            if not args:
                return await ctx.send("### [ERROR] !add Error.\n-# No Arguments. Use `!help add` to get command syntax.")
            
            if "streamer" in args[0]:
                if len(args) == 1:
                    return await ctx.send("### [ERROR] !add error.\n-# No Enough Arguments. Use `!help add` to get command syntax.")
                if len(args) == 2:
                    streamer = args[1]
                    return await StreamerNotifications.add_twitch_streamer(ctx, streamer, ctx.channel)
                if len(args) == 3:
                    streamer = args[1]
                    channel_mention = args[2]
                    #if channel mentioned
                    if "<" in channel_mention:
                        try:
                            channel_id = int(channel_mention.lstrip("<#").rstrip(">"))
                        except Exception:
                            return await ctx.send("### [ERROR] !add Error.\n-# Invalid Channel. Please tag a real channel, Example: `#general`.")
                    #if used channel id
                    else:
                        try:
                            channel_id = int(channel_mention)
                        except Exception:
                            return await ctx.send("### [ERROR] !add Error.\n-# Invalid Channel. Please tag a real channel, Example: `#general`.")
                    channel = await ctx.guild.fetch_channel(channel_id)
                    if channel is None:
                        channel = ctx.guild.get_channel(channel_id)
            
                    return await StreamerNotifications.add_twitch_streamer(ctx, streamer, channel)
                if len(args) > 3:
                    return await ctx.send("### [ERROR] !add Error.\n-# Bad Arguments. Use `!help add` to get command syntax.")
                
            elif "signup" in args[0]:
                await ctx.send("WE ARE ADDING SIGNUPS")
            elif "role" in args[0]:
                await ctx.send("WE ARE ADDING ROLES")
            else:
                await ctx.send("### [ERROR] !add Error.\n-# Use `!help add` to get command syntax!")

        except Exception as e:
            print(e)

    @add_command.error
    async def add_error(self, ctx: commands.Context, error: discord.DiscordException):
        async with ctx.channel.typing():
            if isinstance(error, commands.MissingPermissions):
                await ctx.message.delete(delay=5)
                await ctx.reply("### [ERROR] Access Denied.\n-# You don't have permission to modify Streamer Notifications.", delete_after=15)
            else:
                print(error)

async def setup(bot: commands.Bot):
    await bot.add_cog(AddCommand(bot))
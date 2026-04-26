import discord
from discord.ext import commands
from squidproquo.cogs.general.streamnotifications import StreamerNotifications

class AddCommand(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.command(name="add")
    async def add_command(self, ctx: commands.Context, *args):
        try:
            if not args:
                return await ctx.send("### [ERROR] !add Error.\n-# No Arguments. Use `!help add` to get command syntax.")
            
            print(len(args))
            


            if "streamer" in args[0]:
                if len(args) == 1:
                    return await ctx.send("### [ERROR] !add error.\n-# No Enough Arguments. Use `!help add` to get command syntax.")
                if len(args) == 2:
                    streamer = args[1]
                    return await StreamerNotifications.add_twitch_streamer(self, ctx, streamer, ctx.channel)
                if len(args) == 3:
                    streamer = args[1]
                    channel_mention = args[2]
                    print(channel_mention)
                    if "<" in channel_mention:
                        try:
                            print("got channel based on mention")
                            channel_id = int(channel_mention.lstrip("<#").rstrip(">"))
                        except Exception:
                            return await ctx.send("### [ERROR] !add Error.\n-# Invalid Channel. Please tag a real channel, Example: `#general`.")
                        print("removed brakcets")
                    else:
                        try:
                            print("got channel based on ID")
                            channel_id = int(channel_mention)
                        except Exception:
                            return await ctx.send("### [ERROR] !add Error.\n-# Invalid Channel. Please tag a real channel, Example: `#general`.")
                    print("channel id set")
                    channel = await ctx.guild.fetch_channel(channel_id)
                    if channel is None:
                        channel = ctx.guild.get_channel(channel_id)
                
                    print("channel fetched")
                    print("sent to stream noti")
                    return await StreamerNotifications.add_twitch_streamer(self, ctx, streamer, channel)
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


async def setup(bot: commands.Bot):
    await bot.add_cog(AddCommand(bot))
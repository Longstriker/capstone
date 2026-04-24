import discord
from discord.ext import commands
import squidproquo
from .streamnotifications import StreamerNotifications
from squidproquo.cogs.logs.logmodifications import LogModifications
from squidproquo.models import Logger


class TestCommands(commands.Cog):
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
    
    @commands.command(name="edit")
    async def edit_command(self, ctx: commands.Context, *args):
        try:
            async with ctx.channel.typing():
                if not args:
                    #TODO
                    return await ctx.send("ERROR")
                
                if "log" in args[0]:
                    if len(args) == 1:
                        #TODO
                        return await ctx.send("NOT ENOUGH ARGUMENTS")
                    if len(args) == 2:
                        #TODO
                        return await ctx.send("NOT ENOUGH ARGUMENTS!!")
                    if len(args) == 3:
                        arg = str(args[2])
                        if arg.lower() == "on" or arg.lower() == "true":
                            toggle = True
                        elif arg.lower() == "off" or arg.lower() == "false":
                            toggle = False
                        else:    
                            #TODO
                            return await ctx.send(f"ERROR USE ON OR OFF NOT {arg}")
                        
                        if "channel" in args[1]:                            
                            if toggle is not None:
                                await LogModifications.toggle_logging(ctx, toggle, "log_channels", "Channel Logging")
                        
                        elif "emoji" in args[1]:                           
                            if toggle is not None:
                                await LogModifications.toggle_logging(ctx, toggle, "log_emojis", "Emoji Logging")

                        elif "member" in args[1]:
                            if toggle is not None:
                                await LogModifications.toggle_logging(ctx, toggle, "log_members", "Member Logging")

                        elif "message" in args[1]:
                            if toggle is not None:
                                await LogModifications.toggle_logging(ctx, toggle, "log_messages", "Message Logging")

                        elif "mod" in args[1]:
                            if toggle is not None:
                                await LogModifications.toggle_logging(ctx, toggle, "log_moderation", "Moderation Logging")

                        elif "server" in args[1]:
                            if toggle is not None:
                                await LogModifications.toggle_logging(ctx, toggle, "log_server", "Server Logging")

                        else:
                            #TODO
                            print("nope")
                            
                    if len(args) > 3:
                        #TODO
                        return await ctx.send("TOO MANY ARGUMENTS")
        except Exception as e:
            print(e)



async def setup(bot: commands.Bot):
    await bot.add_cog(TestCommands(bot))
import discord
from discord.ext import commands
from squidproquo.cogs.logs.logcommands import LogCommands
from squidproquo.cogs.general.streamnotifications import StreamerNotifications

class DeleteCommand(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
    
    @commands.command(name="delete")
    @commands.has_guild_permissions(manage_channels=True)
    @commands.bot_has_guild_permissions(send_messages=True)
    async def delete_command(self, ctx: commands.Context, *args):
        async with ctx.channel.typing():
            # if !delete
            if not args:
                #TODO
                await ctx.send("ERROR")
            
            # if !delete *log*
            if "log" in args[0]:
                return await LogCommands.delete_log_channel(ctx)
            
            # if !delete *streamer*
            if "streamer" in args[0]:
                if len(args) == 2:
                    streamer = args[1]
                    return await StreamerNotifications.delete_twitch_streamer(ctx, streamer)
                else:
                    #TODO - UPDATE MESSAGE
                    return await ctx.send("ERROR")

            # if !delete (anything)
            else:
                #TODO
                await ctx.send("ERROR")
    
    @delete_command.error
    async def delete_error(self, ctx: commands.Context, error: discord.DiscordException):
        async with ctx.channel.typing():
            if isinstance(error, commands.MissingPermissions):
                await ctx.message.delete(delay=5)
                await ctx.reply("### [ERROR] Access Denied.\n-# You don't have permission to modify this setting!", delete_after=15)
            else:
                raise error


async def setup(bot: commands.Bot):
    await bot.add_cog(DeleteCommand(bot))
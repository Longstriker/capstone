import discord
from discord.ext import commands
from squidproquo.cogs.logs.logcommands import LogCommands

class SetCommand(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.command(name="set")
    @commands.has_guild_permissions(manage_guild=True)
    @commands.bot_has_guild_permissions(send_messages=True)
    async def set_command(self, ctx: commands.Context, *args):
        async with ctx.channel.typing():
            # if !set
            if not args:
                #TODO
                await ctx.send("ERROR")
            # if !set log
            if "log" in args[0]:
                return await LogCommands.set_log_channel(ctx)
            
            # if !set (anything)
            else:
                #TODO
                await ctx.send("ERROR")
    
    @set_command.error
    async def set_errro(self, ctx: commands.Context, error: discord.DiscordException):
        async with ctx.channel.typing():
            if isinstance(error, commands.MissingPermissions):
                await ctx.message.delete(delay=5)
                await ctx.reply("### [ERROR] Access Denied.\n-# You don't have permission to modify a Log Channel.", delete_after=15)
            else:
                raise error


async def setup(bot: commands.Bot):
    await bot.add_cog(SetCommand(bot))
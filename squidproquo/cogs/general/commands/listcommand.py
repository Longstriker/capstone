import discord
from discord.ext import commands

class ListCommand(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
    
    @commands.command(name="list")
    @commands.has_guild_permissions(manage_guild=True)
    @commands.bot_has_guild_permissions(send_messages=True)
    async def list_command(self, ctx: commands.Context, *args):
        pass


async def setup(bot: commands.Bot):
    await bot.add_cog(ListCommand(bot))
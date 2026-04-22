import discord
from discord.ext import commands

class Purge(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
    
    @commands.command(name='purge')
    @commands.has_guild_permissions(manage_messages=True)
    @commands.bot_has_guild_permissions(manage_messages=True)
    async def purge(self, ctx: commands.Context, amount: int = 5):
        async with ctx.channel.typing():
            await ctx.message.delete(delay=5)
            
            if amount <= 0:
                return await ctx.reply("### [ERROR] !purge Error.\n-# Please specify a number above 0!", delete_after=15)
                
            if amount > 100:
                return await ctx.reply("### [ERROR] !purge Error.\n-# You can only delete up to 100 messages at once!", delete_after=15)
                
            deleted = await ctx.channel.purge(limit=amount + 1)
            self.bot.dispatch("purge", ctx.channel, ctx.author, (len(deleted) - 1))
            await ctx.send(f'Successfully deleted {len(deleted) - 1} messages.', delete_after=15)
    
    @purge.error
    async def purge_error(self, ctx: commands.Context, error: discord.DiscordException):
        async with ctx.channel.typing():
            if isinstance(error, commands.MissingPermissions):
                await ctx.message.delete(delay=5)
                await ctx.reply("### [ERROR] Access Denied.\n-# You don't have permission to Purge Messages.", delete_after=15)
            if isinstance(error, commands.BadArgument):
                await ctx.message.delete(delay=5)
                await ctx.reply("### [ERROR] Incorrect Syntax.\n-# Use `!help moderation` for command syntax", delete_after=15)

async def setup(bot: commands.Bot):
    await bot.add_cog(Purge(bot))
import discord
from discord.ext import commands

class Kick(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
    
    @commands.command(name="kick")
    @commands.has_guild_permissions(kick_members=True)
    @commands.bot_has_guild_permissions(kick_members=True)
    async def kick(self, ctx: commands.Context, member: discord.Member, *, reason: str = "No reason provided"): 
        async with ctx.channel.typing():
            await ctx.message.delete(delay=5)
            
            if member == ctx.author:
                return await ctx.reply("### [ERROR] !kick Error.\n-# You can't kick yourself.", delete_after=15)
                
            if member.top_role >= ctx.author.top_role and ctx.author.id != ctx.guild.owner_id:
                return await ctx.reply("### [ERROR] !kick Error.\n-# You cannot kick someone with a higher or equal rank!", delete_after=15)
                
            await member.kick(reason=reason)
            self.bot.dispatch("mod_kick", ctx.guild, member, ctx.author, reason)
            await ctx.reply(f"{member} has been kicked!", delete_after=15)

    @kick.error
    async def kick_error(self, ctx: commands.Context, error: discord.DiscordException):
        async with ctx.channel.typing():
            if isinstance(error, commands.MissingPermissions):
                await ctx.message.delete(delay=5)
                await ctx.reply("### [ERROR] Access Denied.\n-# You don't have permission to Kick Users.", delete_after=15)
            elif isinstance(error, commands.BadArgument) or isinstance(error, commands.MissingRequiredArgument):
                await ctx.message.delete(delay=5)
                await ctx.reply("### [ERROR] Incorrect Syntax.\n-# Use `!help moderation` for command syntax!", delete_after=15)
            else:
                raise error

async def setup(bot: commands.Bot):
    await bot.add_cog(Kick(bot))
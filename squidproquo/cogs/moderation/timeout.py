import discord
import datetime
from discord.ext import commands

class Timeout(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
    
    @commands.command(name="mute")
    @commands.has_permissions(moderate_members=True)
    @commands.bot_has_permissions(moderate_members=True)
    async def timeout(self, ctx: commands.Context, member: discord.Member, seconds: int = 300, *, reason: str = "No reason provided"): 
        async with ctx.channel.typing():
            await ctx.message.delete(delay=5)
    
            if seconds >= 2419198:
                return await ctx.reply("### [ERROR] Mute Error.\n-# You can't mute someone out for longer than 28 days. (2419198 Seconds)", delete_after=15)
                
            if member == ctx.author:
                return await ctx.reply("### [ERROR] Mute Error.\n-# You can't mute yourself.", delete_after=15)
                
            if member.top_role >= ctx.author.top_role and ctx.author.id != ctx.guild.owner_id:
                return await ctx.reply("### [ERROR] Mute Error.\n-# You cannot mute someone with a higher or equal rank!", delete_after=15)
                
            await member.timeout(datetime.timedelta(seconds=seconds), reason=reason)
            self.bot.dispatch("mod_timeout", ctx.guild, member, ctx.author, reason)
            await ctx.reply(f"{member} has been timed out for {seconds} seconds!", delete_after=15)

    @commands.command(name="unmute")
    @commands.has_permissions(moderate_members=True)
    @commands.bot_has_permissions(moderate_members=True)
    async def untimeout(self, ctx: commands.Context, member: discord.Member, *, reason: str = "User has been untimed out"):
        async with ctx.channel.typing():
            await ctx.message.delete(delay=5)
    
            if member == ctx.author:
                return await ctx.reply("### [ERROR] Unmute Error.\nYou can't unmute yourself.", delete_after=15)
                
            await member.timeout(None, reason=reason)
            self.bot.dispatch("mod_untimeout", ctx.guild, member, ctx.author, reason)
            await ctx.reply(f"{member} has been untimed out!", delete_after=15)

    @timeout.error
    async def timeout_error(self, ctx: commands.Context, error: discord.DiscordException):
        if isinstance(error, commands.MissingPermissions):
            await ctx.message.delete(delay=5)
            await ctx.reply("### [ERROR] Access Denied.\n-# You don't have permission to Mute Users!", delete_after=15)
        elif isinstance(error, commands.BadArgument) or isinstance(error, commands.MissingRequiredArgument):
            await ctx.message.delete(delay=5)
            await ctx.reply("### [ERROR] Incorrect Syntax.\n-# Use `!help moderation` for command syntax!", delete_after=15)
        else:
            raise error
    
    @untimeout.error
    async def unmute_error(self, ctx: commands.Context, error: discord.DiscordException):
        async with ctx.channel.typing():
            if isinstance(error, commands.MissingPermissions):
                await ctx.message.delete(delay=5)
                await ctx.reply("### [ERROR] Access Denied.\n-# You don't have permission to Unmute Users!", delete_after=15)
            elif isinstance(error, commands.BadArgument) or isinstance(error, commands.MissingRequiredArgument):
                await ctx.message.delete(delay=5)
                await ctx.reply("### [ERROR] Incorrect Syntax.\n-# Use `!help moderation` for command syntax!")
            else:
                raise error


async def setup(bot):
    await bot.add_cog(Timeout(bot))
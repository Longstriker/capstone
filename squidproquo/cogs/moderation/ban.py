import discord
from discord.ext import commands

class Ban(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
    
    @commands.command(name='ban')
    @commands.has_guild_permissions(ban_members=True)
    @commands.bot_has_guild_permissions(ban_members=True)
    async def ban(self, ctx: commands.Context, member: discord.Member, *, reason: str = "No reason provided"):
        async with ctx.channel.typing():
            await ctx.message.delete(delay=5)
            
            if member == ctx.author:
                return await ctx.reply("### [ERROR] Ban Error.\n-# You can't ban yourself.", delete_after=15)
            
            if member.top_role >= ctx.author.top_role and ctx.author.id != ctx.guild.owner_id:
                return await ctx.reply("### [ERROR] Ban Error.\n-# You cannot ban someone with a higher or equal rank!", delete_after=15)
            
            await member.ban(reason=reason)
            self.bot.dispatch("mod_ban", ctx.guild, member, ctx.author, reason)
            await ctx.reply(f"{member} has been banned!", delete_after=15)

    @commands.command(name='unban')
    @commands.has_guild_permissions(ban_members=True)
    @commands.bot_has_guild_permissions(ban_members=True)
    async def unban(self, ctx: commands.Context, *, member_id: int):
        async with ctx.channel.typing():
            await ctx.message.delete(delay=5)
            length = len(str(member_id))
            if length < 17 or length > 20:
                return await ctx.reply(f"### [ERROR] Unban Error.\n{member_id} is not a valid User ID.", delete_after=15)
                    
            user = await self.bot.fetch_user(member_id)
            if user is None:
                user = await self.bot.get_user(member_id)
            try:
                await ctx.guild.fetch_ban(user)
            except discord.NotFound:
                return await ctx.reply(f"### [ERROR] Unban Error.\n-# {user} is not banned.", delete_after=15)
                
    
            await ctx.guild.unban(user)
            self.bot.dispatch("mod_unban", ctx.guild, user, ctx.author)
            await ctx.reply(f"{user} has been unbanned.", delete_after=15)
    
    @ban.error
    async def ban_error(self, ctx: commands.Context, error: discord.DiscordException):
        async with ctx.channel.typing():
            if isinstance(error, commands.MissingPermissions):
                await ctx.message.delete(delay=5)
                await ctx.reply("### [ERROR] Access Denied.\n-# You don't have permission to Ban Users.", delete_after=15)
            elif isinstance(error, commands.BadArgument) or isinstance(error, commands.MissingRequiredArgument):
                await ctx.message.delete(delay=5)
                await ctx.reply("### [ERROR] Incorrect Syntax.\n-# Use `!help moderation` for command syntax!", delete_after=15)
            else:
                raise error

    @unban.error
    async def unban_error(self, ctx: commands.Context, error: discord.DiscordException):
        async with ctx.channel.typing():
            if isinstance(error, commands.MissingPermissions):
                await ctx.message.delete(delay=5)
                await ctx.reply("### [ERROR] Access Denied.\n-# You don't have permission to Unban Users.", delete_after=15)
            elif isinstance(error, commands.BadArgument) or isinstance(error, commands.MissingRequiredArgument):
                await ctx.message.delete(delay=5)
                await ctx.reply("### [ERROR] Incorrect Syntax.\n-# Use `!help moderation` for command syntax!", delete_after=15)
            else:
                raise error


async def setup(bot):
    await bot.add_cog(Ban(bot))
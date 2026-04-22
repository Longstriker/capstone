import discord
from random import randint
from discord.ext import commands

class General(commands.Cog):
    def __init__ (self, bot: commands.Bot):
        self.bot = bot
    
    @commands.command(name='ping')
    async def ping(self, ctx: commands.Context):
        async with ctx.channel.typing():
            latency = round(self.bot.latency * 1000)
            await ctx.send(f'Latency {latency}ms')
    
    @commands.command(name='userinfo')
    async def userinfo(self, ctx: commands.Context, member: discord.Member = None):
        async with ctx.channel.typing():
            member = member or ctx.author
    
            embed = discord.Embed(
                title=f"User Info - {member.display_name}",
                color=discord.Color.blue()
            )
    
            embed.set_thumbnail(url=member.display_avatar.url)
            embed.add_field(name="Username", value=str(member), inline=True)
            embed.add_field(name="ID", value=member.id, inline=True)
            embed.add_field(name="Joined Server", value=member.joined_at.strftime("%Y-%m-%d"), inline=True)
            embed.add_field(name="Account Created", value=member.created_at.strftime("%Y-%m-%d"), inline=True)
    
            await ctx.send(embed=embed)
    
    @commands.command(name="roll")
    async def roll(self, ctx: commands.Context, limit: int = 100, amount: int = 1):
        async with ctx.channel.typing():
            if amount == 0:
                return await ctx.reply("Amount must be higher than 0!")
            reply = []
            for n in range(amount):
                random = randint(1, limit)
                if amount == 1:
                    reply.append(f"{ctx.author.display_name} rolls **{random}** out of **1 - {limit}**")
                else:
                    reply.append(f"{ctx.author.display_name} rolls **{random}** out of **1 - {limit}** (*Dice {n + 1}*)")
    
            await ctx.send("\n".join(reply))    

    @userinfo.error
    async def userinfo_error(self, ctx: commands.Context, error: discord.DiscordException):
        async with ctx.channel.typing():
            if isinstance(error, commands.BadArgument):
                await ctx.message.delete(delay=5)
                await ctx.reply("### [ERROR] Incorrect Syntax.\n-# Use `!help general` for command syntax!", delete_after=15)
            else:
                raise error
    
    @roll.error
    async def roll_error(self, ctx: commands.Context, error: discord.DiscordException):
        async with ctx.channel.typing():  
            if isinstance(error, commands.BadArgument):
                await ctx.message.delete(delay=5)
                await ctx.reply("### [ERROR] Incorrect Syntax.\n-# Use `!help general` for command syntax!", delete_after=15) 
            else:
                raise error
        

async def setup(bot: commands.Bot):
    await bot.add_cog(General(bot))
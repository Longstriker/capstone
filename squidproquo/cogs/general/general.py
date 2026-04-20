import discord
from random import randint
from discord.ext import commands

class General(commands.Cog):
    def __init__ (self, bot):
        self.bot = bot
    
    @commands.command(name='ping', help='Check bot latency')
    async def ping(self, ctx: commands.Context):
        latency = round(self.bot.latency * 1000)
        await ctx.send(f'Latency {latency}ms')
    
    @commands.command(name='userinfo', help='Get information about a user')
    async def userinfo(self, ctx: commands.Context, member: discord.Member = None):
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
    
    @commands.command(name="roll", help="Roles x Amount of Dice x Times")
    async def roll(self, ctx: commands.Context, limit: int = 100, amount: int = 1):
        if amount == 0:
            return await ctx.reply("Amount must be higher than 0!")
        reply = []
        for n in range(amount):
            random = randint(0, limit)
            if amount == 1:
                reply.append(f"{ctx.author.display_name} rolls **{random}** out of **0 - {limit}**")
            else:
                reply.append(f"{ctx.author.display_name} rolls **{random}** out of **0 - {limit}** (*Dice {n + 1}*)")

        await ctx.send("\n".join(reply))       
        
        
async def setup(bot):
    await bot.add_cog(General(bot))
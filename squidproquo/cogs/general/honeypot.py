import discord
from discord.ext import commands
from squidproquo.database import SessionLocal
from squidproquo.models import HoneyPot
from sqlalchemy import select, delete

class HoneyPotCmdsListener(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
    
    @staticmethod
    async def create_honeypot(ctx: commands.Context):
        await ctx.message.delete(delay=5)
        
        embed = discord.Embed(
                title="Honeypot Channel",
                description="This channel is a Honeypot Channel meant to ban spam bots",
                color=discord.Color.red()
            )
        
        msg = await ctx.send(embed=embed) 

        async with SessionLocal() as session:
            session.add(HoneyPot(
                message_id=msg.id,
                channel_id=ctx.channel.id,
                guild_id=ctx.guild.id
            ))

            await session.commit()
    
    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot:
            return
        
        async with SessionLocal() as session:
            result = await session.execute(
                select(HoneyPot)
                .where(
                    HoneyPot.channel_id == message.channel.id,
                    HoneyPot.guild_id == message.guild.id
                )
            )

            honeypotted = result.scalar_one_or_none()

            if honeypotted:
                guild = message.guild
                dumbass = message.author
                reason = "This user fell for the honeypot"
                bot = await guild.fetch_member(self.bot.user.id)

                if dumbass.top_role < bot.top_role:
                    await dumbass.ban(reason=reason)
                    print(f"{dumbass.name} ban")
                    self.bot.dispatch("mod_ban", guild, dumbass, bot, reason)
                    await message.channel.send(f"{dumbass.mention} is a dumbass", delete_after=3600)

    @staticmethod
    async def delete_honeypot(ctx: commands.Context):
        async with SessionLocal() as session:
            result = await session.execute(
                select(HoneyPot)
                .where(
                    HoneyPot.channel_id == ctx.channel.id,
                    HoneyPot.guild_id == ctx.guild.id
                )
            )

            honeypot = result.scalars().first()

            if not honeypot:
                return await ctx.reply("### [ERROR] Honeypot Error.\n-# There is no honeypot in this channel!", delete_after=15)
            
            channel = ctx.guild.get_channel(honeypot.channel_id)
            if channel is None:
                channel = ctx.guild.fetch_channel(honeypot.channel_id)
            
            msg = await channel.fetch_message(honeypot.message_id)

            await session.execute(
                delete(HoneyPot)
                .where(
                    HoneyPot.channel_id == ctx.channel.id,
                    HoneyPot.guild_id == ctx.guild.id
                )
            )

            await session.commit()
            await msg.delete()
            await ctx.send(f"### [INFO] Honeypot has been deleted!", delete_after=15)


async def setup(bot: commands.Bot):
    await bot.add_cog(HoneyPotCmdsListener(bot))
import discord
from discord.ext import commands
from squidproquo.database import SessionLocal
from squidproquo.models import HoneyPot
from sqlalchemy import select, delete

class HoneyPotCmdsListener(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.command(name="createhoneypot")
    @commands.has_guild_permissions(manage_channels=True, ban_members=True, manage_guild=True)
    @commands.bot_has_guild_permissions(ban_members=True, send_messages=True, manage_channels=True)
    async def create_honeypot(self, ctx):
        await ctx.message.delete(delay=1)
        
        embed = discord.Embed(
                title="Honeypot Channel",
                description="This channel is a Honeypot Channel meant to ban scam bots. If you type in this channel you will be banned, and admins won't uban you.",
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
    async def on_message(self, message):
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
                bot = await self.bot.fetch_user(self.bot.user.id)
                reason = "This user fell for the honeypot"
                try:
                    await dumbass.ban(reason=reason)
                    await message.channel.send(f"<@dumbass> is a dumbass")
                    self.bot.dispatch("mod_ban", guild, dumbass, bot, reason)
                except Exception as e:
                    print(e)

    @commands.command(name="delhoneypot")
    @commands.has_guild_permissions(manage_channels=True, ban_members=True, manage_guild=True)
    @commands.bot_has_guild_permissions(manage_messages=True)
    async def delete_honeypot(self, ctx):
        await ctx.message.delete(delay=1)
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
                return await ctx.reply("There is no honeypot in this channel!", delete_after=5)
            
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
            await ctx.send(f"Honeypot has been delete!", delete_after=5)

async def setup(bot):
    await bot.add_cog(HoneyPotCmdsListener(bot))
import discord
from discord.ext import commands
from squidproquo.database import SessionLocal
from squidproquo.models import HoneyPot
from sqlalchemy import select, delete

class HoneyPotCmdsListener(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
    
    @commands.command(name="createhoneypot")
    @commands.has_guild_permissions(manage_channels=True, ban_members=True, manage_guild=True)
    @commands.bot_has_guild_permissions(ban_members=True, send_messages=True, manage_channels=True)
    async def create_honeypot(self, ctx: commands.Context):
        async with ctx.channel.typing():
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
                bot = await self.bot.fetch_user(self.bot.user.id)
                reason = "This user fell for the honeypot"
                
                if dumbass.top_role < bot.top_role:
                    await dumbass.ban(reason=reason)
                    self.bot.dispatch("mod_ban", guild, dumbass, bot, reason)
                    await message.channel.send(f"{dumbass.mention} is a dumbass", delete_after=3600)

    @commands.command(name="delhoneypot")
    @commands.has_guild_permissions(manage_channels=True, ban_members=True, manage_guild=True)
    @commands.bot_has_guild_permissions(manage_messages=True)
    async def delete_honeypot(self, ctx: commands.Context):
        async with ctx.channel.typing():
            await ctx.message.delete(delay=5)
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
    
    @create_honeypot.error
    async def create_honeypot_error(self, ctx: commands.Context, error: discord.DiscordException):
        async with ctx.channel.typing():
            if isinstance(error, commands.MissingPermissions):
                await ctx.message.delete(delay=5)
                await ctx.reply("### [ERROR] Access Denied.\n-# You don't have permission to create a Honeypot.", delete_after=15)
            else:
                raise error
    
    @delete_honeypot.error
    async def delete_honeypot_error(self, ctx: commands.Context, error: discord.DiscordException):
        async with ctx.channel.typing():
            if isinstance(error, commands.MissingPermissions):
                await ctx.message.delete(delay=5)
                await ctx.reply("### [ERROR] Access Denied.\n-# You don't have permission to delete a Honeypot.", delete_after=15)

async def setup(bot: commands.Bot):
    await bot.add_cog(HoneyPotCmdsListener(bot))
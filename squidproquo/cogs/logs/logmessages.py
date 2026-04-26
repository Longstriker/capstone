import discord
from discord.ext import commands
from squidproquo.cogs.logs.logfunctions import LogFunctions
from squidproquo.cogs.logs.logmodifications import LogModifications

class LogMessages(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
    
    @commands.Cog.listener()
    async def on_message_edit(self, before: discord.Message, after: discord.Message):
        is_active = await LogModifications.check_status(after.guild.id, "log_messages")
        if is_active:        
            if before.author.bot or not before.guild:
                return
            if before.content == after.content:
                return
            
            embed = LogFunctions.create_embed("Message Edited", discord.Color.blue())
            embed.add_field(name="Author", value=f"{before.author.mention} (`{before.author}`)", inline=True)
            embed.add_field(name="Channel", value=before.channel.mention, inline=True)
            embed.add_field(name="Before", value=before.content[:1024] or "*empty*", inline=False)
            embed.add_field(name="After", value=after.content[:1024] or "*empty*", inline=False)
            embed.add_field(name="Jump", value=f"[Go to message]({after.jump_url})", inline=False)
            embed.set_footer(text=f"Message ID: {before.id}")
            await LogFunctions.send_log(self, embed, after.guild.id)
        else:
            return print(f"{after.guild.id} doesn't have Message Logging Enabled.")

    @commands.Cog.listener()
    async def on_message_delete(self, message: discord.Message):
        is_active = await LogModifications.check_status(message.guild.id, "log_messages")
        if is_active:
            if message.author.bot or not message.guild:
                return
            if message.content.startswith(tuple(await self.bot.get_prefix(message))):
                return
            embed = LogFunctions.create_embed("Message Deleted", discord.Color.red())
            embed.add_field(name="Author", value=f"{message.author.mention} (`{message.author}`)", inline=True)
            embed.add_field(name="Channel", value=message.channel.mention, inline=True)
            if message.content:
                embed.add_field(name="Content", value=message.content[:1024], inline=False)
            if message.attachments:
                embed.add_field(
                    name="Attachments",
                    value="\n".join(a.filename for a in message.attachments),
                    inline=False,
                )
            embed.set_footer(text=f"Message ID: {message.id}")
            await LogFunctions.send_log(self, embed, message.guild.id)
        else:
            return print(f"{message.guild.id} doesn't have Message Logging Enabled.")
    
    @commands.Cog.listener()
    async def on_purge(self, channel: discord.TextChannel, user: discord.Member, amount: int):
        is_active = await LogModifications.check_status(user.guild.id, "log_messages")
        if is_active:
            embed = LogFunctions.create_embed("Message Purge", discord.Color.red())
            embed.set_thumbnail(url=user.display_avatar.url)
            embed.add_field(name="Channel", value=f"{channel.mention}", inline=True)
            embed.add_field(name="Messages Deleted", value=f"{amount}", inline=True)
            embed.set_footer(text=f"User ID: {user.id}")
            await LogFunctions.send_log(self, embed, user.guild.id)
        else:
            return print(f"{user.guild.id} doesn't have Message Logging Enabled.")

async def setup(bot: commands.Bot):
    await bot.add_cog(LogMessages(bot))
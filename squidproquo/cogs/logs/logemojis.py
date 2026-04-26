import discord
from discord.ext import commands
from squidproquo.cogs.logs.logfunctions import LogFunctions
from squidproquo.cogs.logs.logmodifications import LogModifications

class LogEmojis(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
    
    @commands.Cog.listener()
    async def on_guild_emojis_update(self, guild: discord.Guild, before: list[discord.Emoji], after: list[discord.Emoji]):
        is_active = await LogModifications.check_status(guild.id, "log_emojis")
        if is_active:
            before_ids = {emoji.id for emoji in before}
            after_ids = {emoji.id for emoji in after}

            added = after_ids - before_ids
            removed = before_ids - after_ids

            for emoji in after:
                if emoji.id in added:
                    embed = LogFunctions.create_embed("Emoji Added", discord.Color.dark_grey())
                    embed.set_thumbnail(url=emoji.url)
                    embed.add_field(name="Name", value=f"{emoji.name}", inline=True)
                    embed.add_field(name="ID", value=f"{emoji.id}", inline=True)
                    embed.set_footer(text=f"Emoji ID: {emoji.id}")
                    await LogFunctions.send_log(self, embed, guild.id)

            for emoji in before:
                if emoji.id in removed:
                    embed = LogFunctions.create_embed("Emoji Removed", discord.Color.light_gray())
                    embed.set_thumbnail(url=emoji.url)
                    embed.add_field(name="Name", value=f"{emoji.name}", inline=True)
                    embed.add_field(name="ID", value=f"{emoji.id}", inline=True)
                    embed.set_footer(text=f"Emoji ID: {emoji.id}")
                    await LogFunctions.send_log(self, embed, guild.id)
            
            for a_emoji in after:
                for b_emoji in before:
                    if a_emoji.name != b_emoji.name and a_emoji.id == b_emoji.id:
                        embed = LogFunctions.create_embed("Emoji Updated", discord.Color.dark_blue())
                        embed.set_thumbnail(url=a_emoji.url)
                        embed.add_field(name="Old Name", value=f"{b_emoji.name}", inline=True)
                        embed.add_field(name="New Name", value=f"{a_emoji.name}", inline=True)
                        embed.add_field(name="ID", value=f"{a_emoji.id}", inline=False)
                        embed.set_footer(text=f"Emoji ID: {a_emoji.id}")
                        await LogFunctions.send_log(self, embed, guild.id)
        else:
            return print(f"{guild.id} doesn't have Emoji Logging Enabled.")

async def setup(bot: commands.Bot):
    await bot.add_cog(LogEmojis(bot))
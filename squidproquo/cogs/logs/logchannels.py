import discord
from discord.ext import commands
from squidproquo.cogs.logs.logfunctions import LogFunctions
from squidproquo.cogs.logs.logmodifications import LogModifications

class LogChannels(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
    
    @commands.Cog.listener()
    async def on_voice_state_update(self, member: discord.Member, before: discord.VoiceState, after: discord.VoiceState):
        is_active = await LogModifications.check_status(member.guild.id, "log_channels")
        if is_active:
            if before.channel != after.channel:
                if after.channel is None:
                    embed = LogFunctions.create_embed("Member Left Voice Channel", discord.Color.light_gray())
                    embed.set_thumbnail(url=member.display_avatar.url)
                    embed.add_field(name="User", value=f"{member.mention}", inline=False)
                    embed.add_field(name="Channel Left", value=f"{before.channel}")
                    embed.set_footer(text=f"User ID: {member.id}")
                    await LogFunctions.send_log(self, embed, member.guild.id)
                if after.channel:
                    embed = LogFunctions.create_embed("Member Join Voice Channel", discord.Color.dark_grey())
                    embed.set_thumbnail(url=member.display_avatar.url)
                    embed.add_field(name="User", value=f"{member.mention}", inline=False)
                    embed.add_field(name="Channel Joined", value=f"{after.channel}")
                    embed.set_footer(text=f"User ID: {member.id}")
                    await LogFunctions.send_log(self, embed, member.guild.id)
        else:
            return print(f"{member.guild.id} doesn't have Channel Logging Enabled.")
    
    @commands.Cog.listener()
    async def on_guild_channel_create(self, channel: discord.abc.GuildChannel):
        is_active = await LogModifications.check_status(channel.guild.id, "log_channels")
        if is_active:
            embed = LogFunctions.create_embed(f"Channel Created", discord.Color.dark_grey())
            embed.set_thumbnail(url=channel.guild.icon.url)
            embed.add_field(name="Channel Name", value=f"{channel.name}", inline=True)
            if isinstance(channel, discord.TextChannel):
                embed.add_field(name="Type", value="Text", inline=True)
            elif isinstance(channel, discord.VoiceChannel):
                embed.add_field(name="Type", value="Voice", inline=True)
            elif isinstance(channel, discord.CategoryChannel):
                embed.add_field(name="Type", value="Category", inline=True)
            elif isinstance(channel, discord.StageChannel):
                embed.add_field(name="Type", value="Stage", inline=True)
            else:
                embed.add_field(name="Type", value="Forum", inline=True)
            embed.add_field(name="Link", value=f"{channel.mention}" , inline=False)
            embed.set_footer(text=f"Channel ID: {channel.id}")
            await LogFunctions.send_log(self, embed, channel.guild.id)
        else:
            return print(f"{channel.guild.id} doesn't have Channel Logging Enabled.")

    @commands.Cog.listener()
    async def on_guild_channel_delete(self, channel: discord.abc.GuildChannel):
        is_active = await LogModifications.check_status(channel.guild.id, "log_channels")
        if is_active:
            embed = LogFunctions.create_embed(f"Channel Deleted", discord.Color.light_gray())
            embed.set_thumbnail(url=channel.guild.icon.url)
            embed.add_field(name="Channel Name", value=f"{channel.name}", inline=True)
            if isinstance(channel, discord.TextChannel):
                embed.add_field(name="Type", value="Text", inline=True)
            elif isinstance(channel, discord.VoiceChannel):
                embed.add_field(name="Type", value="Voice", inline=True)
            elif isinstance(channel, discord.CategoryChannel):
                embed.add_field(name="Type", value="Category", inline=True)
            elif isinstance(channel, discord.StageChannel):
                embed.add_field(name="Type", value="Stage", inline=True)
            else:
                embed.add_field(name="Type", value="Forum", inline=True)
            embed.set_footer(text=f"Channel ID: {channel.id}")
            await LogFunctions.send_log(self, embed, channel.guild.id)
        else:
            return print(f"{channel.guild.id} doesn't have Channel Logging Enabled.")    
    
    @commands.Cog.listener()
    async def on_guild_channel_update(self, before: discord.abc.GuildChannel, after: discord.abc.GuildChannel):
        is_active = await LogModifications.check_status(before.guild.id, "log_channels")
        if is_active:
            if before.name != after.name:
                embed = LogFunctions.create_embed(f"Channel Renamed", discord.Color.dark_grey())
                embed.set_thumbnail(url=after.guild.icon.url)
                embed.add_field(name="Before", value=f"{before.name}", inline=False)
                embed.add_field(name="After", value=f"{after.name}", inline=False)
                embed.set_footer(text=f"Channel ID: {before.id}")
                await LogFunctions.send_log(self, embed, before.guild.id)
            if before.overwrites != after.overwrites:
                changes = LogFunctions.diff_overwrites(before.overwrites, after.overwrites)
                if not changes:
                    return
                embed = LogFunctions.create_embed(f"Channel Permissions Changed", discord.Color.dark_blue())
                embed.set_thumbnail(url=after.guild.icon.url)
                for target, kind, data in changes:
                    if kind == "added":
                        embed.add_field(name=f"Override Added", value=f"{target.mention} has been added to {before.mention}", inline=False)
                    elif kind == "removed":
                        embed.add_field(name=f"Override removed", value=f"{target.mention} has been removed from {before.mention}", inline=False)
                    else:
                        lines = [f"{perm}: {b} → {a}" for perm, (b, a) in data.items()]
                        if isinstance(target, discord.Member):
                            embed.add_field(name="User", value=f"{target.mention}", inline=True)
                        else:
                            embed.add_field(name="Role", value=f"{target.mention}", inline=True)
                        embed.add_field(name="Channel", value=f"{before.mention}", inline=True)
                        embed.add_field(name=f"Permissions changed", value="\n".join(lines), inline=False)
                embed.set_footer(text=f"Channel ID: {before.id}")
                await LogFunctions.send_log(self, embed, before.guild.id)
        else:
            return print(f"{before.guild.id} doesn't have Channel Logging Enabled.")  

async def setup(bot: commands.Bot):
    await bot.add_cog(LogChannels(bot))
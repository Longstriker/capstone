import asyncio
import discord
from discord.ext import commands
from squidproquo.cogs.logs.logfunctions import LogFunctions
from squidproquo.cogs.logs.logmodifications import LogModifications

class LogModeration(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self._pending_mod: set[int] = set()

    @commands.Cog.listener()
    async def on_member_remove(self, member: discord.Member):
        channel = member.guild.system_channel
        if channel:
            await channel.send(f'**{member.name}** has left the server!')

        is_active = await LogModifications.check_status(member.guild.id, "log_moderation")
        if is_active:
            await asyncio.sleep(0.5)
            
            if member.id in self._pending_mod:
                self._pending_mod.discard(member.id)
                return

            embed = LogFunctions.create_embed("Member left", discord.Color.orange())
            embed.set_thumbnail(url=member.display_avatar.url)
            embed.add_field(name="User", value=f"{member} (`{member.id}`)", inline=False)
            embed.add_field(
                name="Joined",
                value=discord.utils.format_dt(member.joined_at, style="R") if member.joined_at else "Unknown",
                inline=True,
            )
            roles = [r.mention for r in member.roles if r.name != "@everyone"]
            if roles:
                embed.add_field(name="Roles", value=" ".join(roles), inline=False)
            await LogFunctions.send_log(self, embed, member.guild.id)
        else:
            return print(f"{member.guild.id} doesn't have Moderation Logging Enabled.")
    
    @commands.Cog.listener()
    async def on_mod_kick(self, guild: discord.Guild, user: discord.Member, moderator: discord.Member, reason: str):
        is_active = await LogModifications.check_status(guild.id, "log_moderation")
        if is_active:           
            self._pending_mod.add(user.id)
            embed = LogFunctions.create_embed("Member Kicked", discord.Color.dark_orange())
            embed.set_thumbnail(url=user.display_avatar.url)
            embed.add_field(name="User", value=f"{user} (`{user.id}`)", inline=False)
            embed.add_field(name="Moderator", value=f"{moderator.mention} (`{moderator}`)", inline=True)
            embed.add_field(name="Reason", value=reason, inline=True)
            embed.set_footer(text=f"User ID: {user.id}")
            await LogFunctions.send_log(self, embed, guild.id)
        else:
            return print(f"{guild.id} doesn't have Moderation Logging Enabled.")

    @commands.Cog.listener()
    async def on_mod_ban(self, guild: discord.Guild, user: discord.Member, moderator: discord.Member, reason: str):
        is_active = await LogModifications.check_status(guild.id, "log_moderation")
        if is_active:       
            self._pending_mod.add(user.id)
            embed = LogFunctions.create_embed("Member Banned", discord.Color.dark_red())
            embed.set_thumbnail(url=user.display_avatar.url)
            embed.add_field(name="User", value=f"{user} (`{user.id}`)", inline=False)
            embed.add_field(name="Moderator", value=f"{moderator.mention} (`{moderator}`)", inline=True)
            embed.add_field(name="Reason", value=reason, inline=True)
            embed.set_footer(text=f"User ID: {user.id}")
            await LogFunctions.send_log(self, embed, guild.id)
        else:
            return print(f"{guild.id} doesn't have Moderation Logging Enabled.")
    
    @commands.Cog.listener()
    async def on_mod_unban(self, guild: discord.Guild, user: discord.User, moderator: discord.Member):
        is_active = await LogModifications.check_status(guild.id, "log_moderation")
        if is_active:              
            embed = LogFunctions.create_embed("Member Unbanned", discord.Color.teal())
            embed.set_thumbnail(url=user.display_avatar.url)
            embed.add_field(name="User", value=f"{user} (`{user.id}`)", inline=False)
            embed.add_field(name="Moderator", value=f"{moderator.mention} (`{moderator}`)", inline=True)
            embed.set_footer(text=f"User ID: {user.id}")
            await LogFunctions.send_log(self, embed, guild.id)
        else:
            return print(f"{guild.id} doesn't have Moderation Logging Enabled.")
    
    @commands.Cog.listener()
    async def on_mod_timeout(self, guild: discord.Guild, user: discord.Member, moderator: discord.Member, reason: str):
        is_active = await LogModifications.check_status(guild.id, "log_moderation")
        if is_active:              
            embed = LogFunctions.create_embed("Member Muted", discord.Color.dark_gold())
            embed.set_thumbnail(url=user.display_avatar.url)
            embed.add_field(name="User", value=f"{user} (`{user.id}`)", inline=False)
            embed.add_field(name="Moderator", value=f"{moderator.mention} (`{moderator}`)", inline=True)
            embed.add_field(name="Reason", value=reason, inline=True)
            embed.set_footer(text=f"User ID: {user.id}")
            await LogFunctions.send_log(self, embed, guild.id)
        else:
            return print(f"{guild.id} doesn't have Moderation Logging Enabled.")
    
    @commands.Cog.listener()
    async def on_mod_untimeout(self, guild: discord.Guild, user: discord.Member, moderator: discord.Member, reason: str):
        is_active = await LogModifications.check_status(guild.id, "log_moderation")
        if is_active:              
            embed = LogFunctions.create_embed("Member Unmuted", discord.Color.dark_teal())
            embed.set_thumbnail(url=user.display_avatar.url)
            embed.add_field(name="User", value=f"{user} (`{user.id}`)", inline=False)
            embed.add_field(name="Moderator", value=f"{moderator.mention} (`{moderator}`)", inline=True)
            embed.add_field(name="Reason", value=reason, inline=True)
            embed.set_footer(text=f"User ID: {user.id}")
            await LogFunctions.send_log(self, embed, guild.id)
        else:
            return print(f"{guild.id} doesn't have Moderation Logging Enabled.")

async def setup(bot: commands.Bot):
    await bot.add_cog(LogModeration(bot))

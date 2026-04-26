import discord
from discord.ext import commands
from squidproquo.cogs.logs.logfunctions import LogFunctions
from squidproquo.cogs.logs.logmodifications import LogModifications

class LogServers(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
    
    @commands.Cog.listener()
    async def on_guild_role_create(self, role: discord.Role):       
        is_active = await LogModifications.check_status(role.guild.id, "log_server")
        if is_active:
            embed = LogFunctions.create_embed("Role Created", discord.Color.green())
            embed.set_thumbnail(url=role.guild.icon.url)
            embed.add_field(name="Role", value=f"{role.mention}", inline=False)
            embed.set_footer(text=f"Role ID: {role.id}")
            await LogFunctions.send_log(self, embed, role.guild.id)
        else:
            return print(f"{role.guild.id} doesn't have Server Logging Enabled.")

    
    @commands.Cog.listener()
    async def on_guild_role_delete(self, role: discord.Role):
        is_active = await LogModifications.check_status(role.guild.id, "log_server")
        if is_active:
            embed = LogFunctions.create_embed("Role Deleted", discord.Color.orange())
            embed.set_thumbnail(url=role.guild.icon.url)
            embed.add_field(name="Role", value=f"{role.name}", inline=False)
            embed.set_footer(text=f"Role ID: {role.id}")
            await LogFunctions.send_log(self, embed, role.guild.id)
        else:
            return print(f"{role.guild.id} doesn't have Server Logging Enabled.")
    
    @commands.Cog.listener()
    async def on_guild_role_update(self, before: discord.Role, after: discord.Role):
        is_active = await LogModifications.check_status(before.guild.id, "log_server")
        if is_active:        
            if before.permissions != after.permissions:
                before_perms = [p for p in before.permissions if p not in after.permissions]
                after_perms = [p for p in after.permissions if p not in before.permissions]
                perm_changes = []
                before_dict = dict(before_perms)
                for perm, val in after_perms:
                    old = before_dict.get(perm)
                    perm_changes.append(f"{perm}: {old} → {val}")
                embed = LogFunctions.create_embed("Role Permissions Changed", discord.Color.gold())
                embed.set_thumbnail(url=before.guild.icon.url)
                embed.add_field(name="Role", value=f"{after.mention}", inline=False)
                embed.add_field(name="Permissions Changed", value="\n".join(perm_changes), inline=False)
            embed.set_footer(text=f"Role ID: {before.id}")
            await LogFunctions.send_log(self, embed, before.guild.id)
        else:
            return print(f"{before.guild.id} doesn't have Server Logging Enabled.")        
    
    @commands.Cog.listener()
    async def on_guild_update(self, before: discord.Guild, after: discord.Guild):
        is_active = await LogModifications.check_status(before.id, "log_server")
        if is_active:        
            embed = LogFunctions.create_embed("Server Updated", discord.Color.blue())
            embed.set_thumbnail(url=after.icon.url if after.icon else "")
            
            changes = []
            
            if after.name != before.name:
                changes.append(f"**Name**:\n{before.name} → {after.name}")
            
            if after.description != before.description:
                before_desc = before.description or "None"
                after_desc = after.description or "None"
                changes.append(f"**Description**:\n{before_desc} → {after_desc}")
            
            if after.verification_level != before.verification_level:
                changes.append(f"**Verification Level**:\n{before.verification_level} → {after.verification_level}")
            
            if after.icon != before.icon:
                changes.append("**Icon**: Changed")
                if after.icon:
                    embed.set_image(url=after.icon.url)
            
            if after.banner != before.banner:
                changes.append("**Banner**: Changed")
                if after.banner:
                    embed.set_image(url=after.banner.url)
            
            if after.afk_channel != before.afk_channel:
                before_afk = before.afk_channel.mention if before.afk_channel else "None"
                after_afk = after.afk_channel.mention if after.afk_channel else "None"
                changes.append(f"**AFK Channel**:\n{before_afk} → {after_afk}")
            
            if after.afk_timeout != before.afk_timeout:
                changes.append(f"**AFK Timeout**:\n{before.afk_timeout}s → {after.afk_timeout}s")
            
            if after.system_channel != before.system_channel:
                before_sys = before.system_channel.mention if before.system_channel else "None"
                after_sys = after.system_channel.mention if after.system_channel else "None"
                changes.append(f"**System Channel**:\n{before_sys} → {after_sys}")
            
            if after.explicit_content_filter != before.explicit_content_filter:
                changes.append(f"**Content Filter**:\n{before.explicit_content_filter} → {after.explicit_content_filter}")
            
            if after.default_notifications != before.default_notifications:
                changes.append(f"**Default Notifications**:\n{before.default_notifications} → {after.default_notifications}")
            
            if after.owner != before.owner:
                changes.append(f"**Owner**:\n{before.owner.mention} → {after.owner.mention}")
            
            if changes:
                embed.add_field(name="**Changes**", value="\n".join(changes), inline=False)
                embed.set_footer(text=f"Server ID: {before.id}")
                await LogFunctions.send_log(self, embed, before.id)
        else:
            return print(f"{before.id} doesn't have Server Logging Enabled.")            


async def setup(bot: commands.Bot):
    await bot.add_cog(LogServers(bot))
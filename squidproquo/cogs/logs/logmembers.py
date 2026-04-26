import discord
from discord.ext import commands
from squidproquo.cogs.logs.logfunctions import LogFunctions
from squidproquo.cogs.logs.logmodifications import LogModifications

class LogMembers(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        channel = member.guild.system_channel
        if channel:
            await channel.send(f'Welcome to the server, {member.mention}!')

        is_active = await LogModifications.check_status(member.guild.id, "log_members")
        if is_active == True:
            embed = LogFunctions.create_embed("Member Joined", discord.Color.green())
            embed.set_thumbnail(url=member.display_avatar.url)
            embed.add_field(name="User", value=f"{member.mention} (`{member}`)", inline=False)
            embed.add_field(
                name="Account Created",
                value=discord.utils.format_dt(member.created_at, style="R"),
                inline=True,
            )
            embed.add_field(name="Member Count", value=str(member.guild.member_count), inline=True)
            embed.set_footer(text=f"ID: {member.id}")
            await LogFunctions.send_log(self, embed, member.guild.id)
        else:
            return print(f"{member.guild.id} doesn't have Member Logging Enabled.")

    @commands.Cog.listener()
    async def on_member_update(self, before: discord.Member, after: discord.Member):
        is_active = await LogModifications.check_status(after.guild.id, "log_members")
        if is_active == True:
            if after.roles != before.roles:
                added = [r for r in after.roles if r not in before.roles]
                removed = [r for r in before.roles if r not in after.roles]
                if not added and not removed:
                    return
                if added:
                    color = discord.Color.purple()
                if removed:
                    color = discord.Color.dark_red()
                embed = LogFunctions.create_embed("Roles Updated", color)
                embed.set_thumbnail(url=after.display_avatar.url)
                embed.add_field(name="Member", value=f"{after.mention} (`{after}`)", inline=False)
                if added:
                    embed.add_field(name="Added", value=" ".join(r.mention for r in added), inline=True)
                if removed:
                    embed.add_field(name="Removed", value=" ".join(r.mention for r in removed), inline=True)
                embed.set_footer(text=f"User ID: {after.id}")
                await LogFunctions.send_log(self, embed, after.guild.id)

            if after.display_name != before.display_name:
                embed = LogFunctions.create_embed("Server Nickname Updated", discord.Color.pink())
                embed.set_thumbnail(url=after.avatar.url)
                embed.add_field(name="Member", value=f"{after.mention} (`{after}`)", inline=False)
                embed.add_field(name="Before", value=f"{before.display_name}", inline=False)
                embed.add_field(name="After", value=f"{after.display_name}", inline=False)
                embed.set_footer(text=f"User ID: {after.id}")
                await LogFunctions.send_log(self, embed, after.guild.id)
        else:
            return print(f"{after.guild.id} doesn't have Member Logging Enabled.")
    
    @commands.Cog.listener()
    async def on_user_update(self, before: discord.User, after: discord.User):
        if after.display_avatar != before.display_avatar:
            embed = LogFunctions.create_embed("Avatar Updated", discord.Color.pink())
            embed.set_thumbnail(url=after.display_avatar.url)
            embed.add_field(name="Member", value=f"{after.mention} (`{after}`)", inline=False)
            embed.set_footer(text=f"User ID: {after.id}", icon_url=before.display_avatar.url)
            await LogFunctions.send_log_to_all_guilds(self, self.bot, after, embed)
        
        if after.global_name != before.global_name:
            embed = LogFunctions.create_embed("Global Nickname Upated!", discord.Color.pink())
            embed.set_thumbnail(url=after.display_avatar.url)
            embed.add_field(name="Member", value=f"{after.mention} (`{after}`)", inline=False)
            embed.add_field(name="Before", value=f"{before.global_name}", inline=False)
            embed.add_field(name="After", value=f"{after.display_name}", inline=False)
            embed.set_footer(text=f"User ID: {after.id}")
            await LogFunctions.send_log_to_all_guilds(self, self.bot, after, embed)

        if after.name != before.name:
            embed = LogFunctions.create_embed("Username Updated", discord.Color.magenta())
            embed.set_thumbnail(url=after.display_avatar.url)
            embed.add_field(name="Member", value=f"{after.mention}", inline=False)
            embed.add_field(name="Before", value=f"{before.name}", inline=False)
            embed.add_field(name="After", value=f"{after.name}", inline=False)
            embed.set_footer(text=f"User ID: {after.id}")
            await LogFunctions.send_log_to_all_guilds(self, self.bot, after, embed)



async def setup(bot: commands.Bot):
    await bot.add_cog(LogMembers(bot))
    
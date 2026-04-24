import discord
from discord.ext import commands
from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload
from squidproquo.database import SessionLocal
from squidproquo.models import RaidTemplate, TemplateRole

class RoleCommands(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
    
    PROTECTED_TEMPLATES = [1, 2, 3, 4, 5, 6]

    @commands.command(name="addrole")
    @commands.has_guild_permissions(manage_channels=True)
    @commands.bot_has_permissions(send_messages=True)
    async def add_role_by_template_id(self, ctx: commands.Context, template_id: int, max_count: int, emoji: str, *, role_name: str):
        async with ctx.channel.typing():
            await ctx.message.delete(delay=5)

            if template_id in self.PROTECTED_TEMPLATES:
                    return await ctx.reply("### [ERROR] !addrole Error.\n-# You cannot modify default templates!", delete_after=15)
            
            emoji_id = int(emoji.split(":")[-1].rstrip(">"))
            emoji_in_server = ctx.guild.get_emoji(emoji_id)
            
            if emoji_in_server is None:
                return await ctx.reply("### [ERROR] !addrole Error.\n-# Emoji MUST be uploaded to THIS server!", delete_after=15)

            async with SessionLocal() as session:
                result = await session.execute(
                    select(RaidTemplate)
                    .where(RaidTemplate.id == template_id)
                )

                template = result.scalar_one_or_none()

                if not template:
                    return await ctx.reply("### [ERROR] !addrole Error.\n-# Template not found! Use `!listtemplates` for available Templates!", delete_after=15)
                
                session.add(TemplateRole(
                    template_id=template_id,
                    role_name=role_name,
                    max_count=max_count,
                    emoji_id=emoji_id
                ))
                await session.commit()

            await ctx.send(f"### Role `{role_name}` (max: `{max_count}`) with emoji {emoji} added to template `{template_id}`!", delete_after=15)
        
    @commands.command(name="listroles")
    @commands.has_guild_permissions(manage_channels=True)
    @commands.bot_has_permissions(send_messages=True)
    async def list_roles_by_template_id(self, ctx: commands.Context, template_id: int):
        async with ctx.channel.typing():
            await ctx.message.delete(delay=5)
            async with SessionLocal() as session:
                result = await session.execute(
                    select(RaidTemplate)
                    .where(RaidTemplate.id == template_id)
                    .options(selectinload(RaidTemplate.roles))
                )

                template = result.scalar_one_or_none()

                if not template:
                    return await ctx.reply("### [ERROR] !listroles Error.\n-# Template not found! Use `!listtemplates` for available Templates!", delete_after=15)

                embed = discord.Embed(
                    title=f"Template: {template.name} (**ID: {template.id}**)"
                )

                if not template.roles:
                    embed.description = "No roles added yet."
                else:
                    for role in template.roles:
                        emoji = self.bot.get_emoji(role.emoji_id)
                        embed.add_field(
                            name=f"{role.role_name} | ID: **{role.id}**",
                            value=f"Max: {role.max_count} | Emoji : {emoji}",
                            inline=False
                        )
                
            await ctx.send(embed=embed)
    
    @commands.command(name="delrole")
    @commands.has_guild_permissions(manage_guild=True)
    @commands.bot_has_permissions(send_messages=True)
    async def delete_role_by_template_id(self, ctx: commands.Context, template_id: int, role_id: int):
        async with ctx.channel.typing():
            await ctx.message.delete(delay=5)
            if template_id in self.PROTECTED_TEMPLATES:
                return await ctx.reply("### [ERROR] !delrole Error.\n-# You cannot modify Default Templates!", delete_after=15)
            
            async with SessionLocal() as session:
                result = await session.execute(
                    select(RaidTemplate).where(
                        RaidTemplate.id == template_id,
                        RaidTemplate.guild_id == ctx.guild.id
                    )
                )

                template = result.scalar_one_or_none()

                if not template:
                    return await ctx.reply("### [ERROR] !delrole Error.\n-# Template doesn't exist! Use `!listtemplates` for available Templates!", delete_after=15)
                
                result = await session.execute(
                    delete(TemplateRole).where(
                        TemplateRole.id == role_id,
                        TemplateRole.template_id == template_id
                    )
                )
                await session.commit()
                
                if result.rowcount == 0:
                    return await ctx.reply(f"### [ERROR] !delrole Error.\n-# Role not found in this template! Use `!listroles {template_id}` for Role IDs!", delete_after=15)

            await ctx.send(f"### `Role {role_id}` has been removed from `Template {template_id}`", delete_after=15)

    @add_role_by_template_id.error
    @list_roles_by_template_id.error
    @delete_role_by_template_id.error
    async def role_errors(self, ctx: commands.Context, error: discord.DiscordException):
        async with ctx.channel.typing():
            if isinstance(error, commands.MissingPermissions):
                await ctx.message.delete(delay=5)
                await ctx.reply("### [ERROR] Access Denied.\n-# You don't have permission to modify Templates.", delete_after=15)
            elif isinstance(error, commands.BadArgument) or isinstance(error, commands.MissingRequiredArgument):
                await ctx.message.delete(delay=5)
                await ctx.reply("### [ERROR] Incorrect Syntax.\n-# Use '!help roles' for command syntax!", delete_after=15)
            else:
                print(error)


async def setup(bot: commands.Bot):
    await bot.add_cog(RoleCommands(bot))
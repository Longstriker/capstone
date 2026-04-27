import discord
from discord.ext import commands
from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload
from squidproquo.database import SessionLocal
from squidproquo.models import RaidTemplate, TemplateRole

class RoleCommands(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @staticmethod
    async def add_role_by_template_id(ctx: commands.Context, template_id: int, max_count: int, emoji: str, *role_name: str):
        if template_id in [1, 2, 3, 4, 5, 6]:
                return await ctx.reply("### [ERROR] !add role Error.\n-# You cannot modify default templates!", delete_after=15)
        
        emoji_id = int(emoji.split(":")[-1].rstrip(">"))
        emoji_in_server = ctx.guild.get_emoji(emoji_id)
        role = " ".join(role_name)

        if emoji_in_server is None:
            return await ctx.reply("### [ERROR] !add role Error.\n-# Emoji MUST be uploaded to THIS server!", delete_after=15)

        async with SessionLocal() as session:
            result = await session.execute(
                select(RaidTemplate)
                .where(RaidTemplate.id == template_id)
            )

            template = result.scalar_one_or_none()

            if not template:
                return await ctx.reply("### [ERROR] !add role Error.\n-# Template not found! Use `!list templates` for available Templates!", delete_after=15)
            
            session.add(TemplateRole(
                template_id=template_id,
                role_name=role,
                max_count=max_count,
                emoji_id=emoji_id
            ))
            await session.commit()

        await ctx.send(f"### Role `{role}` (max: `{max_count}`) with emoji {emoji} added to template `{template_id}`!", delete_after=15)
        
    async def list_roles_by_template_id(self, ctx: commands.Context, template_id: int):
        async with SessionLocal() as session:
            result = await session.execute(
                select(RaidTemplate)
                .where(RaidTemplate.id == template_id)
                .options(selectinload(RaidTemplate.roles))
            )

            template = result.scalar_one_or_none()

            if not template:
                return await ctx.reply("### [ERROR] !list roles Error.\n-# Template not found! Use `!list templates` for available Templates!", delete_after=15)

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
    
    @staticmethod
    async def delete_role_by_template_id(ctx: commands.Context, template_id: int, role_id: int):
        if template_id in [1, 2, 3, 4, 5, 6]:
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


async def setup(bot: commands.Bot):
    await bot.add_cog(RoleCommands(bot))
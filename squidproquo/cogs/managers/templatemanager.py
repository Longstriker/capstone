import discord
from discord.ext import commands
from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload
from squidproquo.database import SessionLocal
from squidproquo.models import RaidTemplate, TemplateRole

class TemplateManager(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        
    PROTECTED_TEMPLATES = [1, 2, 3, 4, 5, 6]

    @commands.command(name="createtemplate")
    @commands.has_guild_permissions(manage_messages=True)
    @commands.bot_has_permissions(send_messages=True) 
    async def create_template(self, ctx, *, template_name):
        async with SessionLocal() as session:
            template = RaidTemplate(
                name=template_name,
                guild_id=ctx.guild.id,
                creator_id=ctx.author.id
            )
            session.add(template)
            await session.commit()
            await session.refresh(template)
            template_id = template.id
        
        await ctx.send(f"Template `{template_name}` created with ID `{template_id}`!")
    
    @commands.command(name="listtemplates")
    @commands.has_guild_permissions(manage_channels=True)
    @commands.bot_has_permissions(send_messages=True)
    async def list_templates(self, ctx):
        async with SessionLocal() as session:
            result = await session.execute(select(RaidTemplate).where(
                (RaidTemplate.guild_id == ctx.guild.id) | (RaidTemplate.is_public == True)
            ).order_by(RaidTemplate.id))
            templates = result.scalars().all()
        
        if not templates:
            return await ctx.send(f"There are no templates created!")
            
        embed = discord.Embed(title="Templates")

        for template in templates:
            embed.add_field(
                name=template.name,
                value=f"ID: {template.id}",
                inline=False
            )
        
        await ctx.send(embed=embed)

    @commands.command(name="deltemplate")
    @commands.has_guild_permissions(manage_guild=True)
    @commands.bot_has_permissions(send_messages=True)
    async def delete_template_by_id(self, ctx, template_id: int):
        if template_id in self.PROTECTED_TEMPLATES:
            return await ctx.send("You cannot delete default templates!")
        async with SessionLocal() as session:
            await session.execute(
                delete(RaidTemplate).where(
                    RaidTemplate.id == template_id,
                    RaidTemplate.guild_id == ctx.guild.id
                )
            )
            await session.commit()
        
        await ctx.send(f"Template `{template_id}` has been deleted!")
    
    PROTECTED_TEMPLATES

    @commands.command(name="addrole")
    @commands.has_guild_permissions(manage_channels=True)
    @commands.bot_has_permissions(send_messages=True)
    async def add_role_by_template_id(self, ctx, template_id: int, max_count: int, emoji: str, *, role_name):
        if template_id in self.PROTECTED_TEMPLATES:
            return await ctx.send("You cannot edit default templates!")
        if "<" not in emoji or ">" not in emoji:
            return await ctx.send("Emoji is required. Example:`\\:emoji_name:`")
            
        emoji_id = int(emoji.split(":")[-1].rstrip(">"))

        async with SessionLocal() as session:
            session.add(TemplateRole(
                template_id=template_id,
                role_name=role_name,
                max_count=max_count,
                emoji_id=emoji_id
            ))
            await session.commit()

        
        emoji_str = f" with emoji {emoji}" if emoji else " (no emoji)"
        await ctx.send(f"Role `{role_name}` (max: {max_count}){emoji_str} added to template `{template_id}`!")
        
    @commands.command(name="listroles")
    @commands.has_guild_permissions(manage_channels=True)
    @commands.bot_has_permissions(send_messages=True)
    async def list_roles_by_template_id(self, ctx, template_id: int):
        async with SessionLocal() as session:
            result = await session.execute(
                select(RaidTemplate)
                .where(RaidTemplate.id == template_id)
                .options(selectinload(RaidTemplate.roles))
            )

            template = result.scalar_one_or_none()

            if not template:
                return await ctx.send("Template not found!")

            embed = discord.Embed(title=f"Template: {template.name} (*ID: {template.id}*)")

            if not template.roles:
                embed.description = "No roles added yet."
            else:
                for role in template.roles:
                    emoji = self.bot.get_emoji(role.emoji_id) if role.emoji_id else "None"
                    embed.add_field(
                        name=f"{role.role_name} | ID: {role.id}",
                        value=f"Max: {role.max_count} | Emoji : {emoji}",
                        inline=False
                    )
            
        await ctx.send(embed=embed)
    
    @commands.command(name="delrole")
    @commands.has_guild_permissions(manage_guild=True)
    @commands.bot_has_permissions(send_messages=True)
    async def delete_role_by_template_id(self, ctx, template_id: int, role_id: int):
        if template_id in self.PROTECTED_TEMPLATES:
            return await ctx.send("You cannot edit default templates!")
        async with SessionLocal() as session:
            await session.execute(
                delete(TemplateRole).where(
                    TemplateRole.id == role_id,
                    TemplateRole.template_id == template_id
                )
            )
            await session.commit()

        await ctx.send(f"`{role_id}` has been removed from template `{template_id}`")

async def setup(bot):
    await bot.add_cog(TemplateManager(bot))
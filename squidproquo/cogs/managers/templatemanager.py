import discord
from discord.ext import commands
from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload
from squidproquo.database import SessionLocal
from squidproquo.models import RaidTemplate, TemplateRole

class TemplateManager(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="createtemplate")
    async def create_template(self, ctx, name: str):
        async with SessionLocal() as session:
            template = RaidTemplate(
                name=name,
                guild_id=ctx.guild.id,
                creator_id=ctx.author.id
            )
            session.add(template)
            await session.commit()
            await session.refresh(template)
            template_id = template.id
        
        await ctx.send(f"Template `{name}` created with ID `{template_id}`!")
    
    @commands.command(name="addrole")
    async def add_role_by_template(self, ctx, template_id: int, max_count: int, emoji: str, *, role_name):
        emoji_id = None

        if emoji:
            emoji = emoji.strip().lstrip("\\")
            if emoji.startswith("<") and emoji.endswith(">"):
                try: 
                    emoji_id = int(emoji.split(":")[-1].rstrip(">"))
                except ValueError:
                    return await ctx.send("Could not parse custom emoji.")
            
            else:
                emoji_id = None
        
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
    
    @commands.command(name="setemoji")
    async def set_role_emoji_by_template(self, ctx, template_id: int, role_name: str, emoji: str):
        if emoji:
            emoji = emoji.strip().lstrip("\\")
            if emoji.startswith("<") and emoji.endswith(">"):
                try:
                    emoji_id = int(emoji.split(":")[-1].rstrip(">"))
                except ValueError:
                    return await ctx.send("Could not parse custom emoji")
            else:
                return await ctx.send("please use a custom server emoji.")
        
        async with SessionLocal() as session:
            result = await session.execute(
                select(TemplateRole).where(
                    TemplateRole.template_id == template_id,
                    TemplateRole.role_name == role_name
                )
            )
            
            role = result.scalar_one_or_none()

            if not role:
                return await ctx.send(f"No role `{role_name}` found in template `{template_id}`")
            
            role.emoji_id = emoji_id

        await session.commit()
        
        await ctx.send(f"Emoji for `{role_name}`in template `{template_id}` updated to {emoji}!")
    
    @commands.command(name="listroles")
    async def list_roles_by_template(self, ctx, template_id: int):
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
    async def delete_role_by_template(self, ctx, template_id: int, role_id: int):
        async with SessionLocal() as session:
            await session.execute(
                delete(TemplateRole).where(
                    TemplateRole.id == role_id,
                    TemplateRole.template_id == template_id
                )
            )
        
        await session.commit()

        await ctx.send(f"`{role_id}` has been removed from template `{template_id}`")
    
    @commands.command(name="listtemplates")
    async def list_templates(self, ctx):
        async with SessionLocal() as session:
            result = await session.execute(select(RaidTemplate).where(
                RaidTemplate.guild_id == ctx.guild.id
            ))
            templates = result.scalars().all()
        
        if not templates:
            await ctx.send(f"There are no templates created!")
            return

        embed = discord.Embed(title="Templates")

        for template in templates:
            embed.add_field(
                name=template.name,
                value=f"ID: {template.id}",
                inline=False
            )
        
        await ctx.send(embed=embed)
    
    @commands.command(name="deltemplate")
    async def delete_template(self, ctx, template_id: int):
        async with SessionLocal() as session:
            await session.execute(
                delete(RaidTemplate).where(
                    RaidTemplate.id == template_id,
                    RaidTemplate.creator_id == ctx.message.author.id
                )
            )

        await session.commit()
        
        await ctx.send(f"Template `{template_id}` has been deleted!")

       
async def setup(bot):
    await bot.add_cog(TemplateManager(bot))
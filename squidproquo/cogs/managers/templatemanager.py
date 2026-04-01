from discord.ext import commands

from squidproquo.database import SessionLocal
from squidproquo.models import RaidTemplate, TemplateRole

class TemplateManager(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="createtemplate")
    async def create_template(self, ctx, name:str):
        async with SessionLocal() as session:
            template = RaidTemplate(
                name=name,
                creator_id=ctx.author.id
            )
            session.add(template)
            await session.commit()
        
        await ctx.send(f"Template `{name}` created!")

    @commands.command(name="addtemplaterole")
    async def add_template_role(self, ctx, template_id: int, role_name: str, max_count: int):
        async with SessionLocal() as session:
            session.add(TemplateRole(
                template_id=template_id,
                role_name=role_name,
                max_count=max_count
            ))
            await session.commit()
        
        await ctx.send("Role added to template!")

async def setup(bot):
    await bot.add_cog(TemplateManager(bot))
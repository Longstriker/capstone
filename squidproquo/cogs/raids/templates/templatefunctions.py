from discord.ext import commands
from squidproquo.database import SessionLocal
from squidproquo.models import RaidTemplate
from sqlalchemy import select

class TemplateFunctions(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @staticmethod
    async def check_template(ctx: commands.Context, template_id: int) -> bool:
        async with SessionLocal() as session:
            result = await session.execute(
                select(RaidTemplate)
                .where(
                    RaidTemplate.id == template_id,
                    RaidTemplate.guild_id == ctx.guild.id)
            )

            template = result.scalar_one_or_none()
            if template is None:
                return 0
            return 1

    
async def setup(bot: commands.bot):
    await bot.add_cog(TemplateFunctions(bot))
import discord
from discord.ext import commands
import discord.ui
from sqlalchemy import select, delete
from squidproquo.database import SessionLocal
from squidproquo.models import RaidTemplate

class TemplateCommands(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        
    PROTECTED_TEMPLATES = [1, 2, 3, 4, 5, 6]

    @commands.command(name="createtemplate")
    @commands.has_guild_permissions(manage_messages=True)
    @commands.bot_has_permissions(send_messages=True) 
    async def create_template(self, ctx: commands.Context, *, template_name: str):
        async with ctx.channel.typing():
            await ctx.message.delete(delay=5)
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
            
            await ctx.send(f"### Template `{template_name}` created with ID `{template_id}`!", delete_after=15)
    
    @commands.command(name="listtemplates")
    @commands.has_guild_permissions(manage_channels=True)
    @commands.bot_has_permissions(send_messages=True)
    async def list_templates(self, ctx: commands.Context, page: int = 1):
        async with ctx.channel.typing():
            await ctx.message.delete(delay=5)
            ITEMS_PER_PAGE = 10
            offset = (page - 1) * ITEMS_PER_PAGE

            async with SessionLocal() as session:
                count_result = await session.execute(
                    select(RaidTemplate).where(
                        (RaidTemplate.guild_id == ctx.guild.id) | (RaidTemplate.is_public == True)
                    )
                )
                total_templates = len(count_result.scalars().all())

                result = await session.execute(
                    select(RaidTemplate).where(
                        (RaidTemplate.guild_id == ctx.guild.id) | (RaidTemplate.is_public == True)
                    ).order_by(RaidTemplate.id).offset(offset).limit(ITEMS_PER_PAGE)
                )
                templates = result.scalars().all()

            if not templates:
                return await ctx.send(f"### [ERROR] !listtemplate Error.\n-# There are no templates on `Page: {page}`")

            total_pages = (total_templates + ITEMS_PER_PAGE - 1) // ITEMS_PER_PAGE

            embed = discord.Embed(
                title=f"Templates (Page {page}/{total_pages})",
                color=discord.Color.blue()
            )

            for template in templates:
                embed.add_field(
                    name=template.name,
                    value=f"ID: {template.id}",
                    inline=False
                )

            embed.set_footer(text=f"Total: {total_templates} templates • Use !listtemplates <page> to navigate")

            view = None
            if total_pages > 1:
                view = TemplatePaginationView(ctx.author.id, page, total_pages, ITEMS_PER_PAGE)

        await ctx.send(embed=embed, view=view)

    @commands.command(name="deltemplate")
    @commands.has_guild_permissions(manage_guild=True)
    @commands.bot_has_permissions(send_messages=True)
    async def delete_template_by_id(self, ctx: commands.Context, template_id: int):
        async with ctx.channel.typing():
            await ctx.message.delete(delay=1)
            if template_id in self.PROTECTED_TEMPLATES:
                return await ctx.send("### [ERROR] !deltemplate Error.\n-# You cannot modify Default Templates!", delete_after=15)
            async with SessionLocal() as session:
                result = await session.execute(
                    select(RaidTemplate).where(
                        RaidTemplate.id == template_id,
                        RaidTemplate.guild_id == ctx.guild.id
                    )
                )
                template = result.scalars().first()

                if not template:
                    return await ctx.reply(f"### [ERROR] !deltemplate Error.\n-# Template {template_id} doesn't exist! Use `!listtemplates` for available Templates!", delete_after=15)

                await session.execute(
                    delete(RaidTemplate).where(
                        RaidTemplate.id == template_id,
                        RaidTemplate.guild_id == ctx.guild.id
                    )
                )
                await session.commit()
            
            await ctx.send(f"### Template `{template_id}` has been deleted!")
    
    @create_template.error
    @list_templates.error
    @delete_template_by_id.error
    async def template_errors(self, ctx: commands.Context, error: discord.DiscordException):
        async with ctx.channel.typing():
            if isinstance(error, commands.MissingPermissions):
                await ctx.message.delete(delay=5)
                await ctx.reply("### [ERROR] Access Denied.\n-# You don't have permissions to modify Templates", delete_after=15)
            elif isinstance(error, commands.BadArgument) or isinstance(error, commands.MissingRequiredArgument):
                await ctx.message.delete(delay=5)
                await ctx.reply("### [ERROR] Incorrect Syntax.\nUse `!help templates` for command syntax!", delete_after=15)
            else:
                raise error


class TemplatePaginationView(discord.ui.View):
    def __init__(self, author_id, current_page, total_pages, items_per_page):
        super().__init__(timeout=300)
        self.author_id = author_id
        self.current_page = current_page
        self.total_pages = total_pages
        self.items_per_page = items_per_page

    async def interaction_check(self, interaction):
        return interaction.user.id == self.author_id

    @discord.ui.button(label="◀️ Previous", style=discord.ButtonStyle.secondary)
    async def previous_page(self, interaction, button):
        if self.current_page > 1:
            self.current_page -= 1
            await self.update_embed(interaction)

    @discord.ui.button(label="Next ▶️", style=discord.ButtonStyle.secondary)
    async def next_page(self, interaction, button):
        if self.current_page < self.total_pages:
            self.current_page += 1
            await self.update_embed(interaction)

    async def update_embed(self, interaction):
        offset = (self.current_page - 1) * self.items_per_page

        async with SessionLocal() as session:
            result = await session.execute(
                select(RaidTemplate).where(
                    (RaidTemplate.guild_id == interaction.guild.id) | (RaidTemplate.is_public == True)
                ).order_by(RaidTemplate.id).offset(offset).limit(self.items_per_page)
            )
            templates = result.scalars().all()

            count_result = await session.execute(
                select(RaidTemplate).where(
                    (RaidTemplate.guild_id == interaction.guild.id) | (RaidTemplate.is_public == True)
                )
            )
            total_templates = len(count_result.scalars().all())

        total_pages = (total_templates + self.items_per_page - 1) // self.items_per_page

        embed = discord.Embed(
            title=f"Templates (Page {self.current_page}/{total_pages})",
            color=discord.Color.blue()
        )

        for template in templates:
            embed.add_field(
                name=template.name,
                value=f"ID: {template.id}",
                inline=False
            )

        embed.set_footer(text=f"Total: {total_templates} templates • Use buttons to navigate")

        self.children[0].disabled = self.current_page <= 1
        self.children[1].disabled = self.current_page >= total_pages

        await interaction.response.edit_message(embed=embed, view=self)


async def setup(bot: commands.Bot):
    await bot.add_cog(TemplateCommands(bot))
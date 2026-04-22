import discord
from discord.ext import commands
from datetime import datetime
import uuid
from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload
from squidproquo.database import SessionLocal
from squidproquo.models import Raid, RaidRole, RaidSignup, RaidReserve, RaidTemplate
from squidproquo.cogs.raids.raidfunctions import RaidFunctions

class RaidCommands(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
    
    CANCEL_EMOJI = "❌"
    BENCH_EMOJI = "🪑"
        
    @commands.command(name="createraid")
    @commands.has_guild_permissions(manage_channels=True)
    @commands.bot_has_permissions(send_messages=True)
    async def create_raid(self, ctx: commands.Context, template_id: int, date: str, time: str, *, raid_name: str = None):
        async with ctx.channel.typing():
            await ctx.message.delete(delay=5)

            try:
                dt = datetime.strptime(f"{date} {time}", "%m/%d/%Y %H:%M")
            except:
                return await ctx.reply("### [ERROR] Invalid date/time.\n-# Please use MM/DD/YYYY Date Format and 24-Hour Time.", delete_after=15)
            
            raid_id = str(uuid.uuid4())[:8]

            async with SessionLocal() as session:
                result = await session.execute(
                    select(RaidTemplate)
                    .where(RaidTemplate.id == template_id)
                    .options(selectinload(RaidTemplate.roles))
                )

                template = result.scalar_one_or_none()

                if not template:
                    return await ctx.reply("### [ERROR] Template not found.\nUse `!listtemplates` to find available Templates.", delete_after=15)
                
                if raid_name == None:
                    raid_name = template.name
                
                raid = Raid(
                    raid_id=raid_id,
                    name=raid_name,
                    type=template.name,
                    datetime=dt,
                    leader_id=ctx.author.id,
                    channel_id=ctx.channel.id,
                    guild_id=ctx.guild.id,
                    template_id=template_id,
                )

                session.add(raid)
                await session.flush()

                for t_role in template.roles:
                    session.add(RaidRole(
                        raid_id=raid_id,
                        template_role_id=t_role.id,
                        role_name=t_role.role_name,
                        max_count=t_role.max_count,
                        emoji_id=t_role.emoji_id
                    ))

                await session.commit()

            raid = await RaidFunctions.get_raid(raid_id)
            embed = await RaidFunctions.build_embed(self, raid)

            msg = await ctx.send('@everyone', embed=embed)

            async with SessionLocal() as session:
                db_raid = await session.get(Raid, raid_id)
                db_raid.message_id = msg.id
                await session.commit()
            
            for role in raid.roles:
                if role.emoji_id:
                    emoji = self.bot.get_emoji(role.emoji_id)
                    if emoji:
                        await msg.add_reaction(emoji)
            await msg.add_reaction(self.BENCH_EMOJI)
            await msg.add_reaction(self.CANCEL_EMOJI)
    
    @commands.command(name="listraids")
    @commands.bot_has_permissions(send_messages=True)
    async def list_raids(self, ctx: commands.Context):
        async with ctx.channel.typing():
            await ctx.message.delete(delay=5)
            async with SessionLocal() as session:
                result = await session.execute(select(Raid).where(
                    Raid.guild_id == ctx.guild.id,
                    Raid.datetime >= datetime.now()
                ))
                raids = result.scalars().all()
            
            if not raids:
                return await ctx.reply("There are no upcoming raids")
                
            
            embed = discord.Embed(title="Raids")
    
            for raid in raids:
                link = f"https://discord.com/channels/{ctx.guild.id}/{raid.channel_id}/{raid.message_id}"
    
                embed.add_field(
                    name=raid.name,
                    value=f"{raid.raid_id} | <t:{int(raid.datetime.timestamp())}:F> | [Jump to Raid]({link})",
                    inline=False
                )
            
            await ctx.reply(embed=embed)
    
    @commands.command(name="delraid")
    @commands.has_guild_permissions(manage_channels=True)
    @commands.bot_has_permissions(send_messages=True)
    async def delete_raid(self, ctx: commands.Context, raid_id: str):
        async with ctx.channel.typing():
            await ctx.message.delete(delay=5)
            async with SessionLocal() as session:
                result = await session.execute(
                    select(Raid)
                    .where(
                        Raid.raid_id == raid_id,
                        Raid.guild_id == ctx.guild.id
                    )
                    .options(
                        selectinload(Raid.signups),
                        selectinload(Raid.reserves)
                    )
                )
                
                raid = result.scalars().first()
    
                if not raid:
                    return await ctx.reply("### [ERROR] Raid not found", delete_after=15)
                
                users = [s.user_id for s in raid.signups] + [r.user_id for r in raid.reserves]
    
                channel = ctx.guild.get_channel(raid.channel_id)
    
                if channel is None:
                    channel = ctx.guild.fetch_channel(raid.channel_id)
    
                msg = await channel.fetch_message(raid.message_id)
    
                await session.execute(
                    delete(Raid)
                    .where(
                        Raid.raid_id == raid_id,
                        Raid.guild_id == ctx.guild.id
                    )
                )
    
                await session.commit()
                await msg.delete()
                await ctx.reply(f"Raid `{raid_id}` has been deleted!", delete_after=15) 
                        
                embed = discord.Embed(
                    title=f"{raid.name} Has Been Cancelled!",
                    color=discord.Color.dark_red()
                )
                embed.add_field(
                    name="",
                    value=f"Unfortunately, {raid.name} on <t:{int(raid.datetime.timestamp())}:F> has been canceled!"
                )
                
                for user_id in users:
                    user = await self.bot.fetch_user(user_id)
                    await user.send(embed=embed)        
        
    @commands.command(name="addsignup")
    @commands.has_guild_permissions(manage_channels=True)
    @commands.bot_has_permissions(send_messages=True)
    async def add_signup_by_raid_id(self, ctx: commands.Context, raid_id: str, user: discord.Member, *, role_input: str):
        async with ctx.channel.typing():
            await ctx.message.delete(delay=5)
            async with SessionLocal() as session:                
                result = await session.execute(
                    select(Raid)
                    .where(Raid.raid_id == raid_id)
                    .options(selectinload(Raid.roles))
    
                )
    
                raid = result.scalar_one_or_none()
    
                if not raid:
                    return await ctx.reply("### [ERROR] Raid not found", delete_after=15)
                
                role = None
                
                role = next(
                    (r for r in raid.roles if r.role_name.lower() == role_input.lower()),
                    None
                )
    
                if not role:
                    for r in raid.roles:
                        emoji = self.bot.get_emoji(r.emoji_id)
                        if emoji and str(emoji) == role_input:
                            role = r
                            break
                
                if not role:
                    valid_roles = ", ".join(r.role_name for r in raid.roles)
                    return await ctx.reply(f"### [ERROR] Invalid role.\nValid roles: `{valid_roles}`", delete_after=15)
                
                await session.execute(
                    delete(RaidSignup).where(
                        RaidSignup.raid_id == raid_id,
                        RaidSignup.user_id == user.id
                    )
                )
    
                await session.execute(
                    delete(RaidReserve).where(
                        RaidReserve.raid_id == raid_id,
                        RaidReserve.user_id == user.id
                    )
                )
    
                result = await session.execute(
                    select(Raid).where(
                        Raid.raid_id == raid_id,  
                        Raid.guild_id == ctx.guild.id)
                    .options(
                        selectinload(Raid.roles),
                        selectinload(Raid.signups),
                        selectinload(Raid.reserves)
                    )
                )
    
                raid = result.scalar_one_or_none()
    
                count = sum(1 for s in raid.signups if s.role_id == role.id)
    
                embed = discord.Embed(
                    title=raid.name,
                    color=discord.Color.purple()
                )
    
                if count >= int(role.max_count):
                    session.add(RaidReserve(
                        raid_id=raid_id,
                        user_id=user.id
                    ))
                    embed.add_field(
                        name=f"You added to **reserves** (role full)",
                        value=""
                    )
                else:
                    session.add(RaidSignup(
                        raid_id=raid_id,
                        user_id=user.id,
                        role_id=role.id
                    ))
                    emoji = self.bot.get_emoji(role.emoji_id)
                    embed.add_field(
                        name="",
                        value=f"You were signed up as {emoji} {role.role_name} by <@{ctx.author.id}>"
                    )
                
                await session.commit()
                await RaidFunctions.update_raid_message(self, raid_id)
                await user.send(embed=embed)

    @commands.command(name="delsignup")
    @commands.has_guild_permissions(manage_channels=True)
    @commands.bot_has_permissions(send_messages=True)
    async def delete_signup_by_raid_id(self, ctx: commands.Context, raid_id: str, user: discord.Member):
        async with ctx.channel.typing():
            await ctx.message.delete(delay=5)
            async with SessionLocal() as session:
                result = await session.execute(
                    select(Raid)
                    .where(Raid.raid_id == raid_id)
                    .options(selectinload(Raid.roles))
    
                )
    
                raid = result.scalar_one_or_none()
    
                if not raid:
                    return await ctx.reply("Raid not found")
                
                await session.execute(
                    delete(RaidSignup).where(
                        RaidSignup.raid_id == raid_id,
                        RaidSignup.user_id == user.id
                    )
                )
    
                await session.execute(
                    delete(RaidReserve).where(
                        RaidReserve.raid_id == raid_id,
                        RaidReserve.user_id == user.id
                    )
                )
    
                await session.commit()
    
                embed = discord.Embed(
                    title=raid.name,
                    color=discord.Color.purple()
                )
    
                embed.add_field(
                    name="",
                    value=f"You were removed by {ctx.author.display_name}"
                )
    
                await RaidFunctions.update_raid_message(self, raid_id)
                await user.send(embed=embed)
    
    @create_raid.error
    async def create_raid_error(self, ctx: commands.Context, error: discord.DiscordException):
        async with ctx.channel.typing():
            if isinstance(error, commands.MissingPermissions):
                await ctx.message.delete(delay=5)
                await ctx.reply("### [ERROR] Access Denied.\nYou don't have permissions to create a Raid.", delete_after=15)
            elif isinstance(error, commands.MissingRequiredArgument) or isinstance(error, commands.BadArgument):
                await ctx.message.delete(delay=5)
                await ctx.reply("### [ERROR] Incorrect Syntax.\nUse `!help raids` for command syntax!", delete_after=15)
            else:
                raise error
    
    @add_signup_by_raid_id.error
    async def add_signup_error(self, ctx: commands.Context, error: discord.DiscordException):
        async with ctx.channel.typing():
            if isinstance(error, commands.MissingPermissions):
                await ctx.message.delete(delay=5)
                await ctx.reply("### [ERROR] Access Denied.\nYou don't have permission to Add Signups.", delete_after=15)
            elif isinstance(error, commands.MissingRequiredArgument) or isinstance(error, commands.BadArgument):
                await ctx.message.delete(delay=5)
                await ctx.reply("### [ERROR] Incorrect Synax.\nUse `!help signups` for command syntax!", delete_after=15)
            else:
                raise error
    
    @delete_signup_by_raid_id.error
    async def delete_signup_error(self, ctx: commands.Context, error: discord.DiscordException):
        async with ctx.channel.typing():
            if isinstance(error, commands.MissingPermissions):
                await ctx.message.delete(delay=5)
                await ctx.reply("### [ERROR] Access Denied.\nYou don't have permission to remove signups", delete_after=15)
            elif isinstance(error, commands.MissingRequiredArgument) or isinstance(error, commands.BadArgument):
                await ctx.message.delete(delay=5)
                await ctx.reply("### [ERROR] Incorrect Syntax.\nUse `!help signups` for command syntax!", delete_after=15)
            else:
                raise error
        
    


async def setup(bot: commands.Bot):
    await bot.add_cog(RaidCommands(bot))
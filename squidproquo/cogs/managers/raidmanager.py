import discord
from discord.ext import commands
from datetime import datetime
import uuid
from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload
from squidproquo.database import SessionLocal
from squidproquo.models import Raid, RaidRole, RaidSignup, RaidReserve, RaidTemplate

class RaidManager(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    CANCEL_EMOJI = "❌"
    BENCH_EMOJI = "🪑"
    
    async def get_raid(self, raid_id):
        async with SessionLocal() as session:
            result = await session.execute(
                select(Raid)
                .where(Raid.raid_id == raid_id)
                .options(
                    selectinload(Raid.roles),
                    selectinload(Raid.signups),
                    selectinload(Raid.reserves)
                )
            )
            raid = result.scalar_one_or_none()

            if not raid:
                return None

            return raid
        
    async def build_embed(self, raid):
        embed = discord.Embed(
            title=f"{raid.name}",
            timestamp=raid.datetime
        )

        embed.add_field(
            name="Date & Time",
            value=f"<t:{int(raid.datetime.timestamp())}:F>",
            inline=False
        )

        total_signed_up = 0
        total_capacity = 0

        for role in raid.roles:
            users = [s.user_id for s in raid.signups if s.role_id == role.id]
            total_signed_up += len(users)
            total_capacity += int(role.max_count)

        embed.add_field(
            name="Leader",
            value=f"<@{raid.leader_id}>",
            inline=True
        )

        embed.add_field(
            name="Slots",
            value=f"{total_signed_up}/{total_capacity}",
            inline=True
        )

        embed.add_field(
            name="**Roster**",
            value="",
            inline=False
        )

        for role in raid.roles:
            users = [s.user_id for s in raid.signups if s.role_id == role.id]
            emoji = self.bot.get_emoji(role.emoji_id)

            if users:
                user_list = "\n".join(f"<@{u}>" for u in users)
            else:
                user_list = "no signups yet"
            
            embed.add_field(
                name=f"{emoji} **{role.role_name}** ({len(users)}/{role.max_count})",
                value=user_list,
                inline=True
            )

        reserves = [r.user_id for r in getattr(raid, "reserves", [])]

        if reserves:
            embed.add_field(
                name="Bench",
                value="\n".join(f"<@{u}>" for u in reserves),
                inline=False
            )
        
        fill_ratio = (total_signed_up / total_capacity) if total_capacity else 0

        if fill_ratio >= 1:
            color = discord.Color.green()
        elif fill_ratio >= 0.5:
            color = discord.Color.gold()
        else:
            color = discord.Color.red()

        
        embed.color = color
        embed.set_footer(text=f"Raid ID: {raid.raid_id} | React to join • ❌ to leave")

        return embed
        
    @commands.command(name="createraid")
    @commands.has_guild_permissions(manage_channels=True)
    @commands.bot_has_permissions(send_messages=True)
    async def create_raid(self, ctx, template_id: int, date: str, time: str, *, raid_name: str = None):
        await ctx.message.delete(delay=1)

        try:
            dt = datetime.strptime(f"{date} {time}", "%m/%d/%Y %H:%M")
        except:
            return await ctx.send("Invalid date/time")
        
        raid_id = str(uuid.uuid4())[:8]

        async with SessionLocal() as session:
            result = await session.execute(
                select(RaidTemplate)
                .where(RaidTemplate.id == template_id)
                .options(selectinload(RaidTemplate.roles))
            )

            template = result.scalar_one_or_none()

            if not template:
                return await ctx.send("Template not found")
            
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

        raid = await self.get_raid(raid_id)
        embed = await self.build_embed(raid)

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
    
    async def remove_reactions(self, payload):
        channel = self.bot.get_channel(payload.channel_id)
        message = await channel.fetch_message(payload.message_id)
        user = payload.member
        await message.remove_reaction(payload.emoji, user)

    @commands.Cog.listener()
    async def on_raw_reaction_add(self, payload):
        if payload.user_id == self.bot.user.id:
            return
        
        async with SessionLocal() as session:
            result = await session.execute(
                select(Raid)
                .where(Raid.message_id == payload.message_id)
                .options(
                    selectinload(Raid.roles),
                    selectinload(Raid.signups),
                    selectinload(Raid.reserves)
                )
            )
            raid = result.scalar_one_or_none()

            if not raid:
                return

            user_id = payload.user_id

            if str(payload.emoji) == self.CANCEL_EMOJI:
                await session.execute(
                    delete(RaidSignup).where(
                        RaidSignup.raid_id == raid.raid_id,
                        RaidSignup.user_id == user_id
                    )
                )

                await session.execute(
                    delete(RaidReserve).where(
                        RaidReserve.raid_id == raid.raid_id,
                        RaidReserve.user_id == user_id
                    )
                )

                await session.commit()
                await self.update_raid_message(raid.raid_id)
                await self.remove_reactions(payload)
                return
            
            if str(payload.emoji) == self.BENCH_EMOJI:
                signed_up = any(s.user_id == user_id for s in raid.signups)
                if signed_up:
                    await session.execute(
                        delete(RaidSignup).where(
                            RaidSignup.raid_id == raid.raid_id,
                            RaidSignup.user_id == user_id
                        )
                    )
                    await session.commit()

                bench_warmer = any(r.user_id == user_id for r in raid.reserves)
                if bench_warmer:
                    return await self.remove_reactions(payload)
                
                session.add(RaidReserve(
                    raid_id=raid.raid_id,
                    user_id=user_id
                ))

                await session.commit()
                await self.update_raid_message(raid.raid_id)
                await self.remove_reactions(payload)
                return
            
            role = next(
                (r for r in raid.roles if r.emoji_id == payload.emoji.id),
                None
            )

            if not role:
                return
            
            await session.execute(
                delete(RaidSignup).where(
                    RaidSignup.raid_id == raid.raid_id,
                    RaidSignup.user_id == user_id
                )
            )
            
            await session.execute(
                delete(RaidReserve).where(
                    RaidReserve.raid_id == raid.raid_id,
                    RaidReserve.user_id == user_id
                )
            )
            
            result = await session.execute(
                select(Raid)
                .where(Raid.raid_id == raid.raid_id)
                .options(
                    selectinload(Raid.roles),
                    selectinload(Raid.signups),
                    selectinload(Raid.reserves)
                )
            )

            raid = result.scalar_one_or_none()

            count = sum( 1 for s in raid.signups if s.role_id == role.id)

            if count >= int(role.max_count):
                session.add(RaidReserve(
                    raid_id=raid.raid_id,
                    user_id=user_id
                ))
            else:
                session.add(RaidSignup(
                    raid_id=raid.raid_id,
                    user_id=user_id,
                    role_id=role.id
                ))
            
            await session.commit()
        
        await self.update_raid_message(raid.raid_id)
        await self.remove_reactions(payload)
    
    @commands.command(name="listraids")
    @commands.has_guild_permissions(manage_channels=True)
    @commands.bot_has_permissions(send_messages=True)
    async def list_raids(self, ctx):
        async with SessionLocal() as session:
            result = await session.execute(select(Raid).where(
                Raid.guild_id == ctx.guild.id,
                Raid.datetime >= datetime.now()
            ))
            raids = result.scalars().all()
        
        if not raids:
            await ctx.send("There are no upcoming raids")
            return
        
        embed = discord.Embed(title="Raids")

        for raid in raids:
            link = f"https://discord.com/channels/{ctx.guild.id}/{raid.channel_id}/{raid.message_id}"

            embed.add_field(
                name=raid.name,
                value=f"{raid.raid_id} | <t:{int(raid.datetime.timestamp())}:F> | [Jump to Raid]({link})",
                inline=False
            )
        
        await ctx.send(embed=embed)

    async def update_raid_message(self, raid_id):
        async with SessionLocal() as session:
            result = await session.execute(
                select(Raid)
                .where(Raid.raid_id == raid_id)
                .options(
                    selectinload(Raid.roles),
                    selectinload(Raid.signups),
                    selectinload(Raid.reserves)
                )
            )
            raid = result.scalar_one_or_none()

            if not raid:
                return

            channel = self.bot.get_channel(raid.channel_id)
            if not channel:
                return

            try:
                msg = await channel.fetch_message(raid.message_id)
            except:
                return

            embed = await self.build_embed(raid)
            await msg.edit(embed=embed)
    
    @commands.command(name="addsignup")
    @commands.has_guild_permissions(manage_channels=True)
    @commands.bot_has_permissions(send_messages=True)
    async def add_signup_by_raid_id(self, ctx, raid_id: str, user: discord.Member, *, role_input: str):
        await ctx.message.delete(delay=1)
        async with SessionLocal() as session:                
            result = await session.execute(
                select(Raid)
                .where(Raid.raid_id == raid_id)
                .options(selectinload(Raid.roles))

            )

            raid = result.scalar_one_or_none()

            if not raid:
                return await ctx.send("Raid not found")
            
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
                return await ctx.reply(f"Invalid role. Valid roles: {valid_roles}", delete_after=5)
            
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
            
            await self.update_raid_message(raid_id)
            await user.send(embed=embed)
    
    @commands.command(name="delsignup")
    @commands.has_guild_permissions(manage_channels=True)
    @commands.bot_has_permissions(send_messages=True)
    async def delete_signup_by_raid_id(self, ctx, raid_id: str, user: discord.Member):
        await ctx.message.delete(delay=1)
        async with SessionLocal() as session:
            result = await session.execute(
                select(Raid)
                .where(Raid.raid_id == raid_id)
                .options(selectinload(Raid.roles))

            )

            raid = result.scalar_one_or_none()

            if not raid:
                return await ctx.send("Raid not found")
            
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

            await self.update_raid_message(raid_id)
            await user.send(embed=embed)

        
    @commands.command(name="delraid")
    @commands.has_guild_permissions(manage_channels=True)
    @commands.bot_has_permissions(send_messages=True)
    async def delete_raid(self, ctx, raid_id: str):
        await ctx.message.delete(delay=1)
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
                return await ctx.reply("Raid not found", delete_after=5)
            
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
            await ctx.send(f"Raid `{raid_id}` has been deleted!", delete_after=10) 
                      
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

async def setup(bot):
    await bot.add_cog(RaidManager(bot))
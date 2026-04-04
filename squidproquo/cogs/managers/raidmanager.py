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

        embed.add_field(
            name="Leader",
            value=f"<@{raid.leader_id}>"
        )

        role_text = ""

        for role in raid.roles:
            users = [s.user_id for s in raid.signups if s.role_id == role.id]
            emoji = self.bot.get_emoji(role.emoji_id)

            role_text += f"{emoji} **{role.role_name}** ({len(users)}/{role.max_count})\n"
            if users:
                role_text += "\n".join(f"<@{u}>" for u in users) + "\n\n"
            
        if not role_text:
            role_text = "No signups yet"

        embed.add_field(
            name="Roster", 
            value=role_text,
            inline=False
        )

        reserves = [r.user_id for r in getattr(raid, "reserves", [])]

        if reserves:
            embed.add_field(
                name="Reserves",
                value="\n".join(f"<@{u}>" for u in reserves),
                inline=False
            )
        
        embed.set_footer(text=f"Raid ID: {raid.raid_id} | React to join • ❌ to leave")

        return embed
        
    @commands.command(name="createraid")
    async def create_raid(self, ctx, template_id: int, date: str, time: str):
        await ctx.message.delete()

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
            
            raid = Raid(
                raid_id=raid_id,
                name=template.name,
                type="Custom",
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
        await msg.add_reaction(self.CANCEL_EMOJI)
    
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
                channel = self.bot.get_channel(payload.channel_id)
                message = await channel.fetch_message(payload.message_id)
                user = payload.member
                await message.remove_reaction(payload.emoji, user)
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

        channel = self.bot.get_channel(payload.channel_id)
        message = await channel.fetch_message(payload.message_id)
        user = payload.member
        await message.remove_reaction(payload.emoji, user)
    
    @commands.command(name="listraids")
    async def list_raids(self, ctx):
        async with SessionLocal() as session:
            result = await session.execute(select(Raid).where(
                Raid.guild_id == ctx.guild.id
            ))
            raids = result.scalars().all()
        
        if not raids:
            await ctx.send("There are no upcoming raids")
            return
        
        embed = discord.Embed(title="Raids")

        for raid in raids:
            embed.add_field(
                name=raid.name,
                value=f"{raid.raid_id} | <t:{int(raid.datetime.timestamp())}:F>",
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
        
    @commands.command(name="delraid")
    async def delete_raid(self, ctx, raid_id: str):
        try:
            async with SessionLocal() as session:
                await session.execute(
                    delete(Raid).where(
                        Raid.raid_id == raid_id,
                        Raid.guild_id == ctx.guild.id
                    )
                )

                await session.commit()

                await ctx.send(f"Raid `{raid_id}` has been deleted!")
        except Exception as e:
            await ctx.send(f"[ERROR] {type(e).__name__}: {e}")

async def setup(bot):
    await bot.add_cog(RaidManager(bot))
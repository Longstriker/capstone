import discord
from discord.ext import commands
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from squidproquo.models import Raid
from squidproquo.database import SessionLocal

class RaidFunctions(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
    
    @staticmethod
    async def get_raid(raid_id):
        async with SessionLocal() as session:
            result = await session.execute(
                select(Raid)
                .where(
                    Raid.raid_id == raid_id
                )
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
        embed.set_footer(
            text=f"Raid ID: {raid.raid_id} | React to join • ❌ to leave"
        ) 

        return embed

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

            embed = await RaidFunctions.build_embed(self, raid)
            await msg.edit(embed=embed)
    
    async def remove_reactions(self, payload: discord.RawReactionActionEvent):
        channel = self.bot.get_channel(payload.channel_id)
        if channel is None:
            channel = await self.bot.fetch_channel(payload.channel_id)
        message = await channel.fetch_message(payload.message_id)
        user = payload.member or self.bot.get_user(payload.user_id)
        await message.remove_reaction(payload.emoji, user)

async def setup(bot):
    await bot.add_cog(RaidFunctions(bot))
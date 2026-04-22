import discord
from discord.ext import commands
from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload
from squidproquo.database import SessionLocal
from squidproquo.models import Raid, RaidReserve, RaidSignup
from squidproquo.cogs.raids.raidfunctions import RaidFunctions

class RaidListeners(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    CANCEL_EMOJI = "❌"
    BENCH_EMOJI = "🪑"

    @commands.Cog.listener()
    async def on_raw_reaction_add(self, payload: discord.RawReactionActionEvent):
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
                await RaidFunctions.update_raid_message(self, raid.raid_id)
                await RaidFunctions.remove_reactions(self, payload)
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
                    return await RaidFunctions.remove_reactions(self, payload)
                
                session.add(RaidReserve(
                    raid_id=raid.raid_id,
                    user_id=user_id
                ))

                await session.commit()
                await RaidFunctions.update_raid_message(self, raid.raid_id)
                await RaidFunctions.remove_reactions(self, payload)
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
        
        await RaidFunctions.update_raid_message(self, raid.raid_id)
        await RaidFunctions.remove_reactions(self, payload)

async def setup(bot: commands.Bot):
    await bot.add_cog(RaidListeners(bot))
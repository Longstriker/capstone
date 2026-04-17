from squidproquo.models import Base
from squidproquo.database import engine
import asyncio

async def init():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

def main():
    asyncio.run(init())
import asyncio
import aiohttp
import time
from dotenv import load_dotenv
from squidproquo.models import StreamNotify
from squidproquo.database import SessionLocal
from sqlalchemy import select, update
import os


load_dotenv()
TWITCH_CLIENT = os.getenv("TWITCH_CLIENT_ID")
TWITCH_SECRET = os.getenv("TWITCH_CLIENT_SECRET")
DISCORD_TOKEN = os.getenv("DISCORD_BOT_TOKEN")


class Twitchy:
    def __init__(self):
        self.access_token = None

    async def get_access_token(self, session):
        url = "https://id.twitch.tv/oauth2/token"
        params = {
            "client_id": TWITCH_CLIENT,
            "client_secret": TWITCH_SECRET,
            "grant_type": "client_credentials"
        }

        async with session.post(url, params=params) as resp:
            data = await resp.json()
            self.access_token = data["access_token"]

    async def fetch_live_streams(self, session, users):
        url = "https://api.twitch.tv/helix/streams"

        headers = {
            "Client-ID": TWITCH_CLIENT,
            "Authorization": f"Bearer {self.access_token}"
        }

        params = [("user_login", u) for u in users]

        async with session.get(url, headers=headers, params=params) as resp:
            data = await resp.json()
            return data.get("data", [])
        
    async def send_discord(self, channel_id, embeds):
        url = f"https://discord.com/api/v10/channels/{channel_id}/messages"

        payload = {
            "content": "@everyone",
            "embeds": embeds
        }

        headers = {
            "Authorization": f"Bot {DISCORD_TOKEN}",
            "Content-Type": "application/json"
        }

        async with aiohttp.ClientSession() as session:
            async with session.post(url, json=payload, headers=headers) as resp:

                if resp.status == 429:
                    retry = (await resp.json()).get("retry_after", 1)
                    await asyncio.sleep(retry)
                    return await self.send_discord(channel_id, embeds)
                if resp.status not in (200, 201):
                    text = await resp.text()
                    print(f"[ERROR] {resp.status} | {text}")
    
    def build_embed(self, data):
        return {
            "title": data["title"],
            "url": data["url"],
            "description": f"**{data['streamer']} is live!**\nPlaying **{data['game']}**",
            "color": 6570404,

            "image": {
                "url": data["thumbnail"]
            },

            "fields": [
                {
                    "name": "Viewers",
                    "value": str(data["viewers"]),
                    "inline": True
                },
                {
                    "name": "Game",
                    "value": data["game"] or "Unknown",
                    "inline": True
                }
            ],

            "timestamp": data["started_at"]
        }
            
    async def run(self):
        async with aiohttp.ClientSession() as http:
            await self.get_access_token(http)

            async with SessionLocal() as session:
                result = await session.execute(select(StreamNotify))
                rows = result.scalars().all()

                unique_streamers = list({row.streamer for row in rows})

                live_data = await self.fetch_live_streams(http, unique_streamers)
                
                stream_map = {s["user_login"]: s for s in live_data}

                channel_batches = {}


                for row in rows:
                    stream = stream_map.get(row.streamer)
                    currently_live = stream is not None

                    if currently_live and not row.is_live:
                        print(f"[LIVE] {row.streamer} -> Channel {row.channel_id}")

                        thumbnail = stream["thumbnail_url"].format(
                            width=1280,
                            height=720
                        ) + f"?t={int(time.time())}"

                        payload = {
                            "streamer": row.streamer,
                            "title": stream["title"],
                            "game": stream["game_name"],
                            "viewers": stream["viewer_count"],
                            "thumbnail": thumbnail,
                            "url": f"https://twitch.tv/{row.streamer}",
                            "started_at": stream["started_at"]
                        }

                        embed = self.build_embed(payload)

                        channel_batches.setdefault(row.channel_id, []).append(embed)

                        await session.execute(
                                update(StreamNotify)
                                .where(StreamNotify.id == row.id)
                                .values(is_live=True)
                            )
                    elif not currently_live and row.is_live:
                        print(f"[OFFLINE] {row.streamer} -> Channel {row.channel_id}")
                        
                        await session.execute(
                                update(StreamNotify)
                                .where(StreamNotify.id == row.id)
                                .values(is_live=False)
                            )
                await session.commit()
            
            for channel_id, embeds in channel_batches.items():

                for i in range(0, len(embeds), 10):
                    chunk = embeds[i:i+10]
                    await self.send_discord(channel_id, chunk)

async def main():
    twitch = Twitchy()
    while True:
        try:
            await twitch.run()
        except Exception as e:
            print(f"[ERROR] TWITCHY CRASHED OH NOOOO!!!!:\n{e}")

        print("sleeping 30 seconds before next check")
        await asyncio.sleep(30)

def checkytwitchy():
    asyncio.run(main())
        

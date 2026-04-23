import datetime
import discord
from dotenv import load_dotenv
from flask import Flask, redirect, url_for, render_template, request, flash
from flask_discord import DiscordOAuth2Session, requires_authorization, Unauthorized
import os
import requests
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker, selectinload
from squidproquo.database import DATABASE_URL
from squidproquo.models import Raid, RaidTemplate, RaidRole
from werkzeug.middleware.proxy_fix import ProxyFix
import uuid

app = Flask(__name__, static_folder='static')
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)

load_dotenv()

app.secret_key = os.getenv("SECRET_KEY")
app.config["DISCORD_CLIENT_ID"] = os.getenv("DISCORD_CLIENT_ID")
app.config["DISCORD_CLIENT_SECRET"] = os.getenv("DISCORD_CLIENT_SECRET")
app.config["DISCORD_REDIRECT_URI"] = os.getenv("DISCORD_REDIRECT_URI")
app.config.update(SESSION_COOKIE_TRUE=True, SESSION_COOKIE_SAMESITE="Lax")

discord = DiscordOAuth2Session(app)
BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN")

@app.route("/login")
def login():
    return discord.create_session()

@app.route("/logout")
def logout():
    discord.revoke()
    return redirect(url_for(".index"))

@app.route("/callback/")
def callback():
    discord.callback()
    return redirect(url_for(".dashboard"))

@app.errorhandler(Unauthorized)
def redirect_unauthorized(e):
    return redirect(url_for("login"))

@app.route("/dashboard/")
@requires_authorization
def dashboard():
    user = discord.fetch_user()
    user_guilds = discord.fetch_guilds()

    bot_resp = requests.get(
        "https://discord.com/api/v10/users/@me/guilds",
        headers={"Authorization": f"Bot {BOT_TOKEN}"}
    )
    bot_resp.raise_for_status()
    bot_ids = {g["id"] for g in bot_resp.json()}

    def get_id(g):
        return str(getattr(g, "id"))

    mutual = [g for g in user_guilds if get_id(g) in bot_ids]

    for g in mutual:
        channels_resp = requests.get(
            f"https://discord.com/api/v10/guilds/{g.id}/channels",
            headers={"Authorization": f"Bot {BOT_TOKEN}"}
        )
        channels_resp.raise_for_status()
        channels = channels_resp.json()
        text_channels = [c for c in channels if c["type"] == 0]
        g.channels = [{"id": c["id"], "name": c["name"]} for c in text_channels]

    mutual = [{"id": get_id(g), "name": getattr(g, "name", ""), "icon_url": getattr(g, "icon_url", None), "channels": getattr(g, "channels", [])} for g in mutual]

    # this is needed since flask doesnt use async functions like discord
    sync_url = DATABASE_URL.replace('+asyncpg', '')
    engine = create_engine(sync_url)
    Session = sessionmaker(engine)
    with Session() as session:
        for g in mutual:
            raids = session.execute(
                select(Raid).where(Raid.guild_id == int(g['id']), Raid.datetime > datetime.datetime.now())
            ).scalars().all()
            g['raids'] = [
                {
                    'raid_id': r.raid_id,
                    'name': r.name,
                    'type': r.type,
                    'datetime': r.datetime.strftime('%Y-%m-%d %H:%M'),
                    'leader_id': r.leader_id,
                    'channel_id': r.channel_id,
                    'message_id': r.message_id
                } for r in raids
            ]
            templates = session.execute(
                select(RaidTemplate).where(
                    (RaidTemplate.guild_id == int(g['id'])) | (RaidTemplate.is_public == True)
                )
            ).scalars().all()
            g['templates'] = [
                {
                    'id': t.id,
                    'name': t.name
                } for t in templates
            ]

    return render_template("dashboard.html", user=user, guilds=mutual)

@app.route("/create_raid", methods=["POST"])
@requires_authorization
def create_raid():
    user = discord.fetch_user()
    guild_id = request.form.get('guild_id')
    template_id = request.form.get('template_id')
    date = request.form.get('date')
    time = request.form.get('time')
    raid_name = request.form.get('raid_name')
    channel_id = request.form.get('channel_id')
    
    if not all([guild_id, template_id, date, time, channel_id]):
        flash("All fields are required")
        return redirect(url_for('dashboard'))
    
    try:
        dt = datetime.datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M")
    except ValueError:
        flash("Invalid date/time format")
        return redirect(url_for('dashboard'))
    
    user_guilds = discord.fetch_guilds()
    if not any(str(g.id) == guild_id for g in user_guilds):
        flash("You are not in this guild")
        return redirect(url_for('dashboard'))
    
    guild = next((g for g in user_guilds if str(g.id) == guild_id), None)
    
    if not getattr(guild.permissions, "manage_guild", False):
        flash("You need Manage Server permissions to create a raid")
        return redirect(url_for('dashboard'))
    
    if dt < datetime.datetime.now():
        flash("You cannot post a raid in the past")
        return redirect(url_for('dashboard'))
    
    
    raid_id = str(uuid.uuid4())[:8]
    sync_url = DATABASE_URL.replace('+asyncpg', '')
    engine = create_engine(sync_url)
    Session = sessionmaker(engine)
    with Session() as session:
        template = session.execute(
            select(RaidTemplate)
            .where(
                RaidTemplate.id == int(template_id))
        ).scalar_one_or_none()
        
        if not template:
            flash("Template not found")
            return redirect(url_for('dashboard'))
        
        if template.guild_id != int(guild_id) and not template.is_public:
            flash("Template not available for this guild")
            return redirect(url_for('dashboard'))
        
        if not raid_name:
            raid_name = template.name
        
        raid = Raid(
            raid_id=raid_id,
            name=raid_name,
            type=template.name,
            datetime=dt,
            leader_id=user.id,
            channel_id=int(channel_id),
            guild_id=int(guild_id),
            template_id=int(template_id),
        )
        
        session.add(raid)
        session.flush()
        
        for t_role in template.roles:
            session.add(RaidRole(
                raid_id=raid_id,
                template_role_id=t_role.id,
                role_name=t_role.role_name,
                max_count=t_role.max_count,
                emoji_id=t_role.emoji_id
            ))
        
        session.commit()
        
        raid = session.execute(
            select(Raid).where(Raid.raid_id == raid_id).options(selectinload(Raid.roles))
        ).scalar_one()
        
        embed_data = {
            "title": raid.name,
            "timestamp": raid.datetime.isoformat(),
            "fields": [],
            "footer": {
                "text": f"Raid ID: {raid.raid_id} | React to join • ❌ to leave"
            }
        }
        
        for role in raid.roles:
            emoji_str = ""
            if role.emoji_id:
                try:
                    emoji_guild_id = "425034034591301638" if int(template_id) in range(1, 7) else guild_id
                    emoji_resp = requests.get(
                        f"https://discord.com/api/v10/guilds/{emoji_guild_id}/emojis/{role.emoji_id}",
                        headers={"Authorization": f"Bot {BOT_TOKEN}"}
                    )
                    if emoji_resp.status_code == 200:
                        emoji_data = emoji_resp.json()
                        emoji_str = f"<:{emoji_data['name']}:{role.emoji_id}> "
                except Exception as e:
                    print(e)
            
            embed_data["fields"].append({
                "name": f"{emoji_str}**{role.role_name}** (0/{role.max_count})",
                "value": "no signups yet",
                "inline": True
            })
        
        message_data = {
            "content": "@everyone",
            "embeds": [embed_data]
        }
        
        msg_resp = requests.post(
            f"https://discord.com/api/v10/channels/{channel_id}/messages",
            headers={"Authorization": f"Bot {BOT_TOKEN}", "Content-Type": "application/json"},
            json=message_data
        )
        msg_resp.raise_for_status()
        message = msg_resp.json()
        
        raid.message_id = message["id"]
        session.commit()
        
        for role in raid.roles:
            if role.emoji_id:
                try:
                    emoji_guild_id = "425034034591301638" if int(template_id) in range(1, 7) else guild_id
                    emoji_resp = requests.get(
                        f"https://discord.com/api/v10/guilds/{emoji_guild_id}/emojis/{role.emoji_id}",
                        headers={"Authorization": f"Bot {BOT_TOKEN}"}
                    )
                    if emoji_resp.status_code == 200:
                        emoji_data = emoji_resp.json()
                        emoji_str = f"{emoji_data['name']}:{role.emoji_id}"
                        requests.put(
                            f"https://discord.com/api/v10/channels/{channel_id}/messages/{message['id']}/reactions/{emoji_str}/@me",
                            headers={"Authorization": f"Bot {BOT_TOKEN}"}
                        )
                except Exception as e:
                    print(e)
        
        for emoji in ["🪑", "❌"]:
            try:
                requests.put(
                    f"https://discord.com/api/v10/channels/{channel_id}/messages/{message['id']}/reactions/{emoji}/@me",
                    headers={"Authorization": f"Bot {BOT_TOKEN}"}
                )
            except Exception as e:
                print(e)
    
    flash(f"Raid '{raid_name} - {raid_id}' created successfully!")
    return redirect(url_for('dashboard'))

@app.route("/delete_raid", methods=["POST"])
@requires_authorization
def delete_raid():
    raid_id = request.form.get('raid_id')
    
    sync_url = DATABASE_URL.replace('+asyncpg', '')
    engine = create_engine(sync_url)
    Session = sessionmaker(engine)
    
    with Session() as session:
        raid = session.execute(
            select(Raid).where(Raid.raid_id == raid_id)
        ).scalar_one_or_none()
        
        
        user_guilds = discord.fetch_guilds()
        guild = next((g for g in user_guilds if str(g.id) == str(raid.guild_id)), None)
        
        if not getattr(guild.permissions, "manage_guild", False):
            flash("You need Manage Server permissions to delete a raid")
            return redirect(url_for('dashboard'))
        
        if raid.message_id and raid.channel_id:
            try:
                delete_resp = requests.delete(
                    f"https://discord.com/api/v10/channels/{raid.channel_id}/messages/{raid.message_id}",
                    headers={"Authorization": f"Bot {BOT_TOKEN}"}
                )
                delete_resp.raise_for_status()
            except Exception as e:
                flash("Warning: Raid deleted from database but Discord message deletion failed")
        
        session.delete(raid)
        session.commit()
        
        flash(f"Raid '{raid.name} - {raid_id}' deleted successfully!")
    
    return redirect(url_for('dashboard'))

@app.route("/documentation/")
def documentation():
    try:
        user = discord.fetch_user()
    except:
        user = None
    return render_template("documentation.html", user=user)


@app.route("/")
def index():
    try:
        user = discord.fetch_user()
    except:
        user = None
    return render_template("index.html", user=user)

def main():
    app.run(host="127.0.0.1", debug=True)
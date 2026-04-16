import discord
from flask import Flask, redirect, url_for, render_template
from flask_discord import DiscordOAuth2Session, requires_authorization, Unauthorized
from dotenv import load_dotenv
import requests
import os

app = Flask(__name__)

load_dotenv()

app.secret_key = os.getenv("SECRET_KEY")
os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "true"

app.config["DISCORD_CLIENT_ID"] = os.getenv("DISCORD_CLIENT_ID")
app.config["DISCORD_CLIENT_SECRET"] = os.getenv("DISCORD_CLIENT_SECRET")
app.config["DISCORD_REDIRECT_URI"] = os.getenv("DISCORD_REDIRECT_URI")

discord = DiscordOAuth2Session(app)
BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN")

@app.route("/login")
def login():
    return discord.create_session()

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

    mutual = [{"id": get_id(g), "name": getattr(g, "name", "")} for g in mutual]

    return render_template("dashboard.html", user=user, guilds=mutual)


@app.route("/")
def index():
    return render_template("index.html")

def main():
    app.run(host="0.0.0.0", debug=True)
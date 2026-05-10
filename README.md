# Nolan Hines 276 Capstone Project

[Presentation](https://docs.google.com/presentation/d/1zB7aV4wUpaZJBnJzx7rn0NFr8BofpZOwn0pmOLEymOw/edit?slide=id.p#slide=id.p)

## Run Your Own

[**Changelog**](https://gitlab.cnsalab.net/nhines/capstone/-/blob/main/CHANGELOG.md)

**Prerequisites:**

- Python>=3.12
- PostgreSQL Server
  - With database and superuser
  - Note down database name, username, user password, and database hostname
- Discord Bot Token
  - [Guide to make a Bot Account](https://discordpy.readthedocs.io/en/stable/discord.html)

**Discord Bot Guide** (I won't make a guide for flask or twitch look at the code and figure out the variables yourself LMAO)

- Clone Repo
  - `git clone https://gitlab.cnsalab.net/nhines/capstone.git`

- Navigate into repo
  - `cd capstone`

- Put discord token and database access token in /squidproquo/.env
  - DISCORD_BOT_TOKEN format: `DISCORD_BOT_TOKEN={TOKEN}`
  - DATABASE_ACCESS_URL format: `DATABASE_ACCESS_URL=postgresql+asyncpg://{USERNAME}:{PASSWORD}@{HOSTNAME/IP}/{DATABASE}`

- Create Python Virtual Environment
  - `python{3} -m venv venv`

- Activate Virtual Environment
  - Windows: `.\venv\Scripts\acivate`
  - Linux: `. ./venv/bin/activate`

- Install Dependencies
  - `pip install -e .`

- Run bot
  - `squid`

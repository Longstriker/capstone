# Nolan Hines 276 Capstone Project

## Run Your Own

[**Changelog**](https://gitlab.cnsalab.net/nhines/capstone/-/blob/712486e67ada1f4e166322f2ae04b04e4ad67f58/CHANGELOG.md)

**Prerequisites:**

- Python>=3.12
- Discord Bot Token
  - [Guide to make a Bot Account](https://discordpy.readthedocs.io/en/stable/discord.html)

**Guide**

- Clone Repo
  - `git clone https://gitlab.cnsalab.net/nhines/capstone.git`

- Navigate into repo
  - `cd capstone`

- Put discord token in /squidproquo/.env
  - In this format: `DISCORD_BOT_TOKEN={TOKEN}`

- Create Python Virtual Environment
  - `python{3} -m venv venv`

- Activate Virtual Environment
  - Windows: `.\venv\Scripts\acivate`
  - Linux: `. ./venv/bin/activate`

- Install Dependencies
  - `pip install -e .`

- Run bot
  - `squid`

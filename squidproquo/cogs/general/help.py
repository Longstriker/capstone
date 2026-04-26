from datetime import datetime
import discord
from discord.ext import commands

class HelpCommand(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.command(name="help")
    async def help_command(self, ctx: commands.Context, category: str = None):
        async with ctx.channel.typing():
            embed = discord.Embed(
                title="Squid Pro Quo Help",
                color=discord.Color.dark_gold(),
                timestamp=datetime.now()
            )

            embed.set_thumbnail(
                url=self.bot.user.display_avatar.url
            )

            if category is None:
                embed.add_field(
                    name="**Command Category**",
                    value="-# Use !help (category) to get more help.",
                    inline=False,
                )
                embed.add_field(
                    name="General Commands",
                    value="-# `!help general`",
                    inline=False,
                )
                embed.add_field(
                    name="Honeypot Commands",
                    value="-# `!help honeypot`",
                    inline=False,
                )
                embed.add_field(
                    name="Streamer Commands",
                    value="-# `!help streamer`",
                    inline=False
                )
                embed.add_field(
                    name="Logging Commands",
                    value="-# `!help logs`",
                    inline=False,
                )
                embed.add_field(
                    name="Moderation Commands",
                    value="-# `!help moderation`",
                    inline=False,
                )
                embed.add_field(
                    name="Raid Management Commands",
                    value="-# `!help raids`",
                    inline=False,
                )
                embed.add_field(
                    name="Raid Signup Commands",
                    value="-# `!help signups`",
                    inline=False
                )
                embed.add_field(
                    name="Template Management Commands",
                    value="-# `!help templates`",
                    inline=False,
                )
                embed.add_field(
                    name="Template Role Commands",
                    value="-# `!help roles`"
                )

            if category:
                lower_category = category.lower()
                if lower_category == "general":
                    embed.add_field(
                        name="**General Commands**",
                        value="-# `!help general`",
                        inline=False,
                    )
                    embed.add_field(
                        name="!ping",
                        value="Prints the bots latency to the server.",
                        inline=False,
                    )
                    embed.add_field(
                        name="!roll [SIDES] [TIMES]",
                        value="Rolls an X sided dice X times." \
                        "\n-# Example Usage:" \
                        "\n```!roll 100 25" \
                        "\n- This will roll 25 100-sided dice```",
                        inline=False
                    )
                    embed.add_field(
                        name="!userinfo [USER]",
                        value="Gets information about a specified user or youself." \
                        "\n-# Example Usage:" \
                        "\n```!userinfo " \
                        "\n- Print information about yourself" \
                        "\n!userinfo @tim " \
                        "\n- Prints information about @tim```"
                    )
                    embed.add_field(
                        name="!purge [# OF MESSAGES]",
                        value="Deletes x messages in the current channel.",
                        inline=False
                    )
                
                elif "honey" in lower_category:
                    embed.add_field(
                        name="**Honeypot Commands**",
                        value="-# `!help honeypot`",
                        inline=False,
                    )
                    embed.add_field(
                        name="!createhoneypot",
                        value="Create a honeypot in the channel this command is executed in." \
                        "\n-# Any further message sent in this channel will cause that user to be banned!",
                        inline=False
                    )
                    embed.add_field(
                        name="!delhoneypot",
                        value="Deletes a honeypot channel." \
                        "\n-# Execute this command in a honeypot channel or it won't do anything!",
                        inline=False
                    )

                elif "log" in lower_category:
                    embed.add_field(
                        name="**Logging Commands**",
                        value="-# `!help logs`",
                        inline=False,
                    )
                    embed.add_field(
                        name="!setlogchannel",
                        value="Makes the channel this command is executed in your log channel." \
                        "\n-# All logged events will be sent to this channel!",
                        inline=False
                    )
                    embed.add_field(
                        name="!dellogchannel",
                        value="Removes your servers log channel." \
                        "\n-# It doesn't matter what channel its executed in.",
                        inline=False
                    )
                
                elif "mod" in lower_category:
                    embed.add_field(
                        name="**Moderation Commands**",
                        value="-# `!help moderation`",
                        inline=False,
                    )
                    embed.add_field(
                        name="!mute [USER] [SECONDS] [REASON]",
                        value="Mutes the specified user for X seconds preventing them from typing or joining voice channels." \
                        "\n-# Example Usage:" \
                        "\n`!mute @tim 300 Spamming`",
                        inline=False
                    )
                    embed.add_field(
                        name="!unmute [USER] [REASON]",
                        value="This removes an existing mute from the specified user." \
                        "\n-# Example Usage:" \
                        "\n`!unmute @tim GOOD BOY`",
                        inline=False
                    )
                    embed.add_field(
                        name="!kick [USER] [REASON]",
                        value="Kicks the specified user from the server." \
                        "\n-# Example Usage:" \
                        "\n`!kick @tim Broke Rules`",
                        inline=False
                    )
                    embed.add_field(
                        name="!ban [USER] [REASON]",
                        value="Bans the specified user from the server." \
                        "\n-# Example Usage:" \
                        "\n`!ban @tim Broke Rules Extremely`",
                        inline=False
                    )
                    embed.add_field(
                        name="!unban [USER ID]",
                        value="Removes the ban on a specified user id." \
                        "\n-#  Example Usage:" \
                        "\n`!unban 565026807213195275`" \
                        "\n-# THIS HAS TO BE THE USERS ID!",
                        inline=False
                    )

                elif "raid" in lower_category:
                    embed.add_field(
                        name="**Raid Management Commands**",
                        value="-# `!help raid`",
                        inline=False
                    )
                    embed.add_field(
                        name="!createraid [TEMPLATE ID] [DATE] [TIME] [RAID NAME]",
                        value="Creates a raid based on specified template id, date, time, and optionally a raid name." \
                        "\n-# Example Usage:" \
                        "\n`!createraid 5 05/13/2026 20:00 WE RUN THESE STREETS`" \
                        "\n-# This will create a new raid signup for 05/13/2026 at 8 PM using template #5 called 'WE RUN THESE STREETS'",
                        inline=False
                    )
                    embed.add_field(
                        name="!listraids",
                        value="Lists all upcoming raids for your server.",
                        inline=False
                    )
                    embed.add_field(
                        name="!delraid [RAID ID]",
                        value="Deletes a raid and signup embed based on specified Raid ID." \
                        "\n-# Example Usage:" \
                        "\n`!delraid d0ac6640`" \
                        "\n-# This will delete raid d0ac6640 and inform any signed up users that it was cancelled!" \
                        "\n-# You can find the raid ID using !listraids or at the bottom of the signup embed!",
                        inline=False
                    )

                elif "signup" in lower_category:
                    embed.add_field(
                        name="**Signup Commands**",
                        value="-# `!help signup`",
                        inline=False
                    )
                    embed.add_field(
                        name="!addsignup [RAID ID] [USER] [ROLE]",
                        value="Manually signs a user up to a specified raid and role." \
                        "\n-# Example Usage:" \
                        "\n`!addsign d0ac6640 @tim Tank`" \
                        "\n-# This will add @tim to the Tank role on raid d0ac6640",
                        inline=False
                    )
                    embed.add_field(
                        name="!delsignup [RAID ID] [USER]",
                        value="Manually remove a user from a specified raid." \
                        "\n-# Example Usage:" \
                        "\n`!delsignup d0ac6640 @tim`" \
                        "\n-# This will remove @tim from raid d0ac6640",
                        inline=False
                    )
                    embed.add_field(
                        name="",
                        value="-# You can find the Raid ID at the bottom of the signup embed or by using !listraids",
                        inline=False
                    )

                elif "template" in lower_category:
                    embed.add_field(
                        name="**Template Management Commands**",
                        value="-# `!help template`",
                        inline=False
                    )
                    embed.add_field(
                        name="!createtemplate [TEMPLATE NAME]",
                        value="Creates a Template to use in raid creation with a specified name." \
                        "\n-# Example Usage:" \
                        "\n`!createtemplate 8 MAN PVP GROUP`" \
                        "\n-# This will create a Template named `8 MAN PVP GROUP` and return the ID for further manupulation",
                        inline=False
                    )
                    embed.add_field(
                        name="!listtemplates",
                        value="Lists all available Templates you can use to make raids from." \
                        "\n-# NOTE: There are 6 default Raid Templates for The Elder Scrolls Online",
                        inline=False
                    )
                    embed.add_field(
                        name="!deltemplate [TEMPLATE ID]",
                        value="Deletes an existing template you created by the specified Template ID." \
                        "\n-# You can find Template ID using !listtemplates command",
                        inline=False
                    )

                elif "role" in lower_category:
                    embed.add_field(
                        name="**Template Role Commands**",
                        value="-# `!help template`",
                        inline=False
                    )
                    embed.add_field(
                        name="!addrole [TEMPLATE ID] [MAX COUNT] [EMOJI] [ROLE NAME]",
                        value="Adds a role to a specified id." \
                        "\n-# Example Usage:" \
                        "\n`!addrole 5 15 :banana: Banana Soldier`" \
                        "\n-# This will add the Role `Banana Soldier` to Template `5` with the `banana` emoji "
                        "with a max signup of `15`",
                        inline=False
                    )
                    embed.add_field(
                        name="!listroles",
                        value="Lists all roles for an existing template.",
                        inline=False
                    )
                    embed.add_field(
                        name="!delrole [TEMPLATE ID] [ROLE ID]",
                        value="Deletes a specified role from the specified template." \
                        "\n-# Example Usage:" \
                        "\n`!delrole 5 14`" \
                        "\n-# This will delete role `14` from Template `5`",
                        inline=False
                    )
                    embed.add_field(
                        name="",
                        value="-# You can use `!listemplates` to find Template IDs" \
                        "\n-# You can use `!listroles [TEMPLATE ID]` to find Role IDs"
                    )
                
                elif "streamer" in lower_category:
                    embed.add_field(
                        name="**Streamer Notification Commands**",
                        value="-# `!help streamer`",
                        inline=False
                    )
                    embed.add_field(
                        name="!addstreamer [STREAMER] (CHANNEL)",
                        value="Adds a Stream Notification Embed Location for when [STREAMER] goes live" \
                        "\n-# Example Usage:" \
                        "\n`!addstreamer tim #general`" \
                        "\n-# This will put live notifications for tim in #general chat" \
                        "\n-# NOTE: Channel is optional and will default to whatever channel you execute the command",
                        inline=False
                    )
                    embed.add_field(
                        name="!liststreamers",
                        value="Lists all streamers and what channels their notifications will be sent in.",
                        inline=False
                    )
                    embed.add_field(
                        name="!delstreamer [STREAMER]",
                        value="Remove a Stream Notification for the specified Streamer" \
                        "\n-# Example Usage:" \
                        "\n`!delstreamer tim`",
                        inline=False
                    )
                
                else:
                    return await ctx.reply("### [ERROR] Help Error.\n-# Category doesn't exist! Use `!help` to get available categories.", delete_after=20)                    
            
            embed.set_footer(
                text=f"Guild ID: {ctx.guild.id} • !help {"" if category is None else category}"
            )
            await ctx.reply(ctx.author.mention, embed=embed)

async def setup(bot: commands.Bot):
    await bot.add_cog(HelpCommand(bot))
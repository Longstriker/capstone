import discord
from discord.ext import commands
from squidproquo.cogs.general.streamnotifications import StreamerNotifications
from squidproquo.cogs.raids.raidcommands import RaidCommands
from squidproquo.cogs.raids.roles.rolecommands import RoleCommands

class AddCommand(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.command(name="add")
    @commands.has_guild_permissions(manage_channels=True)
    @commands.has_permissions(send_messages=True)
    async def add_command(self, ctx: commands.Context, *args):
        async with ctx.channel.typing():
            await ctx.message.delete(delay=5)
            if not args:
                raise commands.BadArgument
            
            if "streamer" in args[0]:
                if len(args) == 1:
                    return await ctx.reply("### [ERROR] !add error.\n-# No Enough Arguments. Please specify a streamer!.", delete_after=15)
                if len(args) == 2:
                    streamer = args[1]
                    return await StreamerNotifications.add_twitch_streamer(ctx, streamer, ctx.channel)
                if len(args) == 3:
                    streamer = args[1]
                    channel = args[2]
                    if "<" in channel:
                        try:
                            channel_id = int(channel.lstrip("<#").rstrip(">"))
                        except Exception:
                            return await ctx.reply("### [ERROR] !add Error.\n-# Invalid Channel. Please tag or use Channel ID, Example: `#general` or `1371552551928991744`.", delete_after=15)
                    
                    else:
                        try:
                            channel_id = int(channel)
                        except Exception:
                            return await ctx.reply("### [ERROR] !add Error.\n-# Invalid Channel. Please tag or use Channel ID, Example: `#general` or `1371552551928991744`.", delete_after=15)
                    
                    channel = await ctx.guild.fetch_channel(channel_id)
                    if channel is None:
                        channel = ctx.guild.get_channel(channel_id)
            
                    return await StreamerNotifications.add_twitch_streamer(ctx, streamer, channel)
                if len(args) > 3:
                    raise commands.BadArgument
                
            if "signup" in args[0]:
                if len(args) < 3:
                    raise commands.BadArgument
                elif len(args) >= 4 and len(args) <= 10:
                    raid_id = str(args[1])
                    user_mention = str(args[2])
                    if "<" in user_mention:
                        try:
                            user_id = int(user_mention.lstrip("<@").rstrip(">"))
                        except Exception:
                            return await ctx.reply("### [ERROR] !add signup Error.\n-# Invalid User. Please tag the user, Example `!add signup 9ec25fcf @Longstriker healer`.", delete_after=15)
                    user = await ctx.guild.fetch_member(user_id)                    
                    role_input = args[3:]
                    return await RaidCommands.add_signup_by_raid_id(self, ctx, raid_id, user, *role_input)

            if "role" in args[0]:
                if len(args) < 4:
                    raise commands.BadArgument
                elif len(args) >= 5 and len(args) <= 10:
                    template_id = int(args[1])
                    max_count = int(args[2])
                    emoji = str(args[3])
                    role_name = args[4:]
                    return await RoleCommands.add_role_by_template_id(ctx, template_id, max_count, emoji, *role_name)
                elif len(args) > 11:
                    return await ctx.reply("Please keep your Role Name to 7 words or shower!", delete_after=15)
            
            else:
                raise commands.BadArgument

    @add_command.error
    async def add_error(self, ctx: commands.Context, error: discord.DiscordException):
        async with ctx.channel.typing():
            if isinstance(error, commands.MissingPermissions):
                await ctx.message.delete(delay=5)
                await ctx.reply(f"### [ERROR] Access Denied.\n-# You don't have permission to use {ctx.message.content}", delete_after=15)
            elif isinstance(error, commands.BadArgument):
                await ctx.message.delete(delay=5)
                await ctx.send("### [ERROR] Incorrect Syntax.\n-# Use `!help add` for command syntax!", delete_after=15)
            else:
                raise error


async def setup(bot: commands.Bot):
    await bot.add_cog(AddCommand(bot))
import discord
from discord.ext import commands
from squidproquo.cogs.general.honeypot import HoneyPotCmdsListener
from squidproquo.cogs.general.streamnotifications import StreamerNotifications
from squidproquo.cogs.logs.logcommands import LogCommands
from squidproquo.cogs.raids.raidcommands import RaidCommands
from squidproquo.cogs.raids.roles.rolecommands import RoleCommands
from squidproquo.cogs.raids.templates.templatecommands import TemplateCommands
from squidproquo.cogs.raids.templates.templatefunctions import TemplateFunctions

class DeleteCommand(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
    
    @commands.command(name="delete")
    @commands.has_guild_permissions(manage_channels=True)
    @commands.bot_has_guild_permissions(send_messages=True)
    async def delete_command(self, ctx: commands.Context, *args):
        async with ctx.channel.typing():
            await ctx.message.delete(delay=5)
            if not args:
                raise commands.BadArgument
            
            if "log" in args[0]:
                return await LogCommands.delete_log_channel(ctx)
            
            if "streamer" in args[0]:
                if len(args) == 2:
                    streamer = args[1]
                    return await StreamerNotifications.delete_twitch_streamer(ctx, streamer)
                else:
                    raise commands.BadArgument
            
            if "raid" in args[0]:
                if len(args) == 1:
                    return await RaidCommands.list_raids(ctx)
                if len(args) == 2:
                    raid_id = args[1]
                    return await RaidCommands.delete_raid(self, ctx, raid_id)
                else:
                    raise commands.BadArgument

            if "honey" in args[0]:
                return await HoneyPotCmdsListener.delete_honeypot(ctx)
            
            if "signup" in args[0]:
                if len(args) == 2 or len(args) == 1:
                    return await RaidCommands.list_raids(ctx)
                if len(args) == 3:
                    raid_id = str(args[1])
                    user_mention = str(args[2])
                    if "<" in user_mention:
                        try:
                            user_id = user_mention.lstrip("<@").rstrip(">")
                        except Exception:
                            return await ctx.reply("### [ERROR] `!delete signup` Error.\n-# Invalid User. Please tag the user, Example `!delete signup 9ec25fcf @Longstriker`.", delete_after=15)
                        user = await ctx.guild.fetch_member(user_id)
                        return await RaidCommands.delete_signup_by_raid_id(self, ctx, raid_id, user)
                else:
                    raise commands.BadArgument   

            if "template" in args[0]:
                if len(args) == 1:
                    raise commands.BadArgument
                if len(args) == 2:
                    try:
                        template_id = int(args[1])
                    except Exception:
                        return await ctx.reply("### [ERROR] `!delete template` Error.\n-# Invalid Template ID. Use `!list templates` for available Templates!", delete_after=15)
                    return await TemplateCommands.delete_template_by_id(ctx, template_id)
                else:
                    raise commands.BadArgument

            if "role" in args[0]:
                if len(args) == 1:
                    return await TemplateCommands.list_templates(ctx)
                if len(args) == 2:
                    try: 
                        template_id = int(args[1]) 
                    except Exception:
                        raise commands.BadArgument
                    if await TemplateFunctions.check_template(ctx, template_id):
                        await ctx.reply(f"### [INFO] Only Template ID Provided.\n-# Below are the roles on Template: `{template_id}`", delete_after=15)
                        return await RoleCommands.list_roles_by_template_id(self, ctx, template_id)
                    else:
                        raise commands.BadArgument
                if len(args) == 3:
                    try:
                        template_id = int(args[1])
                        role_id = int(args[2])
                    except:
                        return await ctx.reply("### [ERROR] `!delete role` Error.\n-# Either Template ID or Role ID weren't an Integer!", delete_after=15)
                    return await RoleCommands.delete_role_by_template_id(ctx, template_id, role_id)
                else:
                    raise commands.BadArgument            
            
            else:
                raise commands.BadArgument
            
    @delete_command.error
    async def delete_error(self, ctx: commands.Context, error: discord.DiscordException):
        async with ctx.channel.typing():
            if isinstance(error, commands.MissingPermissions):
                await ctx.message.delete(delay=5)
                await ctx.reply(f"### [ERROR] Access Denied.\n-# You don't have permission to use {ctx.message.content}!", delete_after=15)
            elif isinstance(error, commands.BadArgument):
                await ctx.message.delete(delay=5)
                await ctx.reply("### [ERROR] Incorrect Syntax.\n-# Use `!help delete` for command syntax!", delete_after=15)
            else:
                raise error


async def setup(bot: commands.Bot):
    await bot.add_cog(DeleteCommand(bot))
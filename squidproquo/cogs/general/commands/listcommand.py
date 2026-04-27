import discord
from discord.ext import commands
from squidproquo.cogs.general.streamnotifications import StreamerNotifications
from squidproquo.cogs.raids.raidcommands import RaidCommands
from squidproquo.cogs.raids.roles.rolecommands import RoleCommands
from squidproquo.cogs.raids.templates.templatecommands import TemplateCommands

class ListCommand(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
    
    @commands.command(name="list")
    @commands.has_guild_permissions(manage_channels=True)
    @commands.bot_has_guild_permissions(send_messages=True)
    async def list_command(self, ctx: commands.Context, *args):
        async with ctx.channel.typing():
            await ctx.message.delete(delay=5)
            if not args:
                raise commands.BadArgument
            
            if "raid" in args[0]:
                return await RaidCommands.list_raids(ctx)
            
            if "streamer" in args[0]:
                return await StreamerNotifications.list_twitch_streamers(ctx)
            
            if "template" in args[0]:
                if len(args) == 1:
                    return await TemplateCommands.list_templates(ctx)
                if len(args) == 2:
                    try:
                        template_page = int(args[1])
                        return await TemplateCommands.list_templates(ctx, template_page)
                    except Exception:
                        raise commands.BadArgument
                if len(args) > 2:
                    raise commands.BadArgument
    
            if "roles" in args[0]:
                if len(args) == 1:
                    raise commands.BadArgument
                if len(args) == 2:
                    try:
                        template_id = int(args[1])
                        return await RoleCommands.list_roles_by_template_id(self, ctx, template_id)
                    except Exception:
                        raise commands.BadArgument
                if len(args) > 2:
                    raise commands.BadArgument
            
            else:
                raise commands.BadArgument

    @list_command.error
    async def list_command_error(self, ctx: commands.Context, error: discord.DiscordException):
        async with ctx.channel.typing():
            if isinstance(error, commands.MissingPermissions):
                await ctx.message.delete(delay=5)
                await ctx.reply(f"### [ERROR] Access Denied.\n-# You don't have permission to use `{ctx.message.content}`", delete_after=15)
            elif isinstance(error, commands.BadArgument):
                await ctx.message.delete(delay=5)
                await ctx.reply("### [ERROR] Incorrect Syntax.\n-# Use `!help list` for command syntax!", delete_after=15)
            else:
                raise error


async def setup(bot: commands.Bot):
    await bot.add_cog(ListCommand(bot))
import discord
from discord.ext import commands
from squidproquo.cogs.general.honeypot import HoneyPotCmdsListener
from squidproquo.cogs.raids.raidcommands import RaidCommands
from squidproquo.cogs.raids.templates.templatecommands import TemplateCommands

class CreateCommand(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
    
    @commands.command(name="create")
    @commands.has_guild_permissions(manage_channels=True)
    @commands.bot_has_guild_permissions(send_messages=True)
    async def create_command(self, ctx: commands.Context, *args):
        async with ctx.channel.typing():
            await ctx.message.delete(delay=5)
            if not args:
                raise commands.BadArgument
            
            if "raid" in args[0]:
                if len(args) < 4:
                    raise commands.BadArgument
                if len(args) >= 4 and len(args) <= 10:
                    try:
                        template_id = int(args[1])
                    except Exception:
                        raise commands.BadArgument
                    date = args[2]
                    time = args[3]
                    if len(args) == 4:
                        return await RaidCommands.create_raid(self, ctx, template_id, date, time)

                    if len(args) >= 5 and len(args) <= 11:
                        raid_name = args[4:]
                        return await RaidCommands.create_raid(self, ctx, template_id, date, time, *raid_name)
                if len(args) > 11:
                    return await ctx.reply("### [ERROR] Raid Name Too Long!\n-# Please keep Raid Names 7 words or shorter!", delete_after=15)
     
            if "honeypot" in args[0]:
                return await HoneyPotCmdsListener.create_honeypot(ctx)

            if "template" in args[0]:
                if len(args) == 1:
                    return await ctx.reply("### [ERROR] Missing Template Name!\n-# Please include a Name in your command, Example `!create template Example`!", delete_after=15)
                if len(args) >= 2 and len(args) < 10:
                    template_name = args[1:]
                    return await TemplateCommands.create_template(ctx, *template_name)
                if len(args) >= 9:
                    return await ctx.reply("### [ERROR] Template Name Too Long!\n-# Please keep Template Names 7 words or shorter!", delete_after=15)

            else:
                raise commands.BadArgument
    
    @create_command.error
    async def create_error(self, ctx: commands.Context, error: discord.DiscordException):
        async with ctx.channel.typing():
            if isinstance(error, commands.MissingPermissions):
                await ctx.message.delete(delay=5)
                await ctx.reply(f"### [ERROR] Access Denied.\n-# You don't have permission to use `{ctx.message.content}`", delete_after=15)
            elif isinstance(error, commands.BadArgument):
                await ctx.message.delete(delay=5)
                await ctx.reply("### [ERROR] Incorrect Syntax.\n-# Use `!help create` for command syntax!", delete_after=15)
            else:
                raise error


async def setup(bot: commands.Bot):
    await bot.add_cog(CreateCommand(bot))
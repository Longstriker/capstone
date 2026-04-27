import discord
from discord.ext import commands
from squidproquo.cogs.logs.logmodifications import LogModifications

class EditCommand(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.log_category_dict = {
            "log_channels": "Channel Logging",
            "log_emojis": "Emoji Logging",
            "log_members": "Member Logging",
            "log_messages": "Message Logging",
            "log_moderation": "Moderation Logging",
            "log_server": "Server Logging"
        }
    
    @commands.command(name="edit")
    @commands.has_guild_permissions(manage_channels=True)
    @commands.bot_has_guild_permissions(send_messages=True)
    async def edit_command(self, ctx: commands.Context, *args):
        async with ctx.channel.typing():
            await ctx.message.delete(delay=5)
            if not args:
                raise commands.BadArgument

            if "log" in args[0]:
                if len(args) == 1:
                    current_status = []
                    for key, value in self.log_category_dict.items():
                        status = await LogModifications.check_status(ctx.guild.id, key)
                        current_status.append(f"{value} -> {"Enabled" if status else "Disabled"}")
                    return await ctx.send("Current Log Status:\n" + "\n".join(current_status))
                
                if len(args) == 2:
                    if "channel" in args[1]:
                        status = await LogModifications.check_status(ctx.guild.id, "log_channels")
                        return await ctx.send(f"Channel Logging is `{"Enabled" if status else "Disabled"}`.\nUse `!edit logs channel {"off" if status else "on"}` to toggle it!", delete_after=15)
                    
                    elif "emoji" in args[1]:
                        status = await LogModifications.check_status(ctx.guild.id, "log_emojis")
                        return await ctx.send(f"Emoji Logging is `{"Enabled" if status else "Disabled"}`.\nUse `!edit logs emoji {"off" if status else "on"}` to toggle it!", delete_after=15)
                    
                    elif "member" in args[1]:
                        status = await LogModifications.check_status(ctx.guild.id, "log_members")
                        return await ctx.send(f"Member Logging is `{"Enabled" if status else "Disabled"}`.\nUse `!edit logs member {"off" if status else "on"}` to toggle it!", delete_after=15)
                    
                    elif "message" in args[1]:
                        status = await LogModifications.check_status(ctx.guild.id, "log_messages")
                        return await ctx.send(f"Message Logging is `{"Enabled" if status else "Disabled"}`.\nUse `!edit logs message {"off" if status else "on"}` to toggle it!", delete_after=15)
                    
                    elif "mod" in args[1]:
                        status = await LogModifications.check_status(ctx.guild.id, "log_moderation")
                        return await ctx.send(f"Moderation Logging is `{"Enabled" if status else "Disabled"}`.\nUse `!edit logs moderation {"off" if status else "on"}` to toggle it!", delete_after=15)
                    
                    elif "server" in args[1]:
                        status = await LogModifications.check_status(ctx.guild.id, "log_server")
                        return await ctx.send(f"Server Logging is `{"Enabled" if status else "Disabled"}`.\nUse `!edit logs server {"off" if status else "on"}` to toggle it!", delete_after=15)                                                                                

                    else:
                        raise commands.BadArgument
                
                if len(args) == 3:
                    arg = str(args[2])
                    if arg.lower() == "on" or arg.lower() == "true":
                        toggle = True
                    elif arg.lower() == "off" or arg.lower() == "false":
                        toggle = False
                    else:    
                        raise commands.BadArgument
                    
                    if "channel" in args[1]:                            
                        if toggle is not None:
                            await LogModifications.toggle_logging(ctx, toggle, "log_channels", "Channel Logging")
                    
                    elif "emoji" in args[1]:                           
                        if toggle is not None:
                            await LogModifications.toggle_logging(ctx, toggle, "log_emojis", "Emoji Logging")

                    elif "member" in args[1]:
                        if toggle is not None:
                            await LogModifications.toggle_logging(ctx, toggle, "log_members", "Member Logging")

                    elif "message" in args[1]:
                        if toggle is not None:
                            await LogModifications.toggle_logging(ctx, toggle, "log_messages", "Message Logging")

                    elif "mod" in args[1]:
                        if toggle is not None:
                            await LogModifications.toggle_logging(ctx, toggle, "log_moderation", "Moderation Logging")

                    elif "server" in args[1]:
                        if toggle is not None:
                            await LogModifications.toggle_logging(ctx, toggle, "log_server", "Server Logging")

                    else:
                        raise commands.BadArgument 

                if len(args) > 3:
                    raise commands.BadArgument

            else:
                raise commands.BadArgument
    
    @edit_command.error
    async def edit_error(self, ctx: commands.Context, error: discord.DiscordException):
        async with ctx.channel.typing():
            if isinstance(error, commands.MissingPermissions):
                await ctx.message.delete(delay=5)
                await ctx.send(f"### [ERROR] Access Denied.\n-# You don't have permission to use `{ctx.message.content}`", delete_after=15)
            elif isinstance(error, commands.BadArgument):
                await ctx.message.delete(delay=5)
                await ctx.send("### [ERROR] Incorrect Syntax.\n-# Use `!help edit` for command syntax!", delete_after=15)
            else:
                raise error


async def setup(bot: commands.Bot):
    await bot.add_cog(EditCommand(bot))
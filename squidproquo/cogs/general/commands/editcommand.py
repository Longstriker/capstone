import discord
from discord.ext import commands
import squidproquo
from ..streamnotifications import StreamerNotifications
from squidproquo.cogs.logs.logmodifications import LogModifications
from squidproquo.models import Logger


class EditCommand(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
    
    @commands.command(name="edit")
    @commands.has_guild_permissions(manage_guild=True)
    @commands.bot_has_guild_permissions(send_messages=True)
    async def edit_command(self, ctx: commands.Context, *args):
        try:
            async with ctx.channel.typing():
                if not args:
                    #TODO
                    return await ctx.send("ERROR")
                
                if "log" in args[0]:
                    if len(args) == 1:
                        current_status = ["log_channels", "log_emojis", "log_members", "log_messages", "log_moderation", "log_server"]
                        status = []
                        for banana in current_status:
                            split = await LogModifications.check_status(ctx.guild.id, banana)
                            status.append(f"{banana} -> {split}")
                        return await ctx.send("Current Log Status:\n" + "\n".join(status))
                    
                    if len(args) == 2:
                        #TODO
                        return await ctx.send("NOT ENOUGH ARGUMENTS!!")
                    
                    if len(args) == 3:
                        arg = str(args[2])
                        if arg.lower() == "on" or arg.lower() == "true":
                            toggle = True
                        elif arg.lower() == "off" or arg.lower() == "false":
                            toggle = False
                        else:    
                            #TODO
                            return await ctx.send(f"ERROR USE ON OR OFF NOT {arg}")
                        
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
                            #TODO
                            print("nope")  

                    if len(args) > 3:
                        #TODO
                        return await ctx.send("TOO MANY ARGUMENTS")
                
                if "test" in args[0]:
                    return print("noppers!")
        except Exception as e:
            print(e)



async def setup(bot: commands.Bot):
    await bot.add_cog(EditCommand(bot))
# Changelog

## 2026-03-18 - 30 Minutes

- Created Repo
- Copied over 266 final files

## 2026-03-23 - 2 Hours

- Researched Web solutions
  - Django vs Flask vs C# MVC

- Started initial database schema

## 2026-03-25 - 4 Hours

- SQLAlchemy
  - Models created
  - Database Connection
  - Database schema implemented

- Deciding between Django and Flask right now for web server

- Requested an Ubuntu VM so I can start development testing

- Tomorrow I will invest time in seeing how to make my raid signups more flexible

## 2026-03-26 - 2 Hours

- CI/CD implementation

## 2026-04-01 - 5 Hours

- Initial Templating Work
  - Creating a Ttemplate
  - Adding roles/emoji to template
    - Adding emojis to existing roles
  - List Roles/Emojis in existing templates

- Initial Work for Dynamic Raids
  - Dynamic embed
  - Ported 2 commands from static raid creator
    - createraid
    - listraids

## 2026-04-02 - 5 Hours

- Database Models
  - Fixed the Integrity issues
    - More cascading
  - Added Guild ID for scalability in multiple servers

- Templating
  - Role names are now multi-wordable
  - Now you can list templates instead of just roles in a single template
  - Delete Templates
  - Create, List, and Delete will now only work with templates made in your discord server (technically called a guild)

- Raids
  - Now you can delete raids
  - Create, List, and Delete will now only work with raids made in your discord server instead of being able to see literally every raid in the database

- Versioning
  - Version bump to 0.3.2 to keep in line with [Semantic Versioning](https://semver.org/)
    - Templating is a minor feature

## 2026-04-03 - 5 Hours

- Templating
  - Removed setemoji command and set_role_emoji_by_template function
    - Emojis are required at role creation now and not nullable
  - Template names are now multi-wordable
  - Fixed some whitespace issues that was causing some `session.commit()` to fall out of scope on some of the functions resulting in the database not being updated
  - Adjusted Template Functions for Better Clarity (This ensure I know what these functions do at just a glance)
    - `add_role_by_template` -> `add_role_by_template_id`
    - `list_roles_by_template` -> `list_roles_by_template_id`
    - `delete_role_by_template` -> `delete_role_by_template_id`
    - `delete_template` -> `delete_template_by_id`
  - Refactored the code alittle to group template commands together and role commands together
    - Thinking about move the role commands to a seperate "RoleManager" file for better readability and organization
  - Added a format check for `add_role_by_template_id` to ensure that emoji put it is in the required format of `\:emoji_name:`
    - This allow me to remove a bunch of checks on that were unnecessary

- Raids
  - Role emojis are new part of the embed so you can match the emoji with the reaction message
  - Reactions now reset after signing up and you are added to the roster
  - Dropped my hardcoded cancel emoji below my **init** function for my sake

- Models
  - Emojis cannot be nullable

- To-Do List
  - Fleshed out a lot of my project into the list so we shall see

- Versioning
  - Version bump to 0.3.3

## 2026-04-05 - 4 Hours

- Templating
  - Permissions Checking for user and bot
  - Removed emoji testing command that I shouldn't have included
  - `!deltemplate` command
    - Made it so you can only delete templates made by your discord server
      - before it was that only the creator of the template could delete it but what if the creator left the server? edge case fix :D
  - `!listtemplates` command
    - Sorted the result of my sql query by id to ensure that templates are printed in order
  - `PROTECTED_TEMPLATES` CONSTANT
    - Array to store the ID values of my default templates to protect them on template manipulation commands

- Raid
  - Permissions Checking for user and bot
  - `build_embed` function
    - will have a slot/capacity field for a quicker glance of if theres spots
    - embed formatting change `Date & Time -> Leader & Slots -> Roster`
    - will color itself based on how many people are signed up, at 0% capacity its red, 50%+ its gold, 100% its green meaning full
    - removed debug `try/except`
  - `delete_raid` function
    - removed debug `try/except`
  - `!listraids` command
    - will now only list upcoming raids and not every raid ever
    - will now also provide a link to the raid now for easier navigating back to the signups

- To-Do List
  - Removed Permissions checking

- Default SQL DML (defaultdata.sql)
  - Default Templates
    - 12 Man Trials
      - 2 Tank, 2 Healer, 8 DDs
      - 1 Tank, 2 Healer, 9 DDs
      - 3 Tank, 2 Healer, 7 DDs
      - 1 Tank, 1 Healer, 10 DDs
    - 4 Man Dungeons
      - 1 Tank, 3 DDs
      - 1 Tank, 1 Healer, 2 DDs

## 2026-04-06 - 3 Hours

- Models
  - Adjusted some relationships for better querying

- `!adduser`
  - can now manually add a user to a raid by using raid id, @'ing user and providing role name or emoji

## 2026-04-08 - 2 Hours

- Raids
  - Fix bug with `!createraid`
    - It should be a raid.template_id = t_role.id not raid.id = t_role.id this was setting a raid.id into a unique reference lmao
  - Renamed `!adduser` to `!addsignup`
    - Updated its function name aswell to `add_signup_by_raid_id`
    - Simple Syntax `!addsignup {raid_id} {@USERNAME} {ROLE_NAME}`
  - Added `!delsignup` command to manually remove a member from signups
    - Follows same logic that `!adduser` has
      - Syntax `!delsignup {raid_id} {@USERNAME}`
  - Adjusted `!delraid`
    - Will now delete the raid signup message aswell

## 2026-04-09 - 2 Hours

- Raids
  - Adjusted `!delraid`
    - Will now notify all people signed up or on reserved list if the raid was deleted

- To-Do List
  - Added me a todo list to allow people to signup for a bench/reserve list at the start of signups and now just when a role fills up

## 2026-04-10 - 4 Hours

- Raids
  - Added `remove_reactions` functions
    - I was duplicating a lot of code for removing a reactions from a message so I made a seperate function
  - Added `BENCH_EMOJI` constant
  - Adjusted `on_raw_reaction_add`
    - Implemented being able to slot yourself on the bench

- Honeypot
  - Stemmed from [this reddit post](https://www.reddit.com/r/discordapp/comments/1sgynz7/how_to_autoban_people/)
  - Added `!createhoneypot`
    - Makes a honey pot channel
  - Added `on_message` listener
    - Checks if a message has been sent in a honey pot channel
    - If a message has been sent that user gets banned :)
  - Added !delhoneypot`
    - Removes honey pot channel and embed

- Logs
  - Adjusted `LOG_CHANNEL_ID` constant
    - Different discord server im testing in than 266
      - This will eventually be changed to a dynamic thing that supports multiple server
  - Fixed `on_mod_ban` function
    - fixed erroneous indentation

- Models
  - Added `HoneyPot` class
    - Allows storage of message_id, channel_id, and guild_id of honeypot

- To-Do List
  - Removed bench from raid since I finished that this morning

## 2026-04-11 - 4.5 Hours (7:30 PM - 12 AM)

- Honeypot
  - Adjusted `!createhoneypot`
    - Fixed needed permissions to invoke the command
  - Adjusted `!delhoneypot`
    - Added needed permissions to invoke the command

- Logs
  - Removed `LOG_CHANNEL_ID` constant
    - Unneeded now
  - Added `!setlogchannel`
    - Add channel id and guild id from where the command was executed to support the bot in multiple servers
  - Adjusted all `_send_log` calls to include the guild_id that the log will be sent in

- [Webserver](https://squidproquo.cnsalab.net/)
  - Added CNSACA Root Certificate
  - Setup nginx
    - Added sites-available file to handle requests
      - Forces users to https
      - Currently points to static site at /var/www/squidproquo.cnsalab.net
        - This will be changed to proxy to flask port 5000 when I get around to webserver stuffs
      - Added proxy for flask webserver (commented out for now)
  - Add bash script (/opt/certs/renew.sh) to get new certificates and restart nginx
  - Setup cronjob to run the bash script every day at midnight since certs only last 24 hours

- Models
  - Added `logger` class
    - Allows storage of channel_id and guild_id that i can retrieve for log feature

- To-Do List
  - Added a `Refactoring` to-do category
    - some of these changes have ended with a lot of files being 300+ lines of code, especially with the logging to do list that will make the logging file alone like 1000+ loc with everything I want to log I want to split raid into called functions vs commands, for templates I want just move all role commands to a seperate file even though they affect templates?, and for logging ill split it into like moderation, message, voice, etc to make it easier to find different functions
  - Logging
    - Removed hardcoded log channel
      - its now dynamic and set by the guild owner
    - Removed database schema update
      - Added Model classs
    - Added a delete command to implement
    - Fix the log channel bug lmao

## 2026-04-12 - 11.5 hours (12 - 3 AM) (12 - 6:30 PM) (7:30 - 9:30 PM)

- Refactoring
  - Cogs
    - Listeners
      - Removed folder
    - HoneyPot
      - Moved into general sinces its just a fun feature I added based off a reddit post and comments
    - Logs
      - Now has its own folder
      - Split Logs Into Seperate Files
        - logcommands
          - `!setlogchannel` - DONE
          - `!dellogchannel` - DONE
        - logfunctions
          - `send_log` - DONE
          - `create_embed` - DONE
          - Added `shared_guild_ids` function
            - returns a set of guild ids
          - Added `send_log_to_all_guilds` function
            - listeners on users dont have a guild attached so I have to call `shared_guild_ids` to get all the guild ids a specific user is in then I can log to those guilds when they change their avatar, username, or global nickname
          - Added `diff_overwrites` functions
            - Compares two dictionary of permissions to see what changed this actually took me like 2 hours :(
        - logmoderation
          - `member leave server` - DONE
          - `mod kick` - DONE
          - `mod ban` - DONE
          - `mod unban` - DONE
          - `mod timeout` - DONE
          - `mod remove timeout` - DONE
        - logmessages
          - `message deletion` - DONE
          - `message edit` - DONE
          - `message purge` - DONE
        - logmembers
          - `member join server` - DONE
          - `member role update` - DONE
          - `avatar changes` - DONE
          - `name changes` - DONE
            - server-based nickname changes
            - global-based nickname changes
            - actual username changes
        - logchannels
          - `join voice channel` - DONE
          - `leave voice channel` - DONE
          - `channel permissions update` - DONE
          - `channel creation` - DONE
          - `channel deletion` - DONE
        - logservers
          - `role creation` - DONE
          - `role update` - DONE
          - `role deletion` - DONE
          - `server updates` - DONE
            - server name changes
            - server description changes
            - server verification changes
            - server icon changes
            - server banner changes
            - afk channel changes
            - afk timeout changes
            - system channge changes
            - server explicit content filter changes
            - server default notification changes (from only @mention to everyone)
            - server owner changes
          - logemojis
            - `emoji creation` - DONE
            - `emoji updates` - DONE
            - `emoji deletion` - DONE

- Logs
  - Adjusted `!setlogchannel`
    - Now checks to see if the guild already has a log channel
      - If does it prevents a new only from being created and prints an error that points the user to the current log channel
  - Added `!dellogchannel`
    - Checks to see if a log channel exists
      - If doesn't exist it returns an error
      - If does exist it will delete it from the database

- Timeout
  - Adjusted `!timeout`
    - Now `!mute`
  - Adjusted `!untimeout`
    - Now `!unmute`
  - Added dispatch for logging

- README.md
  - Finally put some text into it
  - Install and Run Instructions

- To-Do List
  - Logging
    - Added Module based logging goal
    - Finally finished all logging features in this 11.5 hour day

- CHANGELOG.md
  - Times
    - started time tracking and not just hour tracking

- Versioning
  - Bumped Versioning sinces its an arbitrary number anyway lmao

## 2026-04-15 - 2.5 Hours (12:15 - 12:45 PM) (2:00 - 3:30 PM) (10:50 - 12:30 PM)

- Refactoring
  - Cogs
    - Raids
      - Split into Seperate subdirectorys
        - raidfunctions
          - `build_embed` - DONE
          - `get_raid` - DONE
          - `remove_reactions` - DONE
          - `update_raid_message` - DONE
        - raidcommands
          - `!createraid` - DONE
          - `!listraids` - DONE
          - `!delsignup` - DONE
          - `!addsignup` - DONE
          - `!delsignup` - DONE
        - raidlisteners
          - `on_raw_reaction_add` - DONE

- Raids
  - Adjusted `!delraid`
    - Embed that sends to users is now properly titled.

- Logs
  - Fixed `on_purge`
    - Lists how many were deleted and not how many the user wants to delete
      - Fixes a case where there is less messages in a channel than how many the admin wants to delete

- Database
  - Moved `DATABASE_ACCESS_URL` from being hardcoded to being an environmental variable

- Moderation
  - Adjusted All Error Messages
  - Fixed purge dispatch

- README.md
  - Update Changelog
    - Link now works everytime changelog changes
  - Updated Prerequisites
    - Now includes needing a postgres database with username and password
  - Updated Instructions
    - Now includes database environment variable

- Flask
  - Initial hello world
  - Reverse Proxy

- CI/CD
  - Updated ENV variable
    - Now includes database url
  - Adjusted `deploy.sh`
    - Now makes system servicce for flask webserver

- PyProject.toml
  - Added flask
    - Dependency
    - Script

- To-Do List
  - Refactoring
    - Remove Raids Section

## 2026-04-16 - 6 Hours (2:40 - 4:50 PM) (6:30 - 10:20 PM)

- Refactoring
  - Managers
    - Split into Seperate subdirectorys
      - Templates
        - templatecommands
          - `!createtemplate` - DONE
          - `!listtemplates` - DONE
          - `!deltemplate` - DONE
      - Roles
        - rolecommands
          - `!addrole` - DONE
          - `!listroles` - DONE
          - `!delrole` - DONE

- Flask Webserver
  - Discord OAuth (Login and Logout)
  - Initial Folder Structure
  - Templates
    - dashboard.html
      - Mutual servers between you and the bot so we can do viewing and creating events
    - index.html
      - Basic information about the bot
    - documentation.html
      - All commands and features that my bot supports

- Templates
  - Fixed "!listtemplates"
    - When having more than 25 ish templates it would just error out
      - Now uses pages

- To-Do List
  - Finished Some Website components
    - Discord OAuth
    - Frontend
      - Basic frontpage
      - dashboard page
  - Added documentation page
  - Removed Refactoring Since I Finished

- Documentation
  - Started writing documentation for documentation.html
    - `docs.md`

- Models
  - Fixed an autoincrement bug
    - Now it will autoincrement better?

## 2026-04-19 - 2.5 Hours (7:30 - 10:00 PM)

- General Commmands
  - Added `!roll`
    - Example Usage: `!roll 25 2`
      - This will roll two 25 sided dice

- Flask Webserver
  - documentation.html Finished (For now till I add more features)

- Documentation
  - Finished `docs.md`

## 2026-04-20 - 2.5 Hours (1:30 - 4:00 PM)

- General
  - Adjust `!roll`
    - Better message formatting
    - Added a null check for amount of dice since you have to atleast have one (bug fixer)

- Flask Webserver
  - Dashboard
    - Discord Syncing
      - Lists upcoming raids
      - Create and post a raid to a discord server
  - Documentation
    - Adjusted '!addrole'
      - Make sure to note that the emoji you add to a template has to be in the server
        - Will add this to my !help refactor

- ToDo
  - Adjusted Website Sections
    - Finished
      - Viewing Raids
      - Raid Creation
    - Added
      - Make sure only permitted people can post raids
      - Add raid deletion

- pyproject
  - added psycopg2 dependancy
  - Version Bump to 0.5.0 For website being almost finished and in beta basically

## 2026-04-21 - 5 Hours (5:00 - 8:00 PM) (11:00 PM - 1:00 AM)

- !roll
  - Adjusted the min roll
    - I forgot how dice work :)

- Help Command Overhaul
  - Removed default dynamic `!help`
    - Removed help options on decorators since I am doing it manually
  - Added custom `!help`
    - Completely custom responses
    - Will list the categories and you can do !help (category) to get the individual commands
      - Complete Command Syntax and Example Usage

- Flask Webserver
  - Documentation
    - Added `!purge`
  - Added permissions check to create raid

- Documentation
  - Added `!purge`
    - Completely skipped it the first time around lol

- ToDo
  - Removed `Help Command Overhaul` Section
    - Implemented 04-21-2026
  - Adjusted `Error Handling`
    - I will be doing command based error message to report command based issues better
    - Global Error handing sounded great until I looked into it

## 2026-04-22 - 8 Hours (12:00 - 4:30 PM) (5:00 - 7:30 PM) (9:30 - 10:30 PM)

- Global
  - For all Functions added `commands.Context` data type to `ctx`
    - Allowing for better auto complete
  - For all Functions added `commands.Bot` date type to `bot`
    - Allowing for better auto complete
  - For all Error Functions added `discord.DiscordException` data type to `error`
    - Allowing for better auto complete
  - For all Commands added `async with ctx.channel.typing()`
    - Allowing for a visual indicator that the bot is doing something
  - Updated Message Deletion
    - This is to clean up channels but at the same time it was way to short So I am updating my standards
      - User Messages will be deleted after 5 seconds now (up from 1)
      - Errors and General Bot Responses will be deleted after 15 seconds (up from 5)
        - Exemptions:
          - `!ping`
          - `!userinfo`
          - `!roll`
          - `!listraids`
          - `!listroles`
          - `!listttemplates`
          - Any `!help`

- Raid Commands
  - Re-Ordered Code
    - Moved delete raid function about the signup commands
  - Updated all Null/None check Error Messages
  - Added Error Messages For:
    - `!createraid` - `!listraids` - `!delraid` - `!addsignup` - `!delsignup`
      - Missing Permissions
      - Bad Arguments
      - Missing Arguments

- Moderation Commands
  - Adjusted `!ban`
    - Server Owner can now ban no matter what role they are
  - Adjusted `!unban`
    - Verifies if the member_id given is a possible snowflake ID
      - Discord IDs has to be between 17-20 numbers long
  - Adjusted `!kick`
    - Server Owner can now kick no matter what role they are
  - Adjusted `!mute`
    - Server Owner can now mute no matter what role they are
  - Adjusted Error Messages For:
    - `!purge`
    - `!mute`
    - `!unmute`
    - `!kick`
    - `!ban`
    - `!unban`

- General Commands
  - Added Error Messages For:
    - `!userinfo` - `!roll`
      - Bad Argument

- Help Command
  - Adjusted Error Message
    - No longer an embed following the rest of the error messages

- Honeypot Commands
  - Adjusted Honeypot logic
    - Won't ban anyone with a higher top role then themselves
      - Fixes bug where it would try to ban literally everyone
    - It will mention the person who fell for the honeypot correctly
  - Added Error Messages For:
    - `!createhoneypot` - `!delhoneypot`
      - Missing Permissions

- Log Commands
  - Added Error Messages For:
    - `!setlogchannel` - `!dellogchannel`
      - Missing Permissions

- Role Commands
  - Adjusted `!addrole`
    - Now checks to see if emoji is in the server rather then accept any emoji
      - This fixes a flask issue
        - If you create a raid from the dashboard using a template that has emojis from an external server it couldn't use those emojis and ruined the signup
  - Adjusted `!listroles`
    - Removed emoji checking since its no longer nullable (hasn't been for weeks)
  - Adjusted `!delrole`
    - Now checks to see if a role and template actually exists
      - Before it would just say it deleted the role regardless
    - Added message deletion
  - Added Error Messages For:
    - `!addrole` - `!listroles` - `!delrole`
      - Missing Permissions
      - Bad Arguments
      - Missing Arguments

- Template Commands
  - Added Error Messages For:
    - `!createtemplate` - `!listtemplates` - `!deltemplate`
      - Missing Permissions
      - Bad Arguments
      - Missing Arguments

- ToDo List
  - Removed most of the Error Handling
    - Still have to figure out if I want to log Errors it into a database or file or something
  - Logging Modules is no longer a Maybe I want to do it
  - Added Data Harvesting Section
    - Might be a troll might not :)
  - Finished Website

- Flask Webserver
  - Raid Deletion

## 2026-04-23 - 5.5 Hours (11:30 PM - 1:30 AM) (3:00 - 4:30 PM) (8:50 - 10:50 PM)

- twitch.py
  - Uses Twitch API to check if a streamer is live every 30 seconds
    - If recently Live it will notify the channels tracking the streamer
      - I built in chunk sending aswell
    - If offline it will update the database accordingly

- Stream Notification Manager
  - Added '!addstreamer`
    - Allows the tracking of twitch streams
  - Added `!liststreamers`
    - Lists streamers you are tracking
  - Add `!delstreamer`
    - Removes the tracking of a twitch streamer

- Models
  - Added StreamNotify Table
    - This allows the storage of:
      - Channel Ids (int)
      - Guild Ids (int)
      - streamer (string)
      - is_live (boolean)
  - Adjusted Logging Table
    - Guilds now auto enable all logging categories on log channel creation
      - This will soon be a feature to disable/enable on demand

- Logs Commands
  - When a log channel is made it just sets all values to True for now

- pyproject
  - Added twitch script so I can start a service for it

- Help & Documentation.html
  - Added Streamer Commands
  - Updated All Commands to include syntax

- deploy.sh
  - Added Twitch script

- docs.md
  - Removed
    - Duplicated data

- ToDo List
  - Removed Twitch notification section
    - It too me so long to just do twitch I don;t want to mess with youtube or any game update API

## 2026-04-24 2 Hours (2:30 - 4:30 PM)

- New `!edit` Command
  - If second value contains `log` it allows you to disable an reenable our different log types
    - All it does as of this commit is mark it as true/false in database I will do the work to actually disable logging this weekend or later today

## 2026-04-25 3.5 Hours (11:00 - 11:30 AM ) (8:30 - 11:30 PM)

- Twitch Notifications
  - Adjusted embed
    - Removed viewers
      - Literal waste of space since if a streamer just went live its gonna be like 0 every single time

- Purge
  - Moved from moderation to general since its not that much of a moderation command and more for general cleanup

- Logging
  - Now checks if their category is enabled before sending a log message (I did the ability to toggle them yesterday):
    - Following Categories:
      - Channels
      - Emojis
      - Members
      - Messages
      - Moderation
      - Server
  - Moved some of the if return checks outside of the db query so it doesn't have to do db checks returns anyway

- Command Reworks
  - Added Base Commands
  - Moved Logs
    - `!set log`
    - `!delete log`
  - Moved Streamer
    - `!add streamer`
    - `!delete streamer`

- TODO COMMENTS
  - Added some TODO Comments to my code
    - most of these are error messages that I will have to change after updating commands
      - It will happen after updating commands -> updating !help

- Todo List
  - Removed Logging
    - You can now toggle logging categories for your server
  - Adjusted Error Handling
    - I want to log errors to database so ill make a errors function to call
  - Added Command Rework Section
    - Read TO-DO on this commit for better understanding of what I want to do.
  - Commented out Data Harvesting Section
    - Although a fun idea I don't think I have the time to work on it (or care too tbh)

## 2026-04-26 5 Hours (4:15 - 9:15 PM)

- Global
  - Message Deletion Standards
    - user inputs 5 seconds
    - bot replys 15
      - Exceptions:
        - `!list` commands
        - General Commands except Purge
  - Pulled typing() out of the staticmethods
  - Pulled Message Deletion out of the staticmethods

- Command Rework
  - Adjusted `!edit`
    - If you do `!edit logs (category)`
      - It will now print the current status of the category and a helpful toggle command
    - Added in Error Messages
  - Adjusted `!add`
    - Added in Error Messages
    - Added `!add signup` replacing `!addsignup`
    - Added `!add role` replacing `!addrole`
  - Adjusted `!list`
    - Added `!list raids` replacing `!listraids`
    - Added `!list streamers` replacing `!liststreamers`
    - Added `!list templates` replacing `!listtemplates`
    - Added `!list roles` replacing `!listroles`
  - Adjusted `!create`
    - Added `!create raid` replacing `!createraid`
    - Added `!create honeypot` replacing `!createhoneypot`
    - Added `!create templates` replacing `!createtemplate`
  - Adjusted `!delete`
    - Added `!delete raid` replacing `!delraid`
    - Added `!delete honeypot` replacing `!delhoneypot`
    - Added `!delete signup` replacing `!delsignup`
    - Added `!delete templates` replacing `!deltemplate`
    - Added `!delete role` replacing `!delrole`

## 2026-04-27 2 Hours (12:15 - 2:15 PM)

- Help Command
  - Updated all Help Commands following the Command Rework
  - Added in Help Commands for the following commands:
    - `!add`
    - `!create`
    - `!delete`
    - `!list`
    - `!set`
    - `!edit`

- Webserver
  - Updated documentation page following the Command Rework

## 2026-04-29 1.5 Hours (1:30 - 3:00 PM)

- Honeypot
  - Removed some debug messages
  - changed variable name for easier quick glance

- Starting Working on Presentation
  - https://docs.google.com/presentation/d/1zB7aV4wUpaZJBnJzx7rn0NFr8BofpZOwn0pmOLEymOw/

## 2026-05-06 0.5 Hours (8:30 - 9:00 PM)

- Finished Presentation

- Removed Todo list since finished

- Removed unused model

## 2026-05-09 1 Hour (8:00 - 9:00 PM)

- Presentation
  - Finishing touches
  - demo prework

### Total Hours: 102

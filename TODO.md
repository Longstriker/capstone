## Refactoring

- Managers
  - Split into Seperate subdirectorys
    - Raids
      - raidfunctions
        - `build_embed` - WIP
        - `get_raid` - WIP
        - `remove_reactions` - WIP
        - `update_raid_message` - WIP
      - raidcommands
        - `!createraid` - WIP
        - `!listraids` - WIP
        - `'!delsignup`
        - `addsignup` - WIP
        - `delsignup` - WIP
      - raidlisteners
        - `on_raw_reaction_add` - WIP
    - Templates
      - templatecommands
        - `!createtemplate` - WIP
        - `!listtemplates` - WIP
        - `!deltemplate` - WIP
    - Roles
      - rolecommands
        - `!addrole` - WIP
        - `!listroles` - WIP
        - `!delrole` - WIP

## Error Handling

- Create a centralized error handler
- Custom error messages
  - missing arg
  - invalid arg
  - permissions issue
- maybe log errors to error.log file?
- Keep these error messages user friendly

## Help Command Overhaul

- Add descriptions to all commands
- Focus on the default discord.py dynamic help system that already exists
  - Can use that to facilitate grouping my commands by "modules"

## Website

- Backend (Flask)
  - reuse already made DB models
- Discord OAuth
  - oauth flow
  - token handling
  - session management
  - guild fetching
- Frontend
  - very basic ui
  - dashboard page
  - raid viewer
  - raid creation
- Bot integration
  - sync web actions to the discord bot

## Logging

- Ability to turn on and off log modules independently
  - only want to log channel events?
  - dont want to log channel events?
  - only want name changes?
  - you get the idea by now

## Youtube / Twitch / Game

- Maybe allow you to get notifications when a youtuber uploads a video, twitch streamer goes live, or a game gets an update
  - will have to investigate APIs for this

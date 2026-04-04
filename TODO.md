## Permissions Checking

- Right now anyone can do any command
  - Implement Permissions Checking

## Error Handling

- Create a centralized error handler
- Custom error messages
  - missing arg
  - invalid arg
  - permissions issue
- maybe log errors to database for storage?
- Keep these error messages user friendly

## Help Command Overhaul

- Add descriptions to all commands
- Focus on the default discord.py dynamic help system that already exists
  - Can use that to facilitate grouping my commands by "modules"

## Raids

- Manually Add Users
  - Command design (`!raidadduser`)
  - Prevent command from duplicating a user
  - Update the DB
  - Send the user and command sender a confirmation message
  - Handle any edge cases (like user not in guild or an invalid userid)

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

- No more hardcoded log channel (allowing for this bot to be in more than one server)
  - This is prob gonna require an updated database schema so i can store a log channel id + guild id to reference for logging
- Finish logging
  - Current Logs:
    - member joining server
    - member leaving server
    - messaging deletion
    - message edit
    - member role update
    - mod kick
    - mod ban
    - bon unban

  - Future Logs:
    - member joining voice channel
    - member leaving voice channel
    - channel permissions update
    - avatar changes
    - name changes
    - member timeout
    - member remove timeout
    - channel creation
    - channel update
    - channel deletion
    - role creation
    - role update
    - role deletion
    - server updates
    - emoji changes

## Youtube / Twitch / Game

- Maybe allow you to get notifications when a youtuber uploads a video, twitch streamer goes live, or a game gets an update
  - will have to investigate APIs for this

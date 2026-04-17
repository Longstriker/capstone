### General:

- `!ping`:
  - Prints the bots latency

- `!userinfo`:
  - This gets information about the user
  - Example usage:
    - `!userinfo` This will print information about yourself
    - `!userinfo @Longstriker` This will print information about @Longstriker

### Honeypot Commands:

- `!createhoneypot`:
  - Create a honeypot in the channel this command is executed in. Any further message sent in this channel will cause that user to be banned.

- `!delhoneypot`:
  - Deletes a honeypot channel. Execute this command in an actual honeypot channel.

### Logs

- `!setlogchannel`:
  - Sets the log channel in the channel this command is executed in. All logged events will be sent to this channel.

- `!dellogchannel`:
  - Removes your servers log channel.

### Moderation:

- `!mute`:
  - Mutes the specified user for x seconds
  - Example Usage:
    - `!mute @Longstriker {time} {reason}`
      > NOTE: The default time is 300 seconds, if time is left blank you won't be able to set a reason!

- `!unmute`:
  - This removes an exist mute from the specified user
  - Example Usage:
    - `!unmute @Longstriker {reason}`

- `!kick`:
  - Kicks the specified user from the server
  - Example Usage:
    - !kick @Longstriker {reason}

- `!ban`:
  - Bans the specified user
  - Example Usage:
    - `!ban @Longstriker {reason}`

- `!unban`:
  - Unbans the specified user id
  - Example Usage:
    - !unban 144979654283886592`
      > NOTE: This needs to the be user id since the bot cannot grab the discord member object from a user not in the same server :(

### Raids / Templates / Roles / Signups

- `!createraid`
- `!listraids`
- `!delraid`
- `!addsignup`
- `!delsignup`
- `!addrole`
- `!listroles`
- `!delrole`
- `!createtemplate`
- `!deltemplate`
- `!listtemplates`

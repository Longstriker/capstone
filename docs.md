### General:

- `!ping`:
  - Prints the bots latency

- `!roll`:
  - rolls a x sides dice x times
  - Example Usage:
    - `!roll {# of SIDES} {# of TIMES}`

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
    - !unban {USER ID}`
      > NOTE: This needs to the be user id (144979654283886592) since the bot cannot grab the discord member object from a user not in the same server :(

- `!purge`:
  - Removes X amount of messages in the current channel
  - Example Usage:
    - !purge {X MESSAGES}

### Raids / Signups

- `!createraid`
  - Create a raid with specified template, date, time, and raid name
  - Example Usage:
    - `!createraid {TEMPLATE ID} {DATE} {TIME} {RAID NAME}`
      > NOTE: Date needs to be DD/MM/YYYY format. Time needs to be in 24-hour format. Raid Name is optional and will default to template name

- `!listraids`
  - This lists all upcoming raids for your server

- `!delraid`
  - Deletes a raid and signup embed based on specified ID
  - Example Usage:
    - `!delraid {RAID ID}`
      > NOTE: You can find the Raid ID at the bottom of the raid signup embed

- `!addsignup`
  - Adds a specified user to existing raid
  - Example Usage:
    - Format: `!addsignup {RAID ID} {USER} {ROLE}`
      > NOTE: You can find the Raid ID at the bottom of the raid signup embed

- `!delsignup`
  - Removes a specified user from an existing raid
  - Example Usage:
    - `!delsignup {RAID ID} {USER}`

### Templates / Roles

- `!createtemplate`
  - Creates a template to use in raid creation with a specified name
  - Example Usage:
    - `!createtemplate {TEMPLATE NAME}`

- `!listtemplates`
  - Lists all available templates you can use to make raids from
    > NOTE: There are 6 default raid templates for Elder Scrolls Online

- `!deltemplate`
  - Deletes an existing template you created by specified template ID
  - Example Usage:
    - `!deltemplate {TEMPLATE ID}
      > NOTE: You can find template IDs with !listtemplates

- `!addrole`
  - Adds a role to a template using specified template id, max count (how many of that role should be in the raid), emoji, and role name
  - Example Usage:
    - `!addrole {TEMPLATE ID} {MAX COUNT} {EMOJI} {ROLE NAME}`
      > NOTE: You can find template IDs with !listtemplates

- `!listroles`
  - Lists all roles for an existing template
  - Example Usage:
    - `!listroles {TEMPLATE ID}`

- `!delrole`
  - Deletes a specified role from an existing template
  - Example Usage:
    - `!delrole {TEMPLATE ID} {ROLE ID}`
      > NOTE: You can find role ids with !listroles {TEMPLATE ID}

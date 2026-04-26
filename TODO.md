## Error Handling

- log errors to a database
  - maybe seperate web service I can view errors
  - maybe commands for discord server owners to view errors that happen in their server?

## Command Rework

#### THIS IS A BIG UNDERTAKING AND MIGHT NOT FINISH

- This will require ALOT of null/none checking and erroring check based on how discord.py works

- Instead of `!createraid` - `!createhoneypot` - `!createtemplate`
  - General `!create` command with options :
    - raid
    - honeypot
    - template
      - Example: `!create raid` - `!create template` - `!create honeypot`
- Instead of `!addstreamer` - `!addrole` - `!addsignup`
  - General `!add` command with options:
    - streamer
    - role
    - signup
      - Example: `!add streamer` - `!add role` - `!add signup`
- Instead of `!listraids` - `!liststreamers` - `!listtemplates` - `!listroles`
  - General `!list` command with options:
    - raids
    - streamers
    - templates
    - roles
      - Example: `!list raids` - `!list streamers` - `!list templates` - `!list roles`
- Instead of `!delraid` - `!delhoneypot` - `!dellogchannel` - `!delsignup` - `!deltemplate` - `!delstreamer`
  - General !delete` command with options:
    - raid
    - honeypot
    - logchannel
    - signup
    - template
    - streamer
      - Example `!delete raid` - `!delete honeypot` - `!delete logchannel` - `!delete signup` - `!delete template` - `!delete streamer`
- Instead of `!setlogchannel`
  - General `!set` command with options:
    - logchannel

<!-- ## Data Collection

- HARVEST ALL MESSAGES SENT
  - TRAIN AN AI!!! -->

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

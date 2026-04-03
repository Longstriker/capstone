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

  - To-Do Work for Templating
    - List all templates
    - Delete templates
    - ?

- Initial Work for Dynamic Raids
  - Dynamic embed
  - Ported 2 commands from static raid creator
    - createraid
    - listraids
  - To-Do Work for Dynamic raids
    - Delete raids
    - Fix emoji reactions
    - Add default emojis incase a role is not affiliated with an emoji

## 2026-04-02 - 4 Hours

- Database Models
  - Fixed the Integrity issues
    - More cascading
  - Added Guild ID for scalability in multiple servers

- Templating
  - Role name is now multi-wordable
  - Now you can list all templates
  - Delete Templates
  - Create, List, and Delete will now only work with templates made in your discord server (technically called a guild)

- Raids
  - Now you can delete raids
  - Create, List, and Delete will now only work with raids made in your discord server instead of being able to see literally every raid in the database

- Versioning
  - Version bump to 0.3.2 to keep in line with [Semantic Versioning](https://semver.org/)
    - Templating is a minor feature

## Description

Simple django project for learning

## Quick start

### Development server

- **uv sync** - install requirements
- **make migrate** - create database structure (sqlite in dev)
- copy **.env.tmpl** and rename to **.env.dev**. Change the fields
- **make run** - start dev-server

### Additional commands

- **make lint** - run code linters
- **make test** - start tests

### Production server

Update **settings/production.py** database settings, allowed hosts.
Copy **.env.tmpl** and rename and change the fields.

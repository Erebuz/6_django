PROJECT_NAME = 6_django

.PHONY: run lint

run:
	uv run --env-file .env.dev manage.py runserver

migrate:
	uv run --env-file .env.dev manage.py migrate

lint:
	pre-commit run --all-files --color=never

test:
	uv run --env-file .env.dev manage.py test

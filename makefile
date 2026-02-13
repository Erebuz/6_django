PROJECT_NAME = 6_django

.PHONY: run lint

run:
	uv run manage.py runserver

migrate:
	uv run manage.py migrate

lint:
	pre-commit run --all-files --color=never

test:
	uv run manage.py test

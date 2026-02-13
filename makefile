PROJECT_NAME = 6_django

.PHONY: run lint

run:
	python manage.py runserver

migrate:
	python manage.py migrate

lint:
	pre-commit run --all-files --color=never

test:
	python -m unittest discover -s ./tests/

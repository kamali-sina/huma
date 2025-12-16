all: run

run: migrate
	python3 manage.py runserver 0.0.0.0:8000

reset-run: reset run

reset: rm-db reset-redis migrate

rm-db:
	rm db.sqlite3 || true

reset-redis:
	redis-cli flushall

git-pull:
	git pull

migrate:
	python3 manage.py makemigrations
	python3 manage.py migrate

install:
	cd ..
	sh install.sh

# .PHONY: clean

# clean:
# 	rm -rf ${BUILD_DIR}/ ./${OUTPUT_NAME}
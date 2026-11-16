dev:
    make dev

test:
    make test

build:
    make build

polish:
    make lint

ci: polish test

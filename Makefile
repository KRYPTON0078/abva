# Root Makefile — multi-platform convenience targets (host must have make).

.PHONY: help test doctor challenges docker-build docker-analyze docker-eval runtime

help:
	@echo "Targets: test doctor challenges docker-build docker-analyze docker-eval runtime"

test:
	python -m pytest -q

doctor:
	abva doctor --deploy || python -c "from abva.health import doctor; import json; print(json.dumps(doctor(), indent=2))"

runtime:
	abva runtime || python -c "from abva.platform import deploy_matrix; import json; print(json.dumps(deploy_matrix(), indent=2))"

challenges:
	$(MAKE) -C challenges all

docker-build:
	docker compose build

docker-analyze:
	docker compose run --rm abva analyze challenges/C1_stack_overflow

docker-eval:
	docker compose run --rm abva eval

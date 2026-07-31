# Root Makefile — multi-platform convenience targets (host must have make).

.PHONY: help test doctor challenges docker-build docker-analyze docker-eval runtime

help:
	@echo "Targets: test doctor challenges docker-build docker-analyze docker-eval runtime"

test:
	python -m pytest -q

doctor:
	abva doctor --deploy || python -c "from abva.health import doctor; import json; print(json.dumps(doctor(), indent=2))"

runtime:

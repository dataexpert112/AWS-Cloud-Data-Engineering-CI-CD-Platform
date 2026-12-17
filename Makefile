.PHONY: test lint fmt validate package
test:
	python -m pytest tests -q
lint:
	python -m ruff check src aws glue tests
fmt:
	python -m ruff format --check src aws glue tests
validate:
	python -m compileall -q src aws glue
	cd terraform && terraform fmt -check && terraform init -backend=false && terraform validate
package:
	powershell -NoProfile -ExecutionPolicy Bypass -File scripts/package-lambdas.ps1

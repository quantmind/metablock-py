.PHONY: help
help:
	@fgrep -h "##" $(MAKEFILE_LIST) | fgrep -v fgrep | sed -e 's/\\$$//' | sed -e 's/##//'

.PHONY: docs
docs:			## build the documentation site into site/, failing on any warning
	@NO_MKDOCS_2_WARNING=1 uv run --project python mkdocs build --strict

.PHONY: py-clean
py-clean:		## remove python cache files
	find python -name '__pycache__' | xargs rm -rf
	find python -name '*.pyc' -delete
	rm -rf python/build
	rm -rf python/dist
	rm -rf python/*.egg-info
	rm -rf python/.pytest_cache
	rm -rf python/.mypy_cache
	rm -rf python/.ruff_cache
	rm -rf python/.coverage

.PHONY: py-install
py-install:		## install the python packages with uv
	@cd python && ./.dev/install

.PHONY: py-lint
py-lint:		## run the python linters and fix
	@cd python && ./.dev/lint fix

.PHONY: py-models
py-models:		## download specs/metablock.json and regenerate python/metablock/schema.py from it
	@cd python && ./.dev/models

.PHONY: py-outdated
py-outdated:		## show outdated python packages
	@cd python && uv tree --outdated

.PHONY: py-publish
py-publish:		## publish the python package to pypi
	@rm -rf python/dist
	@cd python && uv build
	@cd python && uv publish --token $(PYPI_TOKEN)

.PHONY: py-release
py-release:		## tag the version of the python package (from python/pyproject.toml) and push
	$(eval VERSION := $(shell grep '^version' python/pyproject.toml | head -1 | sed 's/version = "\(.*\)"/\1/'))
	@read -p "Tagging with metablock-py-v$(VERSION), are you sure? [Y/n] " ans; \
	ans=$${ans:-Y}; \
	if [ "$$ans" = "Y" ] || [ "$$ans" = "y" ]; then \
		git tag -a metablock-py-v$(VERSION) -m "metablock-py-v$(VERSION)" && git push origin metablock-py-v$(VERSION); \
	else \
		echo "Aborted."; \
	fi

.PHONY: py-test
py-test:		## test the python client with coverage
	@cd python && uv run \
		pytest -v --cov --cov-report xml --cov-report html -x

.PHONY: py-test-lint
py-test-lint:		## run the python linters in check mode
	@cd python && ./.dev/lint

.PHONY: py-upgrade
py-upgrade:		## upgrade the locked python dependencies
	@cd python && uv lock --upgrade

.PHONY: rs-docs
rs-docs:		## build the reference of the rust crates
	@cd rust && RUSTDOCFLAGS="-D warnings" cargo doc --workspace --no-deps

.PHONY: rs-generate
rs-generate:		## generate the rust clients and the qm commands from the specs
	@python3 codegen/rust.py

.PHONY: rs-install
rs-install:		## install the qm command line from the source
	@cd rust && cargo install --path crates/quantmind-cli --locked

.PHONY: rs-lint
rs-lint:		## format the rust crates and run clippy
	@cd rust && cargo fmt --all
	@cd rust && cargo clippy --workspace --all-targets -- -D warnings

.PHONY: rs-publish
rs-publish:		## publish the rust crates to crates.io, skipping the ones already there
	@cd rust && ./publish.sh

.PHONY: rs-release
rs-release:		## tag the version of the rust crates (from rust/Cargo.toml) and push
	$(eval VERSION := $(shell grep '^version' rust/Cargo.toml | head -1 | sed 's/version = "\(.*\)"/\1/'))
	@read -p "Tagging with qm-v$(VERSION), are you sure? [Y/n] " ans; \
	ans=$${ans:-Y}; \
	if [ "$$ans" = "Y" ] || [ "$$ans" = "y" ]; then \
		git tag -a qm-v$(VERSION) -m "qm-v$(VERSION)" && git push origin qm-v$(VERSION); \
	else \
		echo "Aborted."; \
	fi

.PHONY: rs-test
rs-test:		## test the rust crates
	@cd rust && cargo test --workspace

.PHONY: rs-test-lint
rs-test-lint:		## check the format of the rust crates and run clippy
	@cd rust && cargo fmt --all --check
	@cd rust && cargo clippy --workspace --all-targets -- -D warnings

.PHONY: rs-upgrade
rs-upgrade:		## upgrade the locked rust dependencies
	@cd rust && cargo update

.PHONY: specs
specs:			## download specs/quantmind.json, py-models downloads specs/metablock.json
	@curl -fsSL https://api.quantmind.com/v1/openapi.json | python3 -m json.tool --no-ensure-ascii - specs/quantmind.json

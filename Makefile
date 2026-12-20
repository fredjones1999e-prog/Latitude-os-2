.PHONY: check test prepare build clean release-manifest

check:
	./scripts/validate.sh

test: check
	python3 -m unittest discover -s tests -v

prepare:
	sudo ./prepare-build.sh

build:
	sudo ./build.sh

clean:
	sudo lb clean --purge

release-manifest:
	./scripts/create-build-manifest.sh

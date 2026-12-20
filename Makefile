.PHONY: check prepare build clean
check:
	./scripts/validate.sh
prepare:
	sudo ./prepare-build.sh
build:
	sudo ./build.sh
clean:
	sudo lb clean --purge

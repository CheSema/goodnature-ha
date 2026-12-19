.PHONY: test package
test:
	python3 -m unittest discover -s tests -v

package: test
	mkdir -p dist
	cd custom_components/goodnature && zip -q -FS ../../dist/goodnature.zip *.py *.json translations/*.json brand/*.png
	unzip -t dist/goodnature.zip

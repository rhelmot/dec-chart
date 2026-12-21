all:
	python3 build.py $(MERMAID_ARGS)

install:
	mkdir -p $(out)
	cp build/index.html $(out)
	cp -r ./static $(out)

clean:
	rm -rf build

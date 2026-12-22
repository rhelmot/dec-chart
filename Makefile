all: build/index.html

.PHONY: precheck
precheck:
	@status=0; \
	  jv schemas/graph.json graph.yaml || status=1; \
	  echo; \
	  find pubs -name '*.yaml' -exec jv schemas/pub.json {} + || status=1; \
	  exit $$status

PUB_FILES=$(shell find pubs -name '*.yaml' -o -type d)

build/index.html: static/panzoom.min.js build.py template.html graph.yaml $(PUB_FILES) mm-config.json | precheck
	python3 build.py $(MERMAID_ARGS)

static/panzoom.min.js:
	curl "https://unpkg.com/panzoom@9.4.4/dist/panzoom.min.js" >static/panzoom.min.js

install:
	mkdir -p $(out)
	cp build/index.html $(out)
	cp -r ./static $(out)

clean:
	rm -rf build

CFLAGS ?= -std=c11 -O3 -Wall -Wextra -Wpedantic
PYTHON ?= python3
ifeq ($(shell uname -s),Darwin)
LIB = libarya.dylib
SHARED = -dynamiclib
else
LIB = libarya.so
SHARED = -shared
endif

all: $(LIB)
$(LIB): native/arya.c native/canon.h native/arya.h
	$(CC) $(CFLAGS) -fPIC $(SHARED) -o $@ native/arya.c -lm
native/canon.h: canon.py
	$(PYTHON) canon.py
test: all
	$(PYTHON) -m unittest discover -s tests -v
clean:
	rm -f libarya.so libarya.dylib bench_arya
.PHONY: all clean test

bench: native/bench.c native/arya.c native/arya.h native/canon.h
	$(CC) $(CFLAGS) -o bench_arya native/bench.c native/arya.c -lm
	./bench_arya
.PHONY: bench

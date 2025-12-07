# Makefile for OpenMP Image Filters

CC = gcc
CFLAGS = -fopenmp -O3 -Wall
LDFLAGS = -lm

# Target names
TARGET = filters
SHARED_LIB = filters.dll
TEST_EXEC = test_filters.exe

# Source files
SRC = filters.c

# Build shared library for Windows
dll: $(SRC)
	$(CC) $(CFLAGS) -shared -o $(SHARED_LIB) $(SRC) $(LDFLAGS)
	@echo "✓ Built shared library: $(SHARED_LIB)"

# Build shared library for Linux
so: $(SRC)
	$(CC) $(CFLAGS) -shared -fPIC -o filters.so $(SRC) $(LDFLAGS)
	@echo "✓ Built shared library: filters.so"

# Build test executable
test: $(SRC)
	$(CC) $(CFLAGS) -o $(TEST_EXEC) $(SRC) $(LDFLAGS)
	@echo "✓ Built test executable: $(TEST_EXEC)"

# Run test
run: test
	./$(TEST_EXEC)

# Clean build artifacts
clean:
	rm -f $(SHARED_LIB) $(TEST_EXEC) filters.so *.o

# Default target
all: dll

.PHONY: all dll so test run clean

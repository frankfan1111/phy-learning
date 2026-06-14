CC = gcc
CFLAGS = -Wall -Wextra -O2 -std=c11 -Iinclude
SRC = src/fft_fixed.c src/eq_fixed.c src/ssb_detect_fixed.c
TEST = tests/test_fixed_phy.c

.PHONY: all test clean

all: test_fixed_phy

test_fixed_phy: $(SRC) $(TEST)
	$(CC) $(CFLAGS) -o $@ $(SRC) $(TEST) -lm

test: test_fixed_phy
	./test_fixed_phy

clean:
	rm -f test_fixed_phy test_fixed_phy.exe

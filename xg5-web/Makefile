SDK = /home/ravix/xg5-sdk
CC = $(SDK)/bin/prospero-clang
CFLAGS = -std=gnu11 -O2 -Wall -Wextra -Werror

all: xg5_web.elf

src/www.h: www/index.html tools/embed.py
	python3 tools/embed.py www/index.html src/www.h

xg5_web.elf: src/main.c src/www.h
	$(CC) $(CFLAGS) -o $@ src/main.c

clean:
	rm -f xg5_web.elf src/www.h

.PHONY: all clean

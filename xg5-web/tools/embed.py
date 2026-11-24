#!/usr/bin/env python3
"""Turns www/index.html into a C byte array the payload serves from /."""
import pathlib
import sys

source, target = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
data = source.read_bytes()
rows = []
for start in range(0, len(data), 16):
    rows.append(','.join(f'0x{byte:02x}' for byte in data[start:start + 16]))
body = ',\n'.join(rows)
target.write_text(
    '/* Generated from www/index.html by tools/embed.py. */\n'
    'static const unsigned char WWW_INDEX[] = {\n' + body + ',0x00\n};\n',
    encoding='utf-8')
print(f'{source} -> {target} ({len(data)} bytes)')

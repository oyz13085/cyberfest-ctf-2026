#!/usr/bin/env python3

with open("message.bin", 'rb') as f:
    data = f.read()

buffer = ""

for byte in data:
    buffer += chr(byte ^ 0x10)

print(buffer)
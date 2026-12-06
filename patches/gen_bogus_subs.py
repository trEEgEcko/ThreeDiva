#!/usr/bin/env python3
"""Stub every undefined sub_XXXXXXXX (bad-disassembly call targets).
Usage: gen_bogus_subs.py undefined.txt out.c
"""
import re, sys

names = [l.strip() for l in open(sys.argv[1]) if re.fullmatch(r"sub_[0-9A-Fa-f]{8}", l.strip())]
o = ['#include <stdint.h>', '#include <stdio.h>', 'extern uint32_t g_esp, g_eax;']
for n in names:
    o.append('void %s(void) { fprintf(stderr, "[bogus] %s called\\n"); g_eax = 0; g_esp += 4; }' % (n, n))
open(sys.argv[2], "w").write("\n".join(o) + "\n")
print("bogus stubs:", len(names))

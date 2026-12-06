#!/usr/bin/env python3
"""Generate the import descriptor table + PE facts from pe.json.
Usage: gen_imports.py pe.json out.c
"""
import json, sys

pe = json.load(open(sys.argv[1]))
base = pe["image_base"]
rows = []
for i in pe["imports"]:
    name = i["name"] if i.get("name") else "#%s" % i["ordinal"]
    rows.append((i["dll"], name, base + i["iat_rva"]))

o = ['#include <stdint.h>',
     'typedef struct { const char *dll; const char *name; uint32_t iat_va; } tfd_imp_desc;',
     'const tfd_imp_desc tfd_imp_table[] = {']
for d, n, va in rows:
    o.append('  {"%s", "%s", 0x%08X},' % (d, n, va))
o.append('  {0, 0, 0}')
o.append('};')
o.append('const unsigned tfd_imp_count = %d;' % len(rows))
o.append('const uint32_t tfd_image_base = 0x%08X;' % base)
o.append('const uint32_t tfd_entry_va = 0x%08X;' % pe["entry_point"])
open(sys.argv[2], "w").write("\n".join(o) + "\n")
print("imports:", len(rows))

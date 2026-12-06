#!/usr/bin/env python3
"""Remove duplicate top-level definitions from a generated C file.
Usage: dedupe_stubs.py <file.c> [report.txt]
- function definitions: keep the first one per name, drop later ones
- other top-level chunks (protos, typedefs, #lines): drop exact repeats
"""
import re, sys

path = sys.argv[1]
rep = sys.argv[2] if len(sys.argv) > 2 else None
s = open(path, encoding="utf-8", errors="replace").read()
n = len(s)


def split_chunks(s):
    chunks, i, start, depth = [], 0, 0, 0
    while i < n:
        c = s[i]
        two = s[i:i + 2]
        if two == "//":
            j = s.find("\n", i)
            i = n if j < 0 else j
            continue
        if two == "/*":
            j = s.find("*/", i + 2)
            i = n if j < 0 else j + 2
            continue
        if c in "\"'":
            q, i = c, i + 1
            while i < n and s[i] != q:
                i += 2 if s[i] == "\\" else 1
            i += 1
            continue
        if depth == 0 and c == "#" and s[start:i].strip() == "":
            j = i
            while True:
                e = s.find("\n", j)
                if e < 0:
                    e = n
                    break
                if s[e - 1] == "\\":
                    j = e + 1
                    continue
                break
            i = min(e + 1, n)
            chunks.append(s[start:i])
            start = i
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                header = re.sub(r"/\*.*?\*/|//[^\n]*", "", s[start:s.find("{", start)], flags=re.S)
                if header.rstrip().endswith(")") and "=" not in header:
                    i += 1
                    chunks.append(s[start:i])
                    start = i
                    continue
        elif c == ";" and depth == 0:
            i += 1
            chunks.append(s[start:i])
            start = i
            continue
        i += 1
    if s[start:].strip():
        chunks.append(s[start:])
    return chunks


fn_re = re.compile(r"([A-Za-z_]\w*)\s*\((?:[^()]|\([^()]*\))*\)\s*$")
seen_fn, seen_other, out, removed = set(), set(), [], []
for ch in split_chunks(s):
    b = ch.find("{")
    key = None
    if b >= 0:
        h = re.sub(r"/\*.*?\*/|//[^\n]*", "", ch[:b], flags=re.S).rstrip()
        if h.endswith(")") and "=" not in h:
            m = fn_re.search(h)
            if m:
                key = ("fn", m.group(1))
    if key is None:
        key = ("txt", re.sub(r"\s+", " ", ch).strip())
        seen = seen_other
    else:
        seen = seen_fn
    if key in seen and key[1]:
        removed.append(key[1] if key[0] == "fn" else key[1][:80])
        continue
    seen.add(key)
    out.append(ch)

open(path, "w", encoding="utf-8").write("".join(out) + "\n")
msg = f"removed {len(removed)} duplicate chunk(s)"
print(msg)
if rep:
    open(rep, "w").write(msg + "\n" + "\n".join(removed) + "\n")

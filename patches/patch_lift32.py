import sys
p = sys.argv[1]
s = open(p).read()
anchor = "        elif m == 'sahf':\n"
assert s.count(anchor) == 1, "sahf anchor not unique"
new = '''        elif m == 'cmpxchg8b' and len(ops) == 1 and ops[0].type == X86_OP_MEM:
            # edx:eax == m64 -> ZF=1, m64 = ecx:ebx; else ZF=0, edx:eax = m64.
            # Only ZF changes. Same single-machine-lock atomicity as cmpxchg.
            ad = self._fmt_mem_addr(ops[0].mem)
            lines.append(
                f"{{ uint32_t _ad = (uint32_t)({ad}); uint32_t _lo = MEM32(_ad), _hi = MEM32(_ad + 4); "
                f"int _eq = (_lo == eax && _hi == edx); "
                f"if (_eq) {{ MEM32(_ad) = ebx; MEM32(_ad + 4) = ecx; }} else {{ eax = _lo; edx = _hi; }} "
                f"uint32_t _fl = recomp_eflags(_flag_k, _flag_a, _flag_b, _cf, _df); "
                f"_flag_a = (_fl & ~0x40u) | (_eq ? 0x40u : 0u); _flag_b = 0; _flag_k = FK_EFLAGS; "
                f"_cf = _flag_a & 1u; }} {comment}")
            self._flag_state = ('eflags', '_flag_a, _flag_b')
            self._flag_seq += 1

'''
s = s.replace(anchor, new + anchor, 1)
open(p, 'w').write(s)

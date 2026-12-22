# FoxPass (Reverse Engineering) — Solution

**Category:** 
**Difficulty:** Easy / Medium / Hard
**Author:**
**Tester:**
**Flag:** `CF26{D1d_y0u_us3_5tr1ngs_0r_a_d3comp1ler_b3_h0n3st}`

> Committee only. Do not share this file with participants.

## Challenge

> A local hacker from UM under the moniker of MaxTheComputerFox has given you a pretty
  simple linux crackme challenge where you have to figure out the password to the program.
  Think you got the skills needed to complete the challenge ;3c

**Files given:** `dist/foxpass`

## Solution

All you need to do is open up the file in Ghidra to see the decomp code or just
run this command:

```sh
strings foxpass | grep CF26{
```

## Shortcut checks

- [ ] `grep -r "CF26"` / `strings -a` on the dist files don't reveal the flag
- [ ] No unintended shortcut (file sizes, dates, names, metadata, error messages)
- [ ] `src/solve.py` solves it from `dist/` (or the live server) alone
- [ ] Solved by someone other than the author

## References

- Links you used to build the challenge, or good learning resources for players

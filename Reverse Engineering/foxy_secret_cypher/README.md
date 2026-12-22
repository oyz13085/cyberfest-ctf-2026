# Foxy Secret Cypher (Reverse Engineering) — Solution

**Category:** Reverse Engineering
**Difficulty:** Medium
**Author:** MaxTheComputerFox
**Flag:** `CF26{th3_f0xy_cyph3r_r3s1st4nc3}`

> Committee only. Do not share this file with participants.

## Challenge

> A local hacker from UM under the moniker of MaxTheComputerFox has made a program
  to scramble the messages they sent out to their fellow hackers. We were able to
  get their encryption software but failed to get the decryption software. But
  we do believe their encryption is very weak from the patterns that we have seen.
  Can you reverse engineer their software to help us decrypt this message.bin file.

**Files given:** `dist/encrypt` and `dist/message.bin`

## Solution

All you need to do is XOR the bytes of the encrypted message with the byte 0x10 or 16.
Solution can be found in [src/solve.py](src/solve.py)

## Shortcut checks

- [ ] `grep -r "CF26"` / `strings -a` on the dist files don't reveal the flag
- [ ] No unintended shortcut (file sizes, dates, names, metadata, error messages)
- [ ] `src/solve.py` solves it from `dist/` (or the live server) alone
- [ ] Solved by someone other than the author

## References

- Links you used to build the challenge, or good learning resources for players

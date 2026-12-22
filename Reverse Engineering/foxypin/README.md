# Foxypin (Reverse Engineering) — Solution

**Category:** Reverse Engineering
**Difficulty:** Medium
**Author:** MaxTheComputerFox
**Flag:** `CF26{080849}`

> Committee only. Do not share this file with participants.

## Challenge

> A local UM hacker under the moniker of MaxTheComputerFox has seen your talents and has decided
  to challenge you with reverse engineering his program. Can you correctly guess the pin of the fox ?
  
  Flag format will be CF26{pin} with the "pin" being the input that was accepted by the program.

**Files given:** `dist/foxypin`

## Solution

All you need to do is open up Ghidra and analyze the code to see what are the requirements
for a pin to be successful. it will check if the pin's length is at minimum 6.

then it will check if all chars of the pin are numbers, after that it will check each
if each index of the pin matches the character it was set too using an if else chain.

Once you get the message: "Fuiyohhh, looks like you got the pin :D"

that means you have successfuly gained the pin.

## Shortcut checks

- [ ] `grep -r "CF26"` / `strings -a` on the dist files don't reveal the flag
- [ ] No unintended shortcut (file sizes, dates, names, metadata, error messages)
- [ ] `src/solve.py` solves it from `dist/` (or the live server) alone
- [ ] Solved by someone other than the author

## References

- Links you used to build the challenge, or good learning resources for players
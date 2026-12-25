# Nested Maths — Solution

**Category:** Misc  
**Difficulty:** Easy  
**Author:** LOW GUAN HOONG  
**Tester:**  
**Flag:** `CF26{unz1pp3d_l1k3_4n_0n10n}`

> Committee only. Do not share this file with participants.

## Challenge

> Every layer is locked, and the key is right in front of you.  
> The password for each layer is the answer to its question.  
> There are a lot of layers.

**Files given:** `nested_maths.zip`, a password-protected archive with 500 nested layers.

## Hints (released at set times during the CTF)

1. Open the outer archive and inspect its files. The question is readable without unlocking the next archive.
2. Each answer is the password for the next layer. Automate the repeated steps rather than solving all layers by hand.
3. Some questions change representation. If a question has no spaces, check whether it is Base64-encoded.

## Solution

Each archive contains a readable `question.txt` and a password-protected next archive. Calculate the expression in `question.txt` and use its answer as the password to read the other archive entry. Repeat until the entry is `flag.txt`.

Questions use ordinary arithmetic, then hexadecimal or binary integer notation in later layers. The final stage encodes the expression as Base64, which must be decoded before calculation. A loop can keep the current archive in memory, read the question, calculate the answer, and unlock the next entry.

## Common mistakes

- Trying to extract all layers manually instead of automating the repeated process.
- Ignoring normal arithmetic operator precedence.
- Treating a Base64-encoded question as an arithmetic expression.

## Shortcut checks

- [ ] The flag does not appear in the downloadable archive as plain text.
- [ ] The archive in `dist/` solves to the configured flag.
- [ ] Solved by someone other than the author.

## References

- [Python `zipfile` documentation](https://docs.python.org/3/library/zipfile.html)
- [Python `base64` documentation](https://docs.python.org/3/library/base64.html)

## Organiser files

- `src/make.py` builds the nested archive in `src/`.
- `src/solver.py` verifies the generated archive. Run it from `src/`.

Keep `src/` private; players only receive the file in `dist/`. If you regenerate the challenge, replace `dist/nested_maths.zip` with the generated archive and keep its flag in sync with `challenge.yml`.

# The Mystery Script — Solution

**Category:** Misc  
**Difficulty:** Easy  
**Author:** LOW GUAN HOONG  
**Tester:**  
**Flag:** `CF26{l0vv_gU4n_h00nG_0BfusC4tEd_malware}`

> Committee only. Do not share this file with participants.

## Challenge

> We found this script on a compromised box. Figure out what it actually does.  
> Do not just run it blindly in production - read it first.

**Files given:** `mystery.sh`, an obfuscated Bash script.

## Hints (released at set times during the CTF)

1. Treat the file as text. Do not execute unknown code to discover what it does.
2. Replace commands that execute decoded text with commands that only print it, then inspect each decoded layer.
3. At the centre, identify the cipher and use the displayed ciphertext, key, and IV to decrypt it.

## Solution

The script wraps its payload in six layers: `eval`, variable-indirected `eval`, process substitution with `source`, a pipe into Bash, `eval` with gzip decompression, and finally `python3 -c`. Decode and print each layer without executing it.

The Python payload contains AES-256-CBC ciphertext, a key, and an IV. Convert the ciphertext from hex to bytes and decrypt it with the provided key and IV. The plaintext is the flag.

## Common mistakes

- Running the script instead of inspecting its decoded contents.
- Looking only for the literal word `eval`; some execution mechanisms use different forms.
- Submitting the decoy flag in a comment instead of decrypting the ciphertext.

## Shortcut checks

- [ ] The actual flag does not appear in `mystery.sh` as plain text; its decoy is not the answer.
- [ ] The script is never executed during solving.
- [ ] Solved by someone other than the author.

## References

- [Bash manual](https://www.gnu.org/software/bash/manual/)
- [OpenSSL `enc` documentation](https://docs.openssl.org/3.0/man1/openssl-enc/)

## Organiser files

- `src/make.py` builds the obfuscated script in `src/`.
- `src/solver.py` is the private QA solver and reads `src/mystery.sh`.

Keep `src/` private; players only receive the file in `dist/`. If you regenerate the challenge, replace `dist/mystery.sh` with the generated script and keep its flag in sync with `challenge.yml`.

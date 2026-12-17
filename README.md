# Cyberfest CTF 2026

Challenges, build scripts and solutions for the Cyberfest CTF 2026.

> **Private: committee only.** This repo contains flags and solutions. Do not make it public or share it with participants before the event ends.

## Flag format

All flags use `CF26{...}`.

## Layout

One folder per challenge, grouped by category:

```
<category>/<challenge-name>/
  challenge.md   title, description, difficulty, author, hints (what goes on CTFd, minus the flag)
  solution.md    step-by-step solution and full flag
  dist/          the files players download (exactly what gets uploaded to CTFd)
  src/ or *.py   source, Dockerfile or generator script
```

Categories: `web/`, `re/`, `pwn/`, `crypto/`, `forensics/`, `osint/`.

Copy `_template/` to start a new challenge.

## Challenges

| ID | Category | Difficulty | Title | Author | Status |
|---|---|---|---|---|---|
| FOR-01 | Forensics | Easy | [Odd One Out](forensics/odd-one-out/) | Ooi | Testing |
| FOR-02 | Forensics | Medium | [Plugged In](forensics/plugged-in/) | Ooi | Testing |
| FOR-03 | Forensics | Medium | [After Hours](forensics/after-hours/) | Ooi | Testing |

The planning sheet (composition, owners, status) is the source of truth for status. Flags are kept here and on CTFd only, never in the sheet.

## Rules for challenge authors

- Never commit large raw inputs (photo datasets, VM images). Commit the generator script and the final `dist/` files instead.
- Before marking a challenge ready, run the shortcut checks in its `solution.md` and get someone else to solve it from `dist/` alone.
- Keep files players download under about 50 MB so they download quickly over venue Wi-Fi.

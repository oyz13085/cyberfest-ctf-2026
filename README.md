# Cyberfest CTF 2026

Challenges, solutions and deploy files for the Cyberfest CTF 2026.

> **Private: committee only.** This repo contains flags and solutions. Do not make it public or share it with participants before the event ends.

Layout adapted from PETIR's [beefest-2026-final](https://github.com/PETIRsec/beefest-2026-final) template, which uses [ctfcli](https://github.com/CTFd/ctfcli) so that each challenge's `challenge.yml` can be synced straight to CTFd.

## Format and points

| | |
| --- | --- |
| Flag format | `CF26{...}` |
| Scoring | Dynamic: 500 initial, decay 15, minimum 100 (to be confirmed) |
| Categories | `Web Exploitation`, `Cryptography`, `Forensic`, `OSINT`, `Reverse Engineering`, `Binary Exploitation`, `Misc` |

## Challenges

| ID | Category | Difficulty | Title | Author | Status |
| --- | --- | --- | --- | --- | --- |
| FOR-01 | Forensic | Easy | [Odd One Out](Forensic/odd-one-out/) | Ooi | Testing |
| FOR-02 | Forensic | Medium | [Plugged In](Forensic/plugged-in/) | Ooi | Testing |
| FOR-03 | Forensic | Medium | [After Hours](Forensic/after-hours/) | Ooi | Testing |

The planning sheet is the source of truth for status and owners. Flags live only in this repo and on CTFd, never in the sheet.

## Note

- **Don't rename anything inside a challenge folder** (`challenge.yml`, `README.md`, `src/`, `dist/`, `start.sh`). The deploy scripts look for these exact names.

## How to add your challenge

1. Clone the repo (or `git pull` if you already have it).
2. Create a branch: `git checkout -b web-your-challenge-name`.
3. Copy the template into your category folder. The folder name is your challenge name, **all lowercase, spaces replaced with `-`**:
   ```
   cp -r Template-Challenge "Web Exploitation/your-challenge-name"
   ```
4. Fill it in so it looks like this:
   ```
   your-challenge-name
   ├── challenge.yml      CTFd config: name, author, category, description, flag, tags, files
   ├── README.md          the writeup (solution, hints, common mistakes, shortcut checks)
   ├── src/               everything used to make or run the challenge, given to players or not
   │   ├── solve.py       solves it from dist/ or the live server (strongly recommended)
   │   ├── start.sh       starts the Docker container (web or nc challenges only)
   │   ├── Dockerfile     (web or nc challenges only)
   │   └── ...            app source, generator scripts, flag.txt
   └── dist/              exactly the files players download
   ```
5. In `challenge.yml`:
   - Put `Author: <your name>` at the end of the description.
   - Use a category from the list above, spelled exactly.
   - Add one difficulty tag: `"easy"`, `"medium"` or `"hard"`.
   - Remove the `files:` section if players get no files (for example a web-only challenge).
   - Leave `state: hidden`. It changes to `visible` a few hours before the CTF.
6. Check it: `pip install ctfcli`, then `ctf challenge lint` inside your challenge folder.
7. `git add -A`, `git commit -m "Add WEB-02 <title>"`, `git push -u origin <your branch>`, then open a pull request to `main`. Ooi or a senior reviews and merges it.
8. Update your row in the planning sheet (Title, Concept, Author, Status).

### Challenges that need a server (web or nc)

- Write a `Dockerfile` and `docker-compose.yml` in `src/`, and a `start.sh` that starts them (see the template).
- Pick a port no other challenge uses, and put the URL or `nc` command in the description or `connection_info`.
- Run the app as a non-root user, keep only the app and the flag in the container, set CPU/memory limits and `restart: always`, and block outbound internet. This matters most for challenges that give code execution, such as SSTI.

### Other rules

- Don't commit large raw inputs (photo sets, datasets). Commit the script that makes them.
- Keep player downloads under about 50 MB for the venue Wi-Fi.
- Before marking a challenge ready, run the shortcut checks in its `README.md` and get someone else to solve it from `dist/` alone.

## Team guide

How to design a challenge (web, crypto, OSINT): see the "How to design a Cyberfest CTF challenge" doc shared in the committee group.

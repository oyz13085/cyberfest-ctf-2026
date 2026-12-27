# Testing record

**Organizers only.** Tested on 22 December 2026, Windows 11, Python 3.12.

- **Automated:** `python -m pytest` runs 49 checks. All pass.
- **By hand:** the running app was opened in a browser at desktop (1200 px) and phone (375 px) widths, with a wrong and then a correct answer submitted on the last article.

## Checklist

| # | Check | Result | How |
| --- | --- | --- | --- |
| 1 | Starting profile is accessible | Pass | Browser, automated |
| 2 | First clue is understandable | Pass, by review | Names a searchable label; the directory wording matches the clue |
| 3 | GitHub account can be discovered | Pass | Four different searches tested |
| 4 | README contains a useful clue | Pass | Browser, automated |
| 5 | Other GitHub clues are present and consistent | Pass | Automated |
| 6 | Commit history is accessible | Pass | Browser; no Git knowledge needed |
| 7 | Forum account can be discovered | Pass | Six different searches tested |
| 8 | Forum clue leads to the blog | Pass | Four different searches tested |
| 9 | Final blog is accessible | Pass | Browser, automated |
| 10 | Flag is displayed correctly | Pass | Browser, automated |
| 11 | Flag can be changed through configuration | Pass | Ran the app with a different `CTF_FLAG` |
| 12 | No critical clue is missing | Pass | Automated check for each step |
| 13 | No shortcut reveals the flag immediately | Pass | Crawled every linked page; the flag is on none of them |
| 14 | All pages work in the chosen mode | Pass for local mode | Crawled every link; none are broken |

External mode was tested as far as possible without publishing: settings, redirects, the changed clue, and an exported repository whose files and commits match the local site.

## Problems found and fixed

| Problem | Fix |
| --- | --- |
| A player could open ByteJournal first and read the flag within a minute | Added a username check to the last article |
| The trail was judged too complicated for beginners | Named the topic and kind of site in each clue, moved the repository post near the top of the profile, put the blog clue on the forum profile, cut the last step to one username, and added three tips to the landing page |
| Only the four target accounts had illustrated profile pictures, so they stood out | Gave every decoy an illustrated picture |
| The wrong-answer message told players exactly what to search for | Reworded it to say only that the names do not match |
| The DevTalk members page scrolled sideways on phones | Hid one column on narrow screens |
| The suggested flag `CF26{digital_breadcrumbs}` can be guessed from the challenge name | Used a different sample value |

## Review of the solve path

- **Ambiguous clues:** `cyberfest`, `lighthouse` and `logbook` each also match a decoy. The profile or the full clue settles it.
- **Dead ends:** none. When no result has every search word, the closest matches are shown.
- **Accidental direct links:** none. An automated check confirms that sites link only to themselves and the directory, and that no site names an account on another.
- **Hardest step:** GitHub to DevTalk, because the username changes. The README now gives the kind of site and the topic to search for; `notes.txt` repeats both.
- **Known shortcut:** a player who opens ByteJournal first can try the four visible DevTalk usernames. This was accepted in exchange for a simpler last step.

## Not tested

- **Render itself.** The Docker image was built and run locally on port 10000 (Render's default) with `TRUST_PROXY=true`: start page, health check and flag all worked. It has not been deployed to Render, and `docker-compose.yml` has not been run.
- **A real GitHub repository.** Nothing was published, so searching on github.com is unverified.
- **Real beginners.** The 10 to 20 minute estimate is a design target. Try it on two or three people who have not seen this folder.
- **Heavy traffic.** No load test was run.

## Before the event

1. Set the real `CTF_FLAG` and restart.
2. Put the public address in `PARTICIPANT_DESCRIPTION.md`.
3. Run `python -m pytest`.
4. Solve it once on the public address, using a phone.
5. Confirm that players cannot download this folder.

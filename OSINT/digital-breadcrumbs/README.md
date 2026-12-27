# Digital Breadcrumbs (organizer guide)

An OSINT challenge for Cyberfest 2026. Players start from one social media profile and trace the same fictional person across four sites. Beginner-friendly Medium, designed for 10 to 20 minutes.

**This file is for organizers.** Give players only the contents of `PARTICIPANT_DESCRIPTION.md`. Never share this folder, `SOLUTION.md` or `TESTING.md` with them.

## Run it locally

You need Python 3.10 or newer. In PowerShell, from this folder:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
Copy-Item .env.example .env
.venv\Scripts\python app.py
```

On Linux or macOS use `.venv/bin/python` and `cp .env.example .env`.

- Starting profile: <http://localhost:8000/chirper/u/byte_ghost>
- Landing page and site directory: <http://localhost:8000/>

## Settings

Everything is set in `.env` or as environment variables. Real environment variables win over `.env`. Restart the app after a change.

| Setting | Default | What it does |
| --- | --- | --- |
| `CTF_FLAG` | none, required | The flag. Must look like `CF26{...}` with no spaces. The app refuses to start without it. |
| `GITHUB_MODE` | `local` | `local` uses the built-in site, `external` uses a real public repository. |
| `GITHUB_EXTERNAL_REPO` | `cyberfest-archive` | The real repository name. The Chirper clue updates to match. |
| `REQUIRE_TRAIL_CHECK` | `true` | The last article asks for the forum username before showing the flag. |
| `HOST`, `PORT` | `0.0.0.0`, `8000` | Where the server listens. |
| `TRUST_PROXY` | `false` | Set to `true` only behind a reverse proxy. |

### Change the flag

Edit `CTF_FLAG` in `.env` and restart. Choose something players cannot guess from the challenge name. The value in `.env.example` is only a sample, so change it if this folder has been anywhere public.

### Why the trail check exists

All four sites are listed in the directory, so a player could open ByteJournal first and click through every blog. The check asks for the DevTalk username, which honest players already know. It is a light check: DevTalk shows only four accounts, so a player could guess. Set `REQUIRE_TRAIL_CHECK=false` to show the flag as soon as the article opens.

## Deploy

**Render:** `render.yaml` holds the setup.

1. Push this folder to a **private** GitHub repository. It contains the solution.
2. In the Render dashboard choose **New > Blueprint**, connect GitHub and pick the repository.
3. Enter the real `CTF_FLAG` when asked, then deploy. Change it later under the service's **Environment** tab.
4. Put the address Render gives you in `PARTICIPANT_DESCRIPTION.md`.

The free plan sleeps after 15 idle minutes and takes about a minute to wake. Switch to a paid instance for the event. The region cannot be changed after creation.

**Any server with Python:** follow the local steps. `app.py` runs Waitress, a production server, so nothing else is needed.

**Docker:** create `.env`, then run:

```powershell
docker compose up --build -d
```

**Behind Nginx, Caddy or a hosting platform:** set `TRUST_PROXY=true`. To serve from a subfolder such as `/osint`, strip the prefix and send an `X-Forwarded-Prefix: /osint` header. `/healthz` answers health checks.

The app stores nothing and has no player accounts, so one copy serves everyone and restarts are harmless.

**Before the event**, replace `http://localhost:8000` in `PARTICIPANT_DESCRIPTION.md` with the public address.

## GitHub modes

### Local (default)

Works offline. It is labelled "training copy" so nobody mistakes it for github.com.

### External

The content comes from the same files, so both modes always match. Nothing is published automatically.

1. Build the repository. A ready-made copy may already be in `build/cyberfest-archive`; delete that folder first if you have edited anything in `data/github`.

   ```powershell
   .venv\Scripts\python tools/export_github_repo.py
   ```

2. On GitHub, create an account or a free organization to act as the persona. An organization under your existing account avoids running a second personal account. `ghostbyte-labs` may be taken; any name works except one that gives away another site. Keep organization membership private.
3. Set its display name to `Ghost Byte` and its bio to `Old experiments, kept properly. Formerly of a network desk.`
4. Create an **empty public** repository called `cyberfest-archive`, with no README or licence. Paste in the description and topics the script printed.
5. Push, replacing `YOUR-NAME`:

   ```powershell
   git -C build/cyberfest-archive remote add origin https://github.com/YOUR-NAME/cyberfest-archive.git
   ```

   ```powershell
   git -C build/cyberfest-archive push -u origin main
   ```

6. In `.env`, set `GITHUB_MODE=external`, then restart.
7. In a private browser window, search github.com for the repository name and confirm yours is easy to find. New repositories can take a while to appear. If real projects crowd the results, rename yours to something more distinctive and set `GITHUB_EXTERNAL_REPO`.
8. In `PARTICIPANT_DESCRIPTION.md`, add: "One site in the directory is a real public website. Only look at content that is clearly part of this story."

Commits use the invented address `ghostbyte@example.invalid`, so your own Git name and email do not appear. To go back, set `GITHUB_MODE=local` and restart.

## Folder structure

```text
app.py                       Starts the server
challenge/                   Application code
  config.py                  Reads and checks the settings
  content.py                 Loads and searches the content
  repository.py              Turns data/github into commits, files and diffs
  chirper.py  github.py  devtalk.py  bytejournal.py
data/                        All fictional content; edit text here
  sites.json  chirper.json  devtalk.json  bytejournal.json
  github/profiles.json
  github/repos/<name>/       repo.json plus one folder per commit
templates/  static/          Pages, styles and icons for each site
tools/export_github_repo.py  Builds the real repository for external mode
tests/                       Automated checks
.env.example                 Settings template
Dockerfile  docker-compose.yml  render.yaml  requirements.txt  requirements-dev.txt
PARTICIPANT_DESCRIPTION.md   The only file players should see
SOLUTION.md  TESTING.md      Organizers only
```

## Editing content

Change text in `data/`, restart, then run the tests. They catch broken links, missing clues, spoilers and leaked flags.

```powershell
.venv\Scripts\python -m pip install -r requirements-dev.txt
```

```powershell
.venv\Scripts\python -m pytest
```

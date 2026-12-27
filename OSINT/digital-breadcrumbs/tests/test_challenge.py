"""Automated checks for the solve path, flag handling and site health."""
import html
import re
import subprocess
import sys
from urllib.parse import urldefrag, urljoin

import pytest

from challenge.config import ConfigError, Settings
from challenge.repository import load_repositories
from conftest import FLAG, ROOT

TARGETS = ["byte_ghost", "ghostbyte-labs", "archived_signal", "quiet_protocol"]
FINAL = "/bytejournal/@quiet_protocol/the-last-label"
NAMES = {"forum_name": "archived_signal"}


def text(client, url):
    response = client.get(url)
    assert response.status_code == 200, url
    return html.unescape(response.get_data(as_text=True))


def main_part(page):
    return page[page.index('id="main"'):]


def crawl(client, start="/"):
    pages, queue = {}, [start]
    while queue:
        url = queue.pop()
        if url in pages:
            continue
        response = client.get(url)
        pages[url] = response
        if response.mimetype != "text/html":
            continue
        for link in re.findall(r'(?:href|src)="([^"]+)"', response.get_data(as_text=True)):
            target = urldefrag(urljoin(url, html.unescape(link)))[0]
            if target.startswith("/"):
                queue.append(target)
            else:
                pages.setdefault(target, None)
    return pages


# ---- The intended path

def test_step_1_chirper_points_to_the_archive(client):
    page = text(client, "/chirper/u/byte_ghost")
    assert "keeps every version of my work" in page
    assert "public repository called cyberfest-archive" in page


@pytest.mark.parametrize("query", ["cyberfest-archive", "cyberfest archive", "cyberfest", "Cyberfest volunteer scripts"])
def test_step_2_github_search_finds_the_repository(client, query):
    assert "/github/ghostbyte-labs/cyberfest-archive" in text(client, f"/github/search?q={query}")


def test_step_2_clues_are_spread_over_the_repository(client):
    base = "/github/ghostbyte-labs/cyberfest-archive"
    readme = text(client, base)
    assert "developer forum" in readme and "badge clocks" in readme
    assert "loses about four seconds a day" in text(client, f"{base}/blob/main/notes.txt")
    assert "happened in one place" in text(client, f"{base}/blob/main/archive/old_notes.md")
    assert "Back to the old discussions" in text(client, f"{base}/commits")
    assert "DevTalk" not in text(client, f"{base}/blob/main/projects.md")
    repo = next(r for r in load_repositories() if r.name == "cyberfest-archive")
    removal = next(c for c in repo.commits if c.message.startswith("Remove thread title"))
    assert "Badge clocks losing four seconds a day" in text(client, f"{base}/commit/{removal.short}")


@pytest.mark.parametrize("query", ["badge clocks", "badge clock", "four seconds a day", "crystal", "repairs clocks",
                                   "Badge clocks losing four seconds a day"])
def test_step_3_forum_search_finds_the_thread(client, query):
    assert "/devtalk/thread/318" in text(client, f"/devtalk/search?q={query}")


def test_step_3_thread_leads_to_the_journal_clue(client):
    assert "/devtalk/member/archived_signal" in text(client, "/devtalk/thread/318")
    profile = text(client, "/devtalk/member/archived_signal")
    assert "personal journal" in profile and "personal blog now, mostly about lighthouse logbooks" in profile


@pytest.mark.parametrize("query", ["lighthouse", "lighthouse keepers", "logbooks", "lighthouse logbooks"])
def test_step_4_blog_search_finds_the_writer(client, query):
    assert "/bytejournal/@quiet_protocol" in text(client, f"/bytejournal/search?q={query}")


def test_step_4_final_article_gives_the_flag(client):
    assert FINAL in text(client, "/bytejournal/@quiet_protocol")
    assert FLAG not in text(client, FINAL)
    assert FLAG in client.post(FINAL, data=NAMES).get_data(as_text=True)


@pytest.mark.parametrize("url", [
    "/chirper/u/byte_ghost", "/github/ghostbyte-labs/cyberfest-archive",
    "/devtalk/member/archived_signal", "/bytejournal/@quiet_protocol/about"])
def test_every_account_shares_the_sign_off(client, url):
    assert "Leave a light on" in text(client, url)


# ---- Fairness and spoilers

def test_no_site_names_a_later_account(client):
    """No page on one site may contain a target username belonging to another site."""
    homes = dict(zip(TARGETS, ["/chirper", "/github", "/devtalk", "/bytejournal"]))
    for url, response in crawl(client).items():
        if response is None or response.mimetype != "text/html":
            continue
        page = response.get_data(as_text=True)
        for name, home in homes.items():
            if not url.startswith(home) and not (url == "/" and name == "byte_ghost"):
                assert name not in page, f"{name} appears on {url}"


def test_no_direct_links_between_sites(client):
    for url, response in crawl(client).items():
        if url == "/" or response is None or response.mimetype != "text/html":
            continue
        site = url.split("/")[1].split("?")[0]
        for link in re.findall(r'<a [^>]*href="(/[^"]*)"', response.get_data(as_text=True)):
            assert link == "/" or link.split("/")[1] == site, f"{url} links to {link}"


def test_participant_description_has_no_spoilers():
    page = (ROOT / "PARTICIPANT_DESCRIPTION.md").read_text(encoding="utf-8")
    assert "byte_ghost" in page and "CF26{...}" in page
    for spoiler in TARGETS[1:] + ["GitHub", "DevTalk", "ByteJournal", "cyberfest-archive", "lighthouse"]:
        assert spoiler.lower() not in page.lower()


# ---- Flag handling

def test_flag_is_nowhere_a_get_request_can_reach(client):
    for url, response in crawl(client).items():
        if response is not None:
            assert "CF26{" not in response.get_data(as_text=True), url


@pytest.mark.parametrize("folder", ["data", "static", "templates", "challenge", "tools"])
def test_flag_is_not_written_in_the_project(folder):
    example = re.search(r"CTF_FLAG='(.+)'", (ROOT / ".env.example").read_text()).group(1)
    for file in (ROOT / folder).rglob("*"):
        if file.is_file() and file.suffix != ".pyc":
            assert example not in file.read_text(encoding="utf-8"), file


@pytest.mark.parametrize("names", [
    {}, {"forum_name": ""}, {"forum_name": "kettle_logic"}, {"forum_name": "ghostbyte-labs"},
    {"forum_name": "byte_ghost"}, {"forum_name": "\U0001f47b"}])
def test_wrong_names_do_not_reveal_the_flag(client, names):
    response = client.post(FINAL, data=names)
    assert response.status_code == 200
    assert FLAG not in response.get_data(as_text=True)


def test_names_are_forgiving(client):
    page = client.post(FINAL, data={"forum_name": " @Archived_Signal "})
    assert FLAG in page.get_data(as_text=True)


def test_flag_can_be_changed(make_client):
    page = make_client(flag="CF26{changed}").post(FINAL, data=NAMES).get_data(as_text=True)
    assert "CF26{changed}" in page and FLAG not in page


def test_trail_check_can_be_switched_off(make_client):
    assert FLAG in text(make_client(require_trail_check=False), FINAL)


def test_settings_come_from_the_environment(monkeypatch):
    monkeypatch.setenv("CTF_FLAG", "CF26{from_env}")
    monkeypatch.setenv("GITHUB_MODE", "external")
    monkeypatch.setenv("GITHUB_EXTERNAL_REPO", "other-archive")
    monkeypatch.setenv("REQUIRE_TRAIL_CHECK", "false")
    settings = Settings.from_env()
    assert (settings.flag, settings.github_repo, settings.require_trail_check) == ("CF26{from_env}", "other-archive", False)


@pytest.mark.parametrize("flag", ["", "flag{nope}", "CF26{}", "CF26{has space}"])
def test_bad_flags_stop_the_app(flag):
    with pytest.raises(ConfigError):
        Settings(flag=flag)


# ---- Site health

def test_every_link_works(client):
    pages = crawl(client)
    external = [url for url, response in pages.items() if response is None]
    broken = [url for url, response in pages.items() if response is not None and response.status_code != 200]
    assert not broken
    assert not external, "local mode must not link to the internet"
    assert len(pages) > 60


def test_missing_pages_and_odd_searches(client):
    for url in ["/nope", "/chirper/u/nobody", "/github/nobody", "/github/ghostbyte-labs/x",
                "/github/ghostbyte-labs/cyberfest-archive/blob/main/.env", "/devtalk/thread/1", "/bytejournal/@nobody"]:
        assert client.get(url).status_code == 404
    for site in ["chirper", "github", "devtalk", "bytejournal"]:
        for query in ["", "zzzz", "%3Cscript%3Ealert(1)%3C/script%3E", "!!!"]:
            page = client.get(f"/{site}/search?q={query}")
            assert page.status_code == 200
            assert "<script" not in page.get_data(as_text=True)


# ---- External GitHub mode

def test_external_mode(make_client):
    client = make_client(github_mode="external", github_repo="cf-archive")
    assert 'href="https://github.com/"' in text(client, "/")
    for url in ["/github/", "/github/ghostbyte-labs/cyberfest-archive"]:
        assert client.get(url).headers["Location"] == "https://github.com/"
    page = text(client, "/chirper/u/byte_ghost")
    assert "cf-archive" in page and "cyberfest-archive" not in page
    assert FLAG in client.post(FINAL, data=NAMES).get_data(as_text=True)


def test_exported_repository_matches_the_local_site(tmp_path):
    output = tmp_path / "repo"
    subprocess.run([sys.executable, str(ROOT / "tools/export_github_repo.py"), "--output", str(output)], check=True)
    log = subprocess.run(["git", "log", "--reverse", "--format=%s|%an|%ae|%cs"], cwd=output,
                         capture_output=True, text=True, check=True).stdout.splitlines()
    repo = next(r for r in load_repositories() if r.name == "cyberfest-archive")
    assert log == [f"{c.message}|Ghost Byte|ghostbyte@example.invalid|{c.date[:10]}" for c in repo.commits]
    for path, content in repo.head.files.items():
        assert (output / path).read_text(encoding="utf-8") == content

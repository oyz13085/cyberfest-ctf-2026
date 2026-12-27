# Digital Breadcrumbs: official solution

**Organizers only.** Addresses assume `http://localhost:8000` and local GitHub mode.

## Storyline

A volunteer ran the Cyberfest network desk from 2022 to 2025. After the 2025 event they returned their keys and stopped posting, leaving one message: "Some things are never truly deleted. If you want to know what happened, follow the traces I left behind."

Nothing sinister happened. They were tired, and bad at goodbyes. They left notes in four places under four names, and the last one explains it.

## The four accounts

| Step | Site | Username | Address |
| --- | --- | --- | --- |
| 1 | Chirper | `byte_ghost` | `/chirper/u/byte_ghost` |
| 2 | GitHub | `ghostbyte-labs` | `/github/ghostbyte-labs/cyberfest-archive` |
| 3 | DevTalk | `archived_signal` | `/devtalk/member/archived_signal` |
| 4 | ByteJournal | `quiet_protocol` | `/bytejournal/@quiet_protocol` |

Every page links to a site directory listing these four sites, and each site has its own search. Players never have to guess an address.

### What ties them together

| Evidence | Chirper | GitHub | DevTalk | ByteJournal |
| --- | --- | --- | --- | --- |
| Ran a festival network desk | Bio | README, `notes.txt` | Profile, thread | About page |
| "Leave a light on" | Bio | README | Signature | About page, last article |
| Laptop called Marmalade, orange stickers | Post, 14 Jun 2025 | `notes.txt` | "What do you name your machines?" | About page |
| Badge clocks losing four seconds a day | | `notes.txt`, history | Thread they started | |
| A light in the profile picture | Yes | Yes | Yes | Yes |

## Step 1: Chirper to GitHub

**What the player sees.** A profile with a pinned farewell, jokes, and posts about the event.

**What they should notice.** Two posts:

- 29 Nov 2025, just below the pinned post: "All my volunteer scripts are in a public repository called cyberfest-archive."
- 23 Aug 2025: "I finally moved my old experiments to a code hosting site that keeps every version of my work."

**Why it matters.** The directory describes GitHub as "Code hosting with full version history". The first post gives a name to search for.

**What to do next.** Open GitHub from the directory and search for `cyberfest-archive`. Searching `cyberfest` also works, but returns a decoy too.

## Step 2: GitHub to DevTalk

**What the player sees.** `ghostbyte-labs/cyberfest-archive`. The network desk, Marmalade and "Leave a light on" confirm the owner.

**What they should notice.** Either of these is enough:

- `README.md`: ideas were exchanged "on a developer forum", and the badge clock fix "started as a question I asked them". That gives both the kind of site and the topic.
- `notes.txt`: the full story, then "The full conversation is still up on the forum. Search for "badge clocks". I started that thread, but under a different username."

**Extra clues that reward exploring:**

| Where | What it says |
| --- | --- |
| Repository description | "Most of these began as a question to other people." |
| `archive/old_notes.md` | "Most of my technical conversations still happened in one place" |
| Commit, 14 Sep 2025 | "Back to the old discussions" |
| Commit, 28 Sep 2025 | "Remove thread title from projects.md". The change shows the deleted line: *The badge-clock fix came out of my DevTalk thread, "Badge clocks losing four seconds a day".* |

The deleted line names the forum and proves the pinned post right: nothing is truly deleted. It is not required. To reach it, open the **Commits** tab and click the commit title.

**What to do next.** Open DevTalk and search for `badge clocks`.

## Step 3: DevTalk to ByteJournal

**What the player sees.** The thread "Badge clocks losing four seconds a day", started by `archived_signal`.

**What they should notice.** The story matches `notes.txt` exactly: two rewrites, a clock repairer, a cold storeroom, a fix at the door readers. The notes say "I started that thread", so the owner is the person who **started** it, not one of the people who replied.

Their profile says it at the top: "My long posts live on my personal blog now, mostly about lighthouse logbooks." Their reply in "Where did all the long posts go?" (28 Oct 2025) confirms it.

**Why it matters.** ByteJournal is the only blog site in the directory. The unusual topic identifies the writer.

**What to do next.** Open ByteJournal and search for `lighthouse logbooks`.

## Step 4: ByteJournal to the flag

**What the player sees.** Both words together match only "Low Light Hours" by `quiet_protocol`. Searching `lighthouse` alone also finds a travel blog, and `logbook` alone also finds a bookbinder.

**What they should notice.** The About page mentions the festival network, Marmalade and "Leave a light on". The newest article, "The last label", promises to explain what happened.

**What to do next.** Open "The last label" and enter the forum username it asks for: `archived_signal`.

Capital letters, spaces around the name and a leading `@` are ignored. The label turns over and shows the value of `CTF_FLAG`. The sample value in `.env.example` is `CF26{l34v3_4_l1ght_0n_f0r_th3_n3xt_0n3}`.

With `REQUIRE_TRAIL_CHECK=false` the flag appears as soon as the article opens.

## Decoys

| Site | Decoys | How to rule them out |
| --- | --- | --- |
| Chirper | `cyberfest_crew`, `mira_solders`, `nightbus_nina` | Not the starting account |
| GitHub | `byteghost-dev` | The name is similar, but it is a pixel artist with no link to the event |
| GitHub | `nightowl-ctf` | Cyberfest **players**, not a volunteer |
| GitHub | `tam-tinkers` | A home lab owner, probably `tick_tock_tam` |
| DevTalk | `kettle_logic`, `tick_tock_tam` | They answered the badge question; they did not ask it |
| DevTalk | `ghost_in_the_shellscript` | "Ghost" in the name only; joined in 2024 and never mentions badges |
| ByteJournal | `harbour_weekends`, `paper_tape_pia`, `slow_packets` | Each shares one topic, but none has the shared evidence |

## Other valid ways to solve it

- **Browsing instead of searching.** Each site is small enough to read in full.
- **Through the commit history.** The deleted line leads straight to the thread by title.
- **Through the laptop.** Searching DevTalk or ByteJournal for `Marmalade` finds the right account. This is good OSINT.
- **Starting at ByteJournal.** A player can find the last article early, but still has to identify the DevTalk account.
- **Guessing at the form.** DevTalk shows four accounts, so a player who skips ahead could try each one. This was accepted to keep the last step simple.

## Hints to release if players get stuck

1. "Read every post on the first profile. Where would you put work if you wanted every version kept?"
2. "The front page of a repository is not the whole repository."
3. "Who asked the question, and who only answered it?"
4. "What have they been writing about lately? Not many people would."

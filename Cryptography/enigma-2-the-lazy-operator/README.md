# Enigma II: The Lazy Operator — Solution

**Category:** Cryptography  
**Difficulty:** Medium  
**Author:** Hanqi, Hairil and Jonny  
**Tester:**  
**Flag:** `CF26{LAZY_KEYS_SINK_SHIPS}`  

> Committee only. Do not share this file with participants.

## Challenge

> The second message is signed **Operator 7**, the club's busiest radio operator and, judging by the coffee stains, not its most careful one.
>
> It was sent on **28 December**. You have the codebook page for that day, but one setting is missing. The club had just brought in a stricter rule: the rotors' start position was no longer printed. Instead, the operator had to pick three random letters for every message, called the **message key**.
>
> Without the message key, the message is just noise. But tucked under the machine is a small notebook marked *"Operator 7 - private"*. It seems Operator 7 had a system.
>
> **Your mission:** work out the message key for 28 December, and read the message.
>
> **Flag format:** X is a space. Put the words of the secret phrase in `CF26{}`, joined with underscores.

**Files given:** `codebook_page.txt` (the start position is hidden), `intercept.txt`, the secret message, and `operator_notebook.txt`, the keys Operator 7 used that week.

## Hints (released at set times during the CTF)

1. Find each message key from the notebook on the **keyboard drawing** (it isn't laid out like yours). What do the three letters have in common, and where does the next day's key move to?
2. **Another way in:** the notebook shows how Operator 7 starts every report. There are only 26 x 26 x 26 = 17,576 possible message keys, so a short Python script can try them all and keep the one that gives that opening.

## Solution

### Step 1: Spot the pattern

Find each key from the notebook on the keyboard drawing. Every key is three letters in a row. The keys go through rows 1, 2 and 3, then move one letter to the right:

| Date | Message key | Keyboard row |
|---|---|---|
| 22 Dec | RTZ | row 1 |
| 23 Dec | FGH | row 2 |
| 24 Dec | CVB | row 3 |
| 25 Dec | TZU | row 1 |
| 26 Dec | GHJ | row 2 |
| 27 Dec | VBN | row 3 |
| 28 Dec | ZUI | row 1 |

The keyboard is the German **QWERTZ** layout, so players must use the drawing and not their own keyboard. The key for 28 December is **ZUI**.

### Step 2: Set up the Enigma

In [CyberChef](https://gchq.github.io/CyberChef/), add **Enigma** and enter:

| Setting | On the sheet | In CyberChef |
|---|---|---|
| Rotors (left, middle, right) | I V III | I, V, III |
| Ring settings | 14 03 22 | N, C, V |
| Start (initial value) | hidden | Z, U, I |
| Reflector | B | B |
| Plugboard | AR BY CF DJ EN GT HQ IL KS MW | the same |

![Enigma settings in CyberChef](screenshots/settings.png)

### Step 3: Read the message

The output starts with `CYBERFESTSTATUS`, like every message in the notebook, so the key is right:

```
CYBERFESTSTATUSXNIGHTXSHIFTXCOMPLETEXMUSEUMXDOORSXLOCKEDXALLXQUIETXTHEXSECRETXPHRASEXISXLAZYXKEYSXSINKXSHIPSXEND
```

### Step 4: Build the flag

```
CF26{LAZY_KEYS_SINK_SHIPS}
```

## Alternative routes

| Route | Outline |
|---|---|
| Brute force | Only 26 x 26 x 26 = 17,576 keys. Try them all in Python and keep the one that starts with `CYBERFESTSTATUS` |
| By hand | Only 20 keys are three letters in a row. Try each one in CyberChef |

## Common mistakes

- **Using a normal QWERTY keyboard.** RTZ is not a row there. Use the drawing.
- **Continuing from VBN to BNM.** The next key goes back to row 1.
- **Leaving the ring settings at A A A.** 14 03 22 is N C V.

## Shortcut checks

- [x] The flag and the secret phrase do not appear in any `dist` file
- [x] The pictures have no metadata
- [x] `src/solve.py` solves it from `dist/` alone
- [x] Solved in the real CyberChef website (22 Dec 2026)
- [ ] Solved by someone other than the author

## Build notes

- To change the flag, edit `src/flag.txt` (A-Z and `_` only, and no letter X in the words) and run `python src/gen.py`. Then update `challenge.yml`, this file and the screenshots, because the secret message changes too.

## Background

- **Cillies.** Bletchley Park's name for lazy message keys: `AAA`, `ABC`, keyboard runs,
  a girlfriend's initials, or the position the rotors were already in. The name may
  come from one operator who kept using the initials of a girlfriend called Cillie.
  Cryptanalysts kept lists of each operator's habits.
- **The Herivel tip.** John Herivel guessed that tired operators set the rings, then
  barely turned the rotors before picking their first key of the day. That put the first
  keys of the day close to the ring settings. It helped break the Luftwaffe key in May 1940.
- **QWERTZ.** Enigma's keyboard was German (`QWERTZUIO / ASDFGHJK / PYXCVBNML`). There
  were no digits or punctuation, so numbers were spelled out and X was used as a space.

## References

- [CyberChef](https://gchq.github.io/CyberChef/)
- [Cryptanalysis of the Enigma](https://en.wikipedia.org/wiki/Cryptanalysis_of_the_Enigma)

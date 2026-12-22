# Enigma I: The Codebook — Solution

**Category:** Cryptography  
**Difficulty:** Easy  
**Author:** Hanqi, Hairil and Jonny  
**Tester:**  
**Flag:** `CF26{WELCOME_TO_THE_CIPHER_ROOM}`  

> Committee only. Do not share this file with participants.

## Challenge

> Everyone on campus has heard the rumour. Long ago, the Cyberfest **Signals Club** ran a secret game with real **Enigma** machines, the kind Germany used to protect its messages in the Second World War. Members split into stations across campus and sent each other coded messages, while a listening post tried to intercept them and read them.
>
> Then the club shut down, and its last three messages were packed away unread.
>
> This week, while clearing out the Cyberfest Museum storeroom, you find a dusty wooden box. Inside are an Enigma machine, the three messages and a few loose papers. Taped to the lid is a card: *"To whoever finds this: start at the top."*
>
> The top message is dated **21 December**, and the codebook page for that week is still with it.
>
> **Your mission:** set up an Enigma exactly as the codebook says for that day, and read the message.
>
> **Flag format:** Enigma can only type A-Z, so operators used **X** as a space. Take the secret phrase from the message, join its words with underscores and put them in `CF26{}`. For example, `HELLOXWORLD` becomes `CF26{HELLO_WORLD}`

**Files given:** `codebook_page.txt`, a key sheet for 19 to 21 December, and `intercept.txt`, the secret message.

## Hints (released at set times during the CTF)

1. You don't need a real machine. CyberChef (https://gchq.github.io/CyberChef/) is a free website with an **Enigma** operation: search for it, then drag it into the Recipe.
2. **Matching the sheet to CyberChef:** the rotor order reads left, middle, right. Ring settings are numbers on the sheet but letters in CyberChef (01 = A, 02 = B). The sheet's *start* is what CyberChef calls the *initial value*, one letter per rotor.
3. **If CyberChef misbehaves:** plugboard pairs need one space between them, capital letters, and no space at the end. If the operation turns pink and the output is the same as the input, you've switched on a breakpoint: click the red pause icon to turn it off.

## Solution

### Step 1: Pick the right row

The message is dated **21 December**, so use row **21** of the key sheet.

### Step 2: Set up the Enigma

Open [CyberChef](https://gchq.github.io/CyberChef/), search for **Enigma** and drag it into the Recipe. Enter row 21:

| Setting | On the sheet | In CyberChef |
|---|---|---|
| Rotors (left, middle, right) | II IV I | II, IV, I |
| Ring settings | 05 12 20 | E, L, T |
| Start (initial value) | MUS | M, U, S |
| Reflector | B | B |
| Plugboard | AQ BJ CW DM EZ FO GU HK IP LS | the same |

![Enigma settings in CyberChef](screenshots/settings.png)

### Step 3: Read the message

Paste the secret message into the Input. The output is:

```
CYBERFESTXARCHIVEXTOXALLXNEWXMEMBERSXWELCOMEXTOXTHEXCIPHERXROOMXYOUXHAVEXSETXTHEXMACHINEXCORRECTLYXTHEXSECRETXPHRASEXISXWELCOMEXTOXTHEXCIPHERXROOMXEND
```

Read each X as a space: "... THE SECRET PHRASE IS WELCOME TO THE CIPHER ROOM END".

### Step 4: Build the flag

```
CF26{WELCOME_TO_THE_CIPHER_ROOM}
```

## Common mistakes

- **Using row 19 or 20.** The output is nonsense.
- **Leaving the ring settings at A A A.** The sheet's numbers must be turned into letters.
- **Entering the rotors backwards.** The sheet reads left, middle, right.

## Shortcut checks

- [x] The flag and the secret phrase do not appear in any `dist` file
- [x] The pictures have no metadata
- [x] `src/solve.py` solves it from `dist/` alone
- [x] Solved in the real CyberChef website (22 Dec 2026)
- [ ] Solved by someone other than the author

## Build notes

- To change the flag, edit `src/flag.txt` (A-Z and `_` only, and no letter X in the words) and run `python src/gen.py`. Then update `challenge.yml`, this file and the screenshots, because the secret message changes too.

## Background

- Every day the German army issued a new sheet like this one. A whole month's
  settings were printed on a single page, and operators cut off and burned each day's row
  after use. That's why captured codebooks ("pinches") were so valuable to Bletchley Park.
- Ring settings (Ringstellung) were printed as numbers on the Enigma I because the
  rotor rims on that model were marked 01-26 instead of A-Z.
- The plugboard (Steckerbrett) swapped letter pairs before and after the rotors.
  With 10 cables it multiplied the number of possible keys by about 150 trillion.

## References

- [CyberChef](https://gchq.github.io/CyberChef/)
- [Enigma machine](https://en.wikipedia.org/wiki/Enigma_machine)

# Enigma III: Weather Report — Solution

**Category:** Cryptography  
**Difficulty:** Hard  
**Author:** Hanqi, Hairil and Jonny  
**Tester:**  
**Flag:** `CF26{CRIBS_BEAT_THE_MACHINE}`  

> Committee only. Do not share this file with participants.

## Challenge

> The last message is at the very bottom of the box. The listening post never managed to read it. Someone has circled it in red pencil and written: *"Impossible?"*
>
> It was intercepted at **06:00 on 30 December**, and nobody knew which station sent it. Half of that day's codebook page has been torn off. You still have the **rotor order** and **ring settings**, but the **plugboard** and the **start position** are gone. That leaves about 9,000,000,000,000,000,000 possible settings. A computer trying a billion every second would need almost 300 years.
>
> Britain's codebreakers at Bletchley Park faced this same problem every morning. Their way in was a **crib**: a few words they already knew had to be somewhere in the message. They fed the crib to the **Bombe**, a machine designed by Alan Turing, and it did the searching for them. CyberChef has a Bombe too, and the museum has left you a **guide with a practice message**. Try the practice first.
>
> **Your mission:** find your crib, run the Bombe and read the message nobody could.
>
> **Flag format:** X is a space. Put the words of the secret phrase in `CF26{}`, joined with underscores.

**Files given:** `intercept.txt` (the secret message), `torn_codebook_page.txt`, `old_weather_report.txt`, `bombe_guide.txt` (how to use CyberChef's Bombe) and `bombe_practice.png` (what the practice looks like).

## Hints (released at set times during the CTF)

1. **Placing the crib.** Your crib comes from the old weather report. The callsign is 3 to 6 letters, then an X, so `WEATHERREPORT` must start at offset 4, 5, 6 or 7. Write it under the secret message at each one. The last note in that file tells you how to rule offsets out.
2. **Running the Bombe.** Use the rotors and reflector from the torn page. For the crib, use 15 to 20 letters of the known format, starting at `WEATHERREPORT` and keeping the X's. Every other step is the same as in the practice message.
3. **Nonsense from the very first letter?** You probably typed the rotor stop as your start position. Turn its last letter back by your offset first, as in step 5 of the guide.
4. **Almost readable?** One cable is missing. Find a word you can guess and compare it letter by letter. If you see `SUNNT` where `SUNNY` should be, then T and Y are swapped, so add the pair `TY`. Skip words that are completely scrambled and look for a swap that happens more than once.

## Hidden settings

| Item | Value |
|---|---|
| Rotors, rings, reflector | IV II V, 01 01 01, B (given) |
| Start position | WLA |
| Plugboard | CM DP NO RS UY GI |
| Callsign | HERON, so the crib starts at offset 6 |

## Solution

### Step 1: Learn the Bombe

`bombe_guide.txt` walks through a practice message with different rotors, crib and offset. It teaches the tool without giving away this challenge.

![Practice message in CyberChef](dist/bombe_practice.png)

### Step 2: Place the crib

The old report shows that every message starts `<CALLSIGN>XWEATHERREPORTXCYBERFESTXCAMPUSX`. Callsigns are 3 to 6 letters, so `WEATHERREPORT` starts at offset 4, 5, 6 or 7. Enigma never turns a letter into itself, so any offset where the same letter lines up is impossible:

```
crib:      WEATHERREPORT
offset  4: RJQWKAKNPEOYW  impossible: O over O
offset  5: JQWKAKNPEOYWD  impossible: E over E
offset  6: QWKAKNPEOYWDP  OK (possible)
offset  7: WKAKNPEOYWDPR  impossible: W over W
```

Only offset **6** is left.

### Step 3: Run the Bombe

In [CyberChef](https://gchq.github.io/CyberChef/), add **Bombe** with rotors IV, II, V, reflector B, crib `WEATHERREPORTXCYBER` and offset 6. It gives exactly one stop:

![Bombe result](screenshots/bombe.png)

- **Rotor stop:** WLG is the position at the start of the crib. Turn the last letter back 6: G, F, E, D, C, B, **A**. The message starts at **WLA**.
- **Plugboard:** keep only the pairs with two different letters: `CM DP NO RS UY`.

### Step 4: Find the missing cable

Switch to **Enigma** with rings A A A, start W L A and those five pairs. The text is almost readable:

```
HERONXWEATHERREPORTXCYBERFESTXCRMPUSXSKYXCLOUAYYWGNDXSTRONIJFROMXWESTXRCGNXLATERXYHEXSECRUTXPHRASEXGSXCRGBSVBEATXTSEXMVCHGNEXEND
```

![Almost readable](screenshots/almost.png)

`WGND` should be `WIND`, and `RCGN` should be `RAIN`. Both have G where I should be, so the missing pair is **GI**.

### Step 5: Read the message

With `CM DP NO RS UY GI`:

```
HERONXWEATHERREPORTXCYBERFESTXCAMPUSXSKYXCLOUDYXWINDXSTRONGXFROMXWESTXRAINXLATERXTHEXSECRETXPHRASEXISXCRIBSXBEATXTHEXMACHINEXEND
```

![Solved](screenshots/solved.png)

### Step 6: Build the flag

```
CF26{CRIBS_BEAT_THE_MACHINE}
```

## Alternative routes

| Route | Outline |
|---|---|
| Try all four offsets | CyberChef rejects 4, 5 and 7 with "Invalid crib". This teaches the same lesson as step 2, so it is fine |
| Python | `src/solve.py` places the crib, runs its own Bombe and finds the last cable |

## Common mistakes

- **Using WLG as the start position.** That is where the crib starts. Turn it back by the offset.
- **Copying every plugboard pair.** `EE` means E has no cable. CyberChef rejects it.
- **Using the whole known format as the crib.** CyberChef says it is too long. Use 15 to 20 letters.
- **A space at the end of the plugboard box.** CyberChef shows "Plugboard must be a whitespace-separated list of uppercase letter pairs".
- **The Enigma box turns pink and the output does not change.** That is a breakpoint. Click the pause icon.

## Shortcut checks

- [x] The flag and the secret phrase do not appear in any `dist` file
- [x] The pictures have no metadata
- [x] `src/solve.py` solves it from `dist/` alone
- [x] Solved in the real CyberChef website (22 Dec 2026)
- [x] The guide's practice message shares no rotor order, crib, offset or cables with the real one
- [ ] Solved by someone other than the author

## Build notes

- To change the flag, edit `src/flag.txt` (A-Z and `_` only, and no letter X in the words) and run `python src/gen.py`. Then update `challenge.yml`, this file and the screenshots, because the secret message changes too.

## Background

- **Cribs.** German weather stations sent reports at the same time every day in a fixed
  format. Words like *WETTERVORHERSAGE* (weather forecast) were gifts to Bletchley Park.
  Their units also sent "*keine besonderen Ereignisse*" (nothing to report) day after day.
- **No letter is ever itself.** The reflector made Enigma self-reciprocal (the same
  settings encrypt and decrypt), but it also meant a letter could never encrypt to itself.
  That's exactly what step 2 exploits. Mavis Batey once spotted that a long Italian
  message contained no letter L. She worked out it was a test message of nothing but L's.
- **The Bombe.** Polish cryptanalysts (Rejewski, Rozycki, Zygalski) broke Enigma in 1932
  and built the first "bomba". Turing designed the British Bombe in 1939-40, and Gordon
  Welchman added the diagonal board, which made it far more powerful. The Bombe in
  CyberChef (and in `src/solve.py`) works the same way.

## References

- [CyberChef](https://gchq.github.io/CyberChef/)
- [Bombe](https://en.wikipedia.org/wiki/Bombe)
- [Cryptanalysis of the Enigma](https://en.wikipedia.org/wiki/Cryptanalysis_of_the_Enigma)

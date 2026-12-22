# Where Is Din? — Solution

**Category:** OSINT  
**Difficulty:** Easy  
**Author:** Hanqi  
**Tester:**  
**Flag:** `CF26{phileo_damansara_merdeka_conlay}`  

> Committee only. Do not share this file with participants.

## Challenge

> Din is a first-year at UM. He takes the same bus and the same LRT home every single day, so how hard could it be?
>
> Today he got on the wrong bus. Then he fell asleep. Then his phone died in the middle of a sentence, and dinner is getting cold.
>
> All we have are his last messages. Follow his journey using public bus and train information, then work out three stations:
>
> 1. where the bus dropped him off
> 2. where he woke up
> 3. where he was when his phone died
>
> Flag format: `CF26{first_second_third}`, all lowercase, words separated by underscores. Use the station names on the official rail map, without line names, station codes or sponsor names. For example, Taman Jaya, Gombak and Kajang would be `CF26{taman_jaya_gombak_kajang}`.
>
> Din is made up. You don't need to contact anyone or go anywhere.

**Files given:** `last_messages.png`, a drawn picture of a made-up chat.

![Din's last messages](dist/last_messages.png)

## Hints (released at set times during the CTF)

1. Search for the Klang Valley Integrated Transit Map and keep it open. For the bus, look up which routes serve Universiti Malaya and read their stop lists.
2. Two stations with different names can be joined by a walkway. The map shows them linked together.
3. The station at the Twin Towers is KLCC. Work out which way the train was going, then count from there.

## The journey

| Time | What Din did | Station | Line |
|---|---|---|---|
| 16:10 | Boarded outside the UM library | Perpustakaan UM | Bus T815 (he wanted T789) |
| 16:43 | Dropped off after Eastin Hotel | **Phileo Damansara** | MRT Kajang Line |
| | Planned to change here | Pasar Seni | |
| 17:09 | Woke up one stop late | **Merdeka** | |
| 17:18 | Walked through the linkway | Plaza Rakyat | LRT Ampang / Sri Petaling Line |
| | One stop, then changed | Masjid Jamek | LRT Kelana Jaya Line |
| 17:34 | Noticed the Twin Towers | KLCC | going towards Gombak |
| | Got off at the next station | Ampang Park | |
| 17:45 | Walked to the MRT | Ampang Park | MRT Putrajaya Line |
| 17:48 | Phone died after two stops | **Conlay** | |

![Route map](screenshots/route_map.png)

## Solution

### Step 1: Find the wrong bus

Two "T" buses stop at the UM library. **T789** goes to LRT Universiti and is the one Din wanted. The other is **T815**. Searching for `bus Universiti Malaya Eastin Hotel MRT` or `T815 bus route` finds a stop list that ends:

```
... Pusat Asasi Mahallah Aisyah UIAM > Eastin Hotel > MRT Phileo Damansara
```

The first station is **Phileo Damansara**.

![T815 stop list, last two stops marked](screenshots/t815_stops.png)
![Phileo Damansara MRT station](screenshots/phileo_damansara.jpg)

### Step 2: Find where he woke up

Phileo Damansara is on the MRT Kajang Line. "The station named after the art market" is **Pasar Seni**, where the line meets the LRT Kelana Jaya Line to Universiti. He was heading towards Kajang and woke up one stop too late:

```
Phileo Damansara > Pusat Bandar Damansara > Semantan > Muzium Negara > Pasar Seni > Merdeka
```

The second station is **Merdeka**.

### Step 3: Follow the linkway

Merdeka is joined by a walkway to **Plaza Rakyat** LRT station. The stations on either side are Hang Tuah and Masjid Jamek. Only **Masjid Jamek** is on the Kelana Jaya Line, which goes to Universiti.

![Merdeka station, sign to Plaza Rakyat LRT](screenshots/merdeka_linkway.jpg)

### Step 4: Go the wrong way

From Masjid Jamek, Universiti is towards Putra Heights. Din saw the Twin Towers (**KLCC**), so he was going towards Gombak. The next station is **Ampang Park**.

### Step 5: Find where his phone died

Ampang Park has a walkway to the MRT Putrajaya Line. Two stops towards Putrajaya:

```
Ampang Park > Persiaran KLCC > Conlay
```

The third station is **Conlay**. The Kuala Lumpur Craft Complex (Kompleks Kraf) is nearby, which matches the handicraft clue.

![Conlay MRT station](screenshots/conlay.jpg)

### Step 6: Build the flag

```
CF26{phileo_damansara_merdeka_conlay}
```

## Common mistakes

- **Starting from LRT Universiti.** That is where Din meant to go. The Eastin Hotel clue rules it out.
- **Answering Pasar Seni for the second station.** He woke up one stop *after* it.
- **Using Plaza Rakyat for the second station.** He walked there after waking up at Merdeka.
- **Counting Ampang Park as stop one.** Two stops means two stations after it. Persiaran KLCC is only one stop.
- **Adding a sponsor name.** Station signs and other websites may say Merdeka-Maybank or Conlay-Kompleks Kraf. The flag uses the plain names.

## Shortcut checks

- [x] `strings` on the image does not reveal the flag, and it has no metadata
- [x] The three station names do not appear in the image
- [x] `src/solve.py` finds exactly one answer
- [ ] T815 route, station names and linkways re-checked just before the event
- [ ] Solved by someone other than the author

## Build notes

- To change the story, edit `src/chat.json` and run `python src/gen.py` (needs Pillow). Then update `src/solve.py`, `src/flag.txt`, `challenge.yml` and this file.
- `src/network.json` holds the stop lists from Prasarana's official open data, downloaded on 22 Dec 2026.
- The times in the chat are close to the real timetable.
- `src/route_map.py` draws the route map. If the journey changes, update the list at the top and run it again.

## References

- [MRT feeder bus T815 stop list](https://mrt.com.my/feeder_bus/t815.htm)
- [Merdeka MRT station](https://en.wikipedia.org/wiki/Merdeka_MRT_station)
- [Ampang Park LRT station](https://en.wikipedia.org/wiki/Ampang_Park_LRT_station)
- [Conlay MRT station](https://en.wikipedia.org/wiki/Conlay_MRT_station)
- [Malaysia's open transport data](https://developer.data.gov.my/realtime-api/gtfs-static)

## Picture credits

- `phileo_damansara.jpg`: [Wiki Farazi](https://commons.wikimedia.org/wiki/File:KG12_Phileo_Damansara_MRT_Overall_View_20221127_122608.jpg), CC0
- `merdeka_linkway.jpg`: [\*angys\*](https://commons.wikimedia.org/wiki/File:Merdeka_MRT_Station_to_Plaza_Rakyat_LRT_2_(211106).jpg), CC BY-SA 4.0, resized
- `conlay.jpg`: [LegendaryLim](https://commons.wikimedia.org/wiki/File:Conlay_MRT_station_(16.03.23).jpg), CC BY-SA 4.0, resized
- `t815_stops.png`: screenshot of [mrt.com.my](https://mrt.com.my/feeder_bus/t815.htm), 22 Dec 2026

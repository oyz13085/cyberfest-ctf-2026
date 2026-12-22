# I Love Paris — Solution

**Category:** OSINT  
**Difficulty:** Medium  
**Author:** cha  
**Flag:** `CF26{jalan_sawi_7}`  

> Committee only. Do not share this file with participants.

## Challenge

> I saw a reel where someone posted a photo of a telecom tower with the caption "I love Paris". So I recreated it when I saw one.
>
> Obviously, I'm not in Paris. I'm somewhere in southern Malaysia, and my Eiffel Tower is owned by Celcom. The lighting was poor and the colors didn't come out true: the water tank beside it has dark bands that are actually blue, and its body is white.
>
> Narrow down to the state, then the housing estate/neighbourhood, locate the tower, then work out which street I was standing on when I took this photo.
>
> Flag format: `CF26{jalan_streetname_number}`, all lowercase, words separated by underscores. For example, a road called Jalan Enam 7 would be `CF26{jalan_enam_7}`. Street name is one word only.

**Files given:** `effiel.jpg`, a photo of a telecom tower and a water tank. Its EXIF holds a fake GPS location in Paris.

## Hints (released at set times during the CTF)

1. The first word on tank is TAMAN if it's not obvious.
2. The water tank design suggests it's operated by Ranhill SAJ.
3. If you look closely, there's a SRI partially blocked behind the tower, after TAMAN.
4. The neighbourhood is in Kota Tinggi.

## Where it was taken

| Item | Value |
|---|---|
| Photographer's position | `1.72383, 103.89035` (1°43'25.80"N 103°53'25.26"E) |
| Facing | Roughly north-west, slightly tilted relative to the tower-tank line |
| Estate | Taman Sri Lalang, 81900 Kota Tinggi, Johor |
| Tower | Google Maps pin "CELCOM TOWER Sri Lalang JBA", 9, Jalan Sawi 7 |
| Water tank | Ranhill SAJ tank beside the tower, no pin on Google Maps |
| Tank text (current) | "1003 TAMAN SRI LALANG", white body, blue bands |
| Answer street | Jalan Sawi 7 |

Google Maps satellite imagery is not up to date (at some point) and shows the old tank (white body, "TAMAN SRI LALANG" only, no "1003", no stripes). Google Earth has the updated tank, which matches the photo. The telecom tower is the same in both.

![Google Maps pin](screenshots/maps_pin.png)
![Google Earth tank, updated imagery](screenshots/google_earth_view.png)
![Google Maps old imagery](screenshots/google_maps_view.png)

## Solution

### Step 1: Read the photo

The tank reads "1003 TAMA...". "TAMA" is **TAMAN** (Malay for housing estate). Behind the tower, a partially hidden **SRI** follows it. The description says the telecom tower belongs to **Celcom**.

### Step 2: Identify the state from the water tank

The white body with blue bands is the livery of **Ranhill SAJ**, the water operator in Johor. A search such as this leads there:

```
southern Malaysia water tank white blue stripes operator
```

A simpler way: southern Malaysia narrows to Johor, Melaka and Negeri Sembilan. Look up "[state name] tangki air" or "[state name] water tank" and compare the designs.

![Water tank livery comparison between Melaka, Johor, and N9](screenshots/livery_comparison.png)
![Johor Ranhill water tank livery](screenshots/ranhill_livery.png)

### Step 3: Find the housing estate

Search Google Maps for:

```
johor taman sri celcom tower
```

Or search `celcom tower Johor` and look for pins containing "Sri". The pin **CELCOM TOWER Sri Lalang JBA** appears, with the address *9, Jalan Sawi 7, Taman Sri Lalang, 81900 Kota Tinggi*. "SRI" on the tank matches "Sri Lalang" in the pin name. Searching `Taman Sri Lalang` directly also works.

![Search results](screenshots/search_results.png)
![Taman Sri Lalang polygon](screenshots/estate_polygon.png)

### Step 4: Confirm the tank beside the tower

Open satellite view at the pin. Google Maps and Google Earth both show the tower and the tank. Google Earth has the updated tank text and blue bands.

### Step 5: Work out the street

The tower stands in front of the tank, so the tower is nearer to the camera. Draw a line from the tank through the tower and keep going: the camera is on that side, facing roughly north-west and slightly off the line. It lands on **Jalan Sawi 7**. Google Maps and Google Earth both work for this, and Street View shows the tower and tank from the street.

![Street View confirmation](screenshots/street_view.png)

### Step 6: Build the flag

Lowercase the street name and join the words with underscores:

```
CF26{jalan_sawi_7}
```

## Alternative routes

| Route | Outline |
|---|---|
| Tank text | "TAMAN SRI ..." plus Johor, search Taman Sri Lalang, find the pin |
| Tower | `celcom tower Johor`, filter pins matching the format "jalan streetname number", match the tank |
| Ranhill | Tank livery gives Johor, then browse satellite view near Celcom towers |

## Common mistakes

- **Digging into the 1003 code.** The code is internal to Ranhill SAJ and it's not released publicly, so the code does not give reliable information for solving this.
- **Naively using reverse image search tool on the photo.** Both towers are not significant nor unique landmarks, doing this will not return useful results.
- **Trusting the EXIF.** The GPS points to the Eiffel Tower (`48.85837, 2.29448`). It is a decoy that fits the title.
- **Reading the bands as black.** The lighting makes the blue look dark.
- **Submitting a neighbouring street.** `jalan_sawi_6` and `jalan_sawi_8` are wrong, because the camera line lands on one street only.
- **Using Overpass.** Taman Sri Lalang is not mapped as an area in OpenStreetMap, and the tower is an untagged `building=yes`.

## Shortcut checks (done 22 Dec 2026)

- [x] The photo's GPS is the Paris decoy, and the real location is not in the file
- [x] The only other metadata found is an Artist/author tag, `cha`
- [ ] Pin name, street label and Google Earth imagery re-checked before the event
- [ ] Playtested by someone other than the author

## Build notes

- The photo is an original, taken at the position above. The Paris GPS was added to its EXIF afterwards.
- There is no solve script. The challenge is solved by hand with Google Maps and Google Earth.

---

Anyways here's the meme reference

![i love paris](screenshots/title.jpg)

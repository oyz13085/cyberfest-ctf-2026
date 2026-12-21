# Challenge Solution: "I Love Paris" (OSINT, Medium)

**Flag:** `CF26{jalan_sawi_7}`

> Confidential. For committee members and testers only.

---

## 1. Challenge description (as shown to players)

> I saw a reel where someone posted a photo of a telecom tower with the caption "I love Paris". So I recreated it when I saw one.
>
> Obviously, I'm not in Paris. I'm somewhere in southern Malaysia, and my Eiffel Tower is owned by Celcom. The lighting was poor and the colors didn't come out true: the water tank beside it has dark bands that are actually blue, and its body is white.
>
> Narrow down to the state, then the housing estate/neighbourhood, locate the tower, then work out which street I was standing on when I took this photo.
>
> Flag format: `CF26{jalan_streetname_number}`, all lowercase, words separated by underscores. For example, a road called Jalan Enam 7 would be `CF26{jalan_enam_7}`. Street name is one word only.

**Attachment:** `effiel.jpg`

**Hints**

| # | Text |
|---|------|
| 1 | The first word on tank is TAMAN if it's not obvious. |
| 2 | The water tank design suggests it's operated by Ranhill SAJ. |
| 3 | If you look closely, there's a SRI partially blocked behind the tower, after TAMAN. |
| 4 | The neighbourhood is in Kota Tinggi. |

---

## 2. Ground truth

| Item | Value |
|------|-------|
| Photographer's position | `1.72383, 103.89035` (1°43'25.80"N 103°53'25.26"E) |
| Facing | Roughly north-west, slightly tilted relative to the tower-tank line |
| Estate | Taman Sri Lalang, 81900 Kota Tinggi, Johor |
| Tower | Google Maps pin "CELCOM TOWER Sri Lalang JBA", 9, Jalan Sawi 7, Taman Sri Lalang |
| Water tank | Ranhill SAJ tank beside the tower, no pin on Google Maps |
| Tank text (current) | "1003 TAMAN SRI LALANG", white body, blue bands |
| Answer street | Jalan Sawi 7 |

**Imagery note:** Google Maps satellite imagery is not up to date (at some point) and shows the old tank (white body, "TAMAN SRI LALANG" only, no "1003", no stripes). Google Earth has the updated tank ("1003 TAMAN SRI LALANG" with blue stripes), which matches the photo. The telecom tower is the same in both.

![Google Maps pin](screenshots/maps_pin.png)
![Google Earth tank, updated imagery](screenshots/google_earth_view.png)
![Google Maps old imagery](screenshots/google_maps_view.png)

---

## 3. Intended solution path

### Step 1: Read the photo
- The tank reads "1003 TAMA...". "TAMA" is **TAMAN** (Malay for housing estate).
- Behind the tower, a partially hidden **"SRI"** follows TAMAN.
- The mast is a telecom tower. The description states the operator is **Celcom**.

### Step 2: Identify the state (Johor) from the water tank livery.
- The tank's white body with blue bands is the livery of **Ranhill SAJ**, the water operator in Johor.
- A search such as `southern Malaysia water tank white blue stripes operator` leads to Ranhill SAJ, whose service area is Johor.
- Another naive way is to narrow it down like this: Southern Malaysia narrows to Johor, Melaka, Negeri Sembilan. Look up "[state name] tangki air" or "[state name] water tank". See photo below as a comparison of their visual difference. And the Johor Ranhill livery.
  ![Water tank livery comparison between Melaka, Johor, and N9](screenshots/livery_comparison.png)
  ![Johor Ranhill water tank livery](screenshots/ranhill_livery.png)

### Step 3: Find the housing estate
- Search Google Maps for `johor taman sri celcom tower`, or `celcom tower Johor` and look for pins containing "Sri".
- The pin **CELCOM TOWER Sri Lalang JBA** appears, with the address *9, Jalan Sawi 7, Taman Sri Lalang, 81900 Kota Tinggi*, shown as "Jalan Sawi 7 on Maps desktop view", obvious answer.
- Searching `Taman Sri Lalang` directly also works. The estate polygon exists on Google Maps.
- "SRI" on the tank matches "Sri Lalang" in the pin name.

  ![Search results](screenshots/search_results.png)
  ![Taman Sri Lalang polygon](screenshots/estate_polygon.png)

### Step 4: Confirm the tank beside the tower
- Open satellite view at the pin. Google Maps and Google Earth both show the tower and the tank. Google Earth has the updated tank with "1003 TAMAN SRI LALANG" and blue bands, while Maps shows the older version.
- The tank text, bands and position beside the mast match the photo.

### Step 5: Work out the street the photo was taken from
- In the photo the tower stands in front of the tank and hides part of its text. The tank is at the lower left of the tower.
- The tower is therefore nearer to the camera. A line drawn from the tank through the tower and extended away from them leads to the camera side.
- The camera was facing roughly north-west and was tilted slightly off the tower-tank line.
- The line lands on one street, **Jalan Sawi 7**. The photographer's position roughly `1.72383, 103.89035` is on that street.
- Google Maps and Google Earth are both suitable for finding the direction. Maps imagery is older, but the tower is the same, so the line works in either.
- Street View shows the street name and the tower and tank from the street.

  ![Street View confirmation](screenshots/street_view.png)

### Step 6: Build the flag
- Street name on the map: **Jalan Sawi 7**
- Lowercase with underscores: `jalan_sawi_7`
- Flag: **`CF26{jalan_sawi_7}`**

---

## 4. Alternative routes

| Route | Outline |
|-------|---------|
| Tank text | "TAMAN SRI ..." plus Johor, search Taman Sri Lalang, find the pin |
| Tower | `celcom tower Johor`, filter pins matching the format "jalan streetname number", match the tank |
| Ranhill | Tank livery gives Johor, then browse satellite view near Celcom towers |
| Hints | Hints 1 to 4 narrow the search step by step |

---

## 5. Other notes

- The title "I Love Paris" is a joke on the lattice tower resembling the Eiffel Tower. The photo is not from Paris.
- The photo's colours are off: the blue bands appear dark or black. The description explains this.
- The tank has no pin on Google Maps, so the tower is found first and the tank beside it.
- The photo's EXIF contains only a decoy GPS location, `48.85837, 2.29448` (Eiffel Tower, Paris). It is fake and fits the title. No other metadata is present, and the real location is not stored in the file.
- Taman Sri Lalang is not mapped as an area in OpenStreetMap, and the tower there is an untagged `building=yes`. Because of this Overpass query is not the intended and recommended way for this.

---

## 6. What each hint gives

| Hint | Gives |
|------|-------|
| 1 | The tank's first word is TAMAN |
| 2 | The operator is Ranhill SAJ, which operates in Johor |
| 3 | The estate's second word is SRI |
| 4 | The district is Kota Tinggi |

---

## 7. Flag validation

- Expected flag: `CF26{jalan_sawi_7}`
- Neighbouring streets (for example `jalan_sawi_6`, `jalan_sawi_8`) are incorrect, because the camera line lands on one street only.

---

Anyways here's the meme
![i love paris](screenshots/title.jpg)

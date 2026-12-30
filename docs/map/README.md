# Map: the steppe and the Jin Empire about 1200

![Map](steppe-and-jin.jpg)

This is a reference map, not the game board. The battles run from Temüjin's early wars to 1211.

There is also an [illustrated version](illustrated-map.svg) for the game, described at the end.

## How sure each part is

| Part | Source | How exact |
| --- | --- | --- |
| Land, rivers, lakes, relief | Natural Earth 1:10m and the Terrain Tiles on AWS. The Tu'ula, Khalkha and the river between the Buir and Hulun lakes are missing from Natural Earth, so they are traced along the valleys | Modern data, with the changes listed below |
| Peoples | De Rachewiltz, *Secret History*, Map 1. Some names moved a little for legibility | Rough. Nomads had no fixed borders, so the map draws none |
| Steppe sites and battles | Measured from the same Map 1 by fitting it to known points (typical error about 10 km, worst 25 km) | The author's own locations are often scholarly guesses. Lake Baljuna is disputed. The date of Yehu Ridge is from the History of Jin |
| Border walls | Measured from Shelach-Lavi and others (2020), Figure 1 | About 10 to 30 km. Good for the shape, not for one fort. Huanzhou falls just outside the wall here, which may only be this error |
| State borders | Measured from the same paper, Figure 2, which is itself generalized. The Jin border follows the walls | Rough, tens of km or more |
| Towns | Positions of the modern towns or ruins | Good. Taizhou's site is debated |

Town, pass and mountain coordinates were entered from general knowledge. Those with a modern town of the same site were compared with a list of city coordinates; the ruins, passes and Burqan Qaldun were not separately checked.

**Known mistake:** this map puts the name Bu'ura Steppe at Talqun Aral. Map 1 has it about 30 km further east. The illustrated map is corrected.

## Changes from the modern land

- **Lower Yellow River**: today's course dates from 1855, so it is removed. In 1194 the river broke its banks at Yangwu and ran east past Fengqiu (History of Jin). Its lower course then lay south of this map.
- **Qing River**: the modern Yellow River's last stretch lies roughly in the old bed of the North Qing River, which the History of Jin calls the former course of the Ji. It is drawn under that name.
- **Yellow River delta**: grew after 1855, so it is cut back. The older shore is approximate. The coast near Tianjin also lay further inland, but the map does not show that.
- **Yellow River bend**: both the northern and the southern channel are drawn. The northern one was then the main one, from general knowledge.
- **Modern lakes**: reservoirs are removed, and so are Songhua Lake (a reservoir) and Ulansuhai Lake (formed in the 1800s, from general knowledge).

## Files

- `make_map.py` draws the map. It says how to run it. `cmake --build build --target images` in the main folder draws this and every other picture, see [Make the pictures](../../README.md#make-the-pictures).
- `places.csv`, `peoples.csv`: names and positions. Edit them to change the map.
- `lines.json`: walls (`inner`, `outer`, `north`) and borders (`jin_ne`, `xia`), as longitude and latitude.

## The illustrated map

`make_illustrated_map.py` draws `illustrated-map.svg`, using `make_map.py` for the same land, water, walls, borders and places. It is all vector, with no pictures and no fonts needed to view it. The designer chose this version for the game: the painting follows *A Thousand Li of Rivers and Mountains* (1113), on old silk. The names and the key are free of texture.

### The board

`make_illustrated_map.py ../../build/map-data scroll silk hex` lays the hexes over it and writes two files:

- `board.svg`: the same picture with 21 by 14 hexes, 145 km wide, with a corner at the top.
- `hexes.csv`: what is in each hex. Ground, realm, place or people, and the directions of walls, roads and trails (0 east, then clockwise to 5 north-east).

The game with hexes is under the git tag `hexes`.

No hexes lie under the key. `hexes.py` holds the rules for all this. They are made up, and listed in [sources.md](sources.md#hexes-of-the-board).

### The board with regions

`make_illustrated_map.py ../../build/map-data scroll silk regions` draws the other version of the board, with 58 regions in place of hexes. It writes three files:

- `board-regions.svg`: the picture. `tools/make_images.py` makes `images/board.jpg` and `images/steppe.jpg` from it.
- `regions.json`: what each region holds, its neighbours, and what lies between them (wall, old wall, river, road, trail). `tools/make_board.py` turns it into `src/board_data.rl`.
- [regions.md](regions.md): the source of each region, and what we made up. It comes from `regions.csv`, which is the file to edit.

### Where things come from

**Where each thing comes from is in [sources.md](sources.md)**, for every name, position, symbol, colour and ornament. It is written from `sources.csv`. The script stops if something drawn has no row there, and the groups in the SVG carry the same key as `data-source`.

- **From the data:** rivers, coasts, lakes, walls, realms and places. Mountains stand where the elevation data shows rugged country, but their number, size and grouping are only an impression. The low Khingan and Yin ranges are helped by hand.
- **Borders:** only the edge of a realm is coloured, inside its border. The colour is drawn over the land, and the script lets no mountain or tree stand on it.
- **Roads:** the stops come from the *History of Jin* and from travellers of 1125 and 1221 (see `sources.md`). The line between two stops is worked out as the easiest way over the land, so the exact course is a guess. White lines are roads. The dashed line is the way a traveller took over the steppe in 1221.
- **Frame:** the winding water pattern (曲水), in the version called "incense seal" (香印), traced from a plate in the *Yingzao Fashi*, the Song building manual of 1103. The graded blue and green borders with a white line follow its chapter on painting, but as smooth gradients where the manual has steps. The pattern stands only near the corners, and the rest of the band is plain.
- **Old walls:** the outer wall is a low worn rampart with beacon mounds, and the northern one is left in broken stretches.
- **Seals and directions:** the large seal reads 可汗之汗, "khan of khans", and the small one 草原, "grassland". They are made for the game. The needle has 北東南西, north, east, south and west.
- **Herds:** they graze only where the *History of Jin* or the *Secret History* mentions herds or good grass, on the nearest free ground.
- **Shadows:** the light comes from the upper left (`SUN` in the script). They are a modern addition.
- **Decoration:** trees, grass, dunes, mist, and the number and kind of tents.
- **Moved for legibility:** some symbols stand beside their true position, which a red dot marks when the shift is more than 12 km. Peoples' names and tents may stand up to about 100 km from their place, on the nearest free ground.
- **Great Assembly 1206:** the Secret History (§202) puts it at the source of the Onan. The exact point is my guess.
- **For the program:** one unit is one kilometre. Each place is a group such as `place-zhongdu`, with `data-x`, `data-y`, `data-lon` and `data-lat`. The realms are `realm-jin` and `realm-western-xia`. They hold the coloured edge, not the whole area. The roads are groups such as `road-juyong`.

### Candidates

The same map in five styles. `sources.md` describes the chosen one. `styles.py` holds the colours and brushwork of each; add a style's name after the data folder to draw it.

| Style | File | After | How closely |
| --- | --- | --- | --- |
| C, `mist` | [candidates/mist.svg](candidates/mist.svg) | *A Diplomatic Mission to the Jin*, about the late 1150s | From a picture of the whole scroll |
| A, `scroll` | [candidates/scroll.svg](candidates/scroll.svg) | *A Thousand Li of Rivers and Mountains*, 1113: tall summits, falling ranges, domes, knolls and pale far hills, each drawn anew, and low green banks | From a small picture |
| A on old silk, `scroll silk`, **chosen for the game** | [illustrated-map.svg](illustrated-map.svg) | The same map, with uneven silk threads, stains and worn paint. The key and the names are left clean | Invented, made from random noise |
| `ink` | [candidates/ink.svg](candidates/ink.svg) | *The Shu River*, 13th century | From detailed pictures |
| `gold` | [candidates/gold.svg](candidates/gold.svg) | Sutras in gold and silver on indigo. Dated 12th century examples found so far are Japanese | From a Ming album in the Freer Gallery (F1917.132) with the same technique |
| `stone` | [candidates/stone.svg](candidates/stone.svg) | Rubbings of the stone maps of 1136, *Hua yi tu* and *Yu ji tu*. Not a scroll | From descriptions. The squares are about 100 li (56 km), as on the *Yu ji tu* |

Names, symbols and label positions are lists near the middle of the script (`PLACES`, `ROADS`, `PEOPLES`, `STATES`, `WATERS`, `RANGES`). Names and symbols that may move look for the spot with the lowest cost (`BUSY` and `settle` in the script), so that they keep off walls, water, roads, borders and each other. Where a name must cross a river or a road, the line breaks under it. The script prints what still touches.

Small lakes that the key, a tower or the frame would half cover are left out.

## Credits

Natural Earth is in the public domain. The elevation data needs the credits listed at <https://github.com/tilezen/joerd/blob/master/docs/attribution.md>. The EB Garamond, Marcellus, Alegreya and LXGW WenKai TC fonts are under the SIL Open Font License. The two scholarly maps were only measured, not copied.

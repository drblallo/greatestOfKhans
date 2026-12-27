# Map: the steppe and the Jin Empire about 1200

![Map](steppe-and-jin.jpg)

This is a reference map, not the game board. The battles run from Temüjin's early wars to 1211.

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

## Changes from the modern land

- **Lower Yellow River**: today's course dates from 1855, so it is removed. In 1194 the river broke its banks at Yangwu and ran east past Fengqiu (History of Jin). Its lower course then lay south of this map.
- **Qing River**: the modern Yellow River's last stretch lies roughly in the old bed of the North Qing River, which the History of Jin calls the former course of the Ji. It is drawn under that name.
- **Yellow River delta**: grew after 1855, so it is cut back. The older shore is approximate. The coast near Tianjin also lay further inland, but the map does not show that.
- **Yellow River bend**: both the northern and the southern channel are drawn. The northern one was then the main one, from general knowledge.
- **Modern lakes**: reservoirs are removed, and so are Songhua Lake (a reservoir) and Ulansuhai Lake (formed in the 1800s, from general knowledge).

## Files

- `make_map.py` draws the map. It says how to run it.
- `places.csv`, `peoples.csv`: names and positions. Edit them to change the map.
- `lines.json`: walls (`inner`, `outer`, `north`) and borders (`jin_ne`, `xia`), as longitude and latitude.

## Credits

Natural Earth is in the public domain. The elevation data needs the credits listed at <https://github.com/tilezen/joerd/blob/master/docs/attribution.md>. The EB Garamond font is under the SIL Open Font License. The two scholarly maps were only measured, not copied.

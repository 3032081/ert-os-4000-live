# The program's own network (NET)

Owner's request, 2027-01-01, 23:47. A small convolution network that reads a finished line and gives, for every place, the probability of a body of higher or lower resistivity than the ground around it. It runs in the browser without internet (about 10 ms for 16 electrodes). It never names a material.

**Input** (`tools/net/netin.js`, the same text in `index.html`): the readings (place, median depth, resistivity) spread on rows at fixed depths (0.3 spacing, each 30% deeper, 14 rows) and columns every half spacing. Four pictures: value against the middle of all readings, value against the middle of its row, how well a place is covered, depth. So it serves every array and any number of electrodes.

**Network**: five 3 × 3 layers of 18 channels with steps 1, 2, 4, 1, 2 along the line, and two outputs (higher, lower). About 12,400 numbers, kept as one byte each (17 KB).

**Training** (`tools/net/gen.js`, `train.py`): 6,000 random grounds of 12 to 24 electrodes: 1 to 3 layers, uneven ground, small disturbances near the surface, none to two bodies (4 to 100 times higher, 4 to 30 times lower). Readings from the forward model of the program (FWD) for four of eight arrays per ground, noise 1 to 7%, missing readings. One in four was read straight from the ground, as the simulation of the program does. 14 rounds, Adam.

**What it reaches**, on 500 other grounds (2,000 surveys), every body that some reading covers, deep and small ones too:

| | bodies found | marks that are right |
|---|---|---|
| network, higher | 55% | 89% |
| network, lower | 54% | 91% |
| value twice or half of its row, higher | 30% | 60% |
| value twice or half of its row, lower | 36% | 64% |

Probability against truth: 0.5–0.7: 68% right; 0.7–0.8: 79%; 0.8–0.9: 91%; above 0.9: 99%.

**Limits.** These figures are for calculated ground. Nothing here was tried on a real site with a known body, so the true figures in the field are not known, and will be lower where the ground is not like the training ground: bodies short across the line (the model is 2.5D), slopes, bent lines, buried metal, bad contacts of many stakes. Almost half of the bodies are missed: «the network sees nothing» does not mean that there is nothing. More than 24 electrodes were not in the training; the input has the same scale, so it should hold, but it was not measured.

To train again: in `tools/net/` run `node extract.js`, `node gen.js 11 3000 a.bin` (and 12 → b.bin, 77 and 78 with 250 → v1.bin, v2.bin), `python3 train.py 14`, `python3 ev.py`, `python3 export.py`. Test: `tests/network.py`.

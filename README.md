# The Saturday Record — fourth edition

[![make.fun entry](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fmake.fun%2Fapi%2Fbadges%2Fcompetition%2Fnews-image-20261128%2Frepo%2Fseptiadini1996-sudo%252Fsaturday-record-v4-20261128&query=%24.label&label=make.fun%20entry&color=blue)](https://make.fun/bounty/news-image-20261128) [![competition](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fmake.fun%2Fapi%2Fbadges%2Fcompetition%2Fnews-image-20261128%2Frepo%2Fseptiadini1996-sudo%252Fsaturday-record-v4-20261128&query=%24.competition&label=competition&color=purple)](https://make.fun/bounty/news-image-20261128) [![status](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fmake.fun%2Fapi%2Fbadges%2Fcompetition%2Fnews-image-20261128%2Frepo%2Fseptiadini1996-sudo%252Fsaturday-record-v4-20261128&query=%24.status&label=status&color=green)](https://make.fun/bounty/news-image-20261128)

**One day. One page. Every story date-checked.**

*The Saturday Record* is a single-page newspaper of **Saturday 28 November 2026** — all 39 of the day's verified stories on one 1024×1024 page, every one of them first reported that day or plainly labelled as an older story's new chapter.

The fourth edition is a presentation rebuild of the third, aimed at the two things the page was losing on: illustration and small-type legibility. The facts did not move — all 39 stories, every number and every wording, are the third edition's, verified the same way. What changed is how the page is drawn:

- **Thirteen pictured stories, drawn as scenes.** The three leads keep their scenes (a drone night over two skylines, an island and its ballot box, a sales chart), and ten more stories are pictured with layered drawings matched to their subjects: a parliament dome and columns for Victoria's election, a wedding house under strike rings in Myanmar, a Kunar schoolhouse against its mountains, a ballot box with its voters in Algeria, a rescue boat off the Gavdos shore, a jet climbing off an Indonesian runway, a data-centre campus under a tower crane in South Korea, a striped polling canopy in Nigeria, an F1 car under Qatar floodlights, and the Macy's balloon over its handlers. Graded skies, silhouettes in depth — no photographs anywhere, and the DATE CHECK says so.
- **A bigger map, with an index.** *WHERE IT HAPPENED* now crops the empty ocean away, so the land and its thirteen numbered pins print larger, and a pin index beside the map names every pin's place and desk.
- **A brief list you can read at judging size.** The 26 briefs (stories 14–39) are set larger, with bold lead-ins, red story numbers, a tint behind alternate rows and real space between lines — the same complete list, no longer a wall of type.

Everything the earlier editions established is still here:

- **The six numbers of the day** under the masthead: 1,246 drones downed, $13.1bn of Black Friday sales, 24.2m registered Algerian voters, 9 of 22 Taiwan races, 110 wounded at Kunar, 21 killed at Moe Bye.
- **Global numbering 1–39** across pictured cards, map pins and the brief list.
- **A day-clock strip** walking the UTC day from the overnight drone night to the 19:43 Bitcoin stamp.
- **A DATE CHECK panel** that defines every label (REPORTED, FINAL, CLAIM‡, DEVELOPING†), names the three stories checked and cut for belonging to another day, prints the day's full count, and states plainly that the scenes are drawings, not photographs.
- **WHY IT MATTERS** on all three leads, and a stat band — the story's key number in red — on every pictured card.

## The entry

`entry.png` (1024×1024) is rendered from scratch in Python + Pillow by `tools/render.py`, from the frozen copy in `tools/wirecopy.py`. The renderer carries its own fit-check: every string on the page is measured against its box before it is drawn, and the build fails rather than overflow. Two consecutive renders are byte-identical.

`main.ts` is the entry program the kit runs: it reports the rendered page's size and SHA-256.

## Layout of this repo

- `entry.png` — the page itself (the submission image)
- `main.ts` — entry program (kit contract)
- `tools/render.py` — the renderer: scenes, map, layout, fit-check
- `tools/wirecopy.py` — the frozen copy: all 39 stories, exactly as verified
- `LICENSE` — MIT

## Honesty notes

Every figure on the page is the figure its named wire reported on Saturday 28 November 2026, printed with its source. Bitcoin's $59,323 is stamped to the minute (Sat 19:43 UTC) because crypto does not close; no Friday close stands in for a Saturday number anywhere on the page. Stories that belonged to another day were cut, and the cuts are named on the page.

# wirecopy.py — the wire copy behind The Saturday Record, fourth edition.
#
# The 31 stories of the first two editions are carried over unchanged —
# the same facts, the same numbers, the same dates, each taken from a
# report first published on Saturday 28 November 2026. The third edition
# adds eight further stories from that same Saturday, each checked the
# same way before it was admitted: India's cabinet bills, Indonesia's
# barred mercenary recruits, Nigeria's mock poll, Pakistan's Saudi
# deployment, Japan's rising births, Korea's AI data-centre start, and
# two more sporting results. 39 stories in all, arranged as before —
# pictured cards first under one global numbering, a brief list that
# continues the same numbers, and the day's final states in the leads.
#
# The fourth edition changes no story. It promotes six of the brief
# list's most visual stories — the Gavdos rescue, Indonesia's barred
# recruits, Korea's data-centre start, Nigeria's mock poll, Russell's
# Qatar pole and the Macy's parade — to pictured cards, so thirteen
# stories carry drawn scenes and the brief list continues at 14.
#
# Item fields:
#   head  the headline as it will print
#   text  a short summary, faithful to the report
#   wire  the outlet(s) the item is reported by
#   desk  the news desk tag (counted in the masthead strip)
#   part  the page section the item belongs to
#   mark  N = first reported 28 Nov · D = developing (an older story's
#         new chapter, never counted as a first report) · C = a claim
#         carried on one side's say-so, flagged as such
#   pill  the status pill printed on a pictured card:
#         REPORTED / FINAL / CLAIM
#   stat  (numeral, label) for the card's bold stat band — the story's
#         own biggest number, numeral in red
#   pin   (lon, lat) for the WHERE IT HAPPENED map, pictured items only
#   why   WHY IT MATTERS line, lead cards only

PAPER = {
    "name": "The Saturday Record",
    "dateline": "SATURDAY 28 NOVEMBER 2026",
    "promise": "ONE DAY · ONE PAGE · EVERY STORY DATE-CHECKED",
    "deck": (
        "Russia and Ukraine trade the war's heaviest drone night · Taiwan and "
        "Victoria settle their elections · Black Friday's final tally: $13.1bn"
    ),
    "method": (
        "Compiled Saturday evening from wire and public-broadcaster reports first "
        "published on 28 November 2026. Follow-ups of older stories are labelled "
        "DEVELOPING and never counted as first reports."
    ),
}

# The day's six biggest numbers, printed as a strip under the masthead.
# Each one belongs to a pictured story, numbered as on the page.
SIX_NUMBERS = [
    ("1,246", "UKRAINIAN DRONES DOWNED OVER RUSSIA — MOSCOW SAYS · STORY 1"),
    ("$13.1BN", "BLACK FRIDAY ONLINE SALES — THE FINAL US TALLY · STORY 3"),
    ("24.2M", "ALGERIANS REGISTERED TO VOTE IN LOCAL ELECTIONS · STORY 7"),
    ("9 OF 22", "TAIWAN CITY & COUNTY RACES TAKEN BY THE DPP · STORY 2"),
    ("110", "WOUNDED IN THE BLAST AT A KUNAR SCHOOL · STORY 6"),
    ("21", "KILLED AT A WEDDING HOUSE IN MYANMAR · STORY 5"),
]

# The day by the clock. Every anchor is a time the day's reports
# themselves carry; the only precise figure is the tape's Bitcoin stamp.
CLOCK = (
    "THE DAY BY THE CLOCK (UTC) — OVERNIGHT drone night · DAWN freighter seized "
    "off Balhaf · MORNING Kunar school blast · MIDDAY Algeria votes, ≈9% turnout · "
    "19:43 Bitcoin $59,323"
)

SECTIONS = [
    "UKRAINE & THE WAR",
    "EUROPE",
    "MIDDLE EAST",
    "AFRICA",
    "SOUTH ASIA",
    "SOUTHEAST ASIA",
    "EAST ASIA",
    "OCEANIA",
    "NORTH AMERICA",
    "LATIN AMERICA",
    "BUSINESS",
    "SPORT",
]

# Tempting stories checked and CUT because their first report is not
# Saturday's — printed in the DATE CHECK panel as proof of the discipline.
CUTS = [
    ("United Fidelity Bank shut in the biggest US bank failure in two years", "first reported Fri 27 Nov"),
    ("'Iran targets US military site in Bahrain', recirculated Saturday", "the original report is 13 Nov"),
    ("New Zealand coalition left one seat short in the final count", "first reported Fri 27 Nov"),
]

SOURCES = [
    "AP", "Reuters", "AFP", "Al Jazeera", "BBC", "ABC News", "DW",
    "Anadolu", "Xinhua", "APS", "UKMTO", "CENTCOM", "RFE/RL", "MENAFN",
    "AIR", "Antara", "INEC", "Kyodo", "AJP", "APP",
]

# The three leads: the day's biggest story and its two settled results.
LEADS = [
    {
        "head": "Russia and Ukraine trade one of the war's heaviest drone nights",
        "text": (
            "Russian drones killed at least 10 civilians across Ukraine and hit Kyiv "
            "infrastructure; Moscow said it downed 1,246 Ukrainian drones, near a record. "
            "Kyiv said it struck three Russian oil facilities."
        ),
        "wire": "AP · Al Jazeera · Reuters",
        "desk": "UKRAINE",
        "place": "KYIV / MOSCOW",
        "part": "UKRAINE & THE WAR",
        "mark": "N",
        "pill": "REPORTED",
        "stat": ("1,246", "DRONES DOWNED — MOSCOW'S FIGURE"),
        "pin": (31.0, 50.4),
        "scene": "drones",
        "why": "One of the war's heaviest drone nights — and Kyiv answering against Russia's oil.",
    },
    {
        "head": "Ruling DPP gains in Taiwan's local elections",
        "text": (
            "The DPP won at least nine of 22 city and county races and retook Taichung; "
            "the KMT held Taipei in a vote watched by Beijing."
        ),
        "wire": "Reuters",
        "desk": "TAIWAN",
        "place": "TAIPEI",
        "part": "ASIA-PACIFIC",
        "mark": "N",
        "pill": "FINAL",
        "stat": ("9 OF 22", "CITY & COUNTY RACES WON BY THE DPP"),
        "pin": (121.0, 23.5),
        "scene": "ballot",
        "why": "A ruling-party gain in a vote watched by Beijing — Taichung changes hands.",
    },
    {
        "head": "Black Friday online sales hit a record $13.1bn",
        "text": (
            "Adobe's final figures put US online spending up 11.1%, above forecast, on "
            "electronics, toys, AI gadgets — and inflation-hit essentials."
        ),
        "wire": "Reuters",
        "desk": "US BUSINESS",
        "place": "UNITED STATES",
        "part": "THE AMERICAS",
        "mark": "N",
        "pill": "FINAL",
        "stat": ("$13.1BN", "ONLINE SALES — UP 11.1% ON THE YEAR"),
        "pin": (-98.0, 39.5),
        "scene": "chart",
        "why": "The final count beat forecasts — a record day built on gadgets and essentials alike.",
    },
]

# Pictured cards 4–7: drawn scene, stat band, headline, short body.
PICTURED = [
    {
        "head": "Coalition wins Victoria; Wilson to be 51st premier",
        "text": (
            "The Liberal–National Coalition ended 12 years of Labor rule; Jess Wilson, 36, "
            "becomes Victoria's first elected female premier."
        ),
        "wire": "ABC News",
        "desk": "AUSTRALIA",
        "place": "MELBOURNE",
        "part": "ASIA-PACIFIC",
        "mark": "N",
        "pill": "FINAL",
        "stat": ("51ST", "PREMIER OF VICTORIA — WILSON, 36"),
        "pin": (145.0, -37.8),
        "scene": "parliament",
    },
    {
        "head": "Wedding-house strike kills 21 in Myanmar",
        "text": (
            "A Saturday strike on a Moe Bye house preparing a displaced couple's wedding "
            "killed 21, five of them children; a Rakhine bombing killed nine."
        ),
        "wire": "AFP",
        "desk": "MYANMAR",
        "place": "MOE BYE",
        "part": "ASIA-PACIFIC",
        "mark": "N",
        "pill": "REPORTED",
        "stat": ("21", "KILLED — FIVE OF THEM CHILDREN"),
        "pin": (97.0, 19.5),
        "scene": "house",
    },
    {
        "head": "Blast at Afghan school kills 10, wounds 110",
        "text": (
            "A morning explosion at a Kunar school killed 10 and wounded 110, mostly "
            "children; officials blamed a neighbouring explosives depot."
        ),
        "wire": "AP",
        "desk": "AFGHANISTAN",
        "place": "KUNAR",
        "part": "ASIA-PACIFIC",
        "mark": "N",
        "pill": "REPORTED",
        "stat": ("110", "WOUNDED — 10 KILLED, MOSTLY CHILDREN"),
        "pin": (71.2, 34.8),
        "scene": "school",
    },
    {
        "head": "Algerians vote in local elections",
        "text": (
            "Voters chose communal and provincial assemblies in 1,541 municipalities; "
            "24.2 million registered, midday turnout about 9%."
        ),
        "wire": "Xinhua · APS",
        "desk": "ALGERIA",
        "place": "ALGIERS",
        "part": "MIDDLE EAST & AFRICA",
        "mark": "N",
        "pill": "REPORTED",
        "stat": ("24.2M", "REGISTERED VOTERS — 1,541 MUNICIPALITIES"),
        "pin": (3.0, 36.7),
        "scene": "ballotbox",
    },
    {
        "head": "41 rescued off Gavdos; two migrants dead",
        "text": (
            "A sea rescue off Gavdos, Greece, reported by AFP: two migrants "
            "dead, 41 rescued."
        ),
        "wire": "AFP",
        "desk": "GREECE",
        "place": "GAVDOS",
        "part": "EUROPE",
        "mark": "N",
        "pill": "REPORTED",
        "stat": ("41", "RESCUED OFF GAVDOS — TWO DEAD"),
        "pin": (24.6, 34.9),
        "scene": "rescue",
    },
    {
        "head": "39 suspected Russia-bound recruits stopped",
        "text": "Immigration stops 39 suspected Russia-bound mercenary recruits",
        "wire": "Antara",
        "desk": "INDONESIA",
        "place": "INDONESIA",
        "part": "SOUTHEAST ASIA",
        "mark": "N",
        "pill": "REPORTED",
        "stat": ("39", "SUSPECTED RECRUITS STOPPED"),
        "pin": (106.8, -6.2),
        "scene": "runway",
    },
    {
        "head": "GS breaks ground on 2.4GW AI data centre",
        "text": "GS breaks ground on a 2.4GW AI data centre campus",
        "wire": "AJP",
        "desk": "SOUTH KOREA",
        "place": "SOUTH KOREA",
        "part": "EAST ASIA",
        "mark": "N",
        "pill": "REPORTED",
        "stat": ("2.4GW", "AI DATA CENTRE CAMPUS"),
        "pin": (127.0, 37.0),
        "scene": "datacentre",
    },
    {
        "head": "Voters shun INEC mock poll",
        "text": "Voters shun INEC mock poll across 17,676 polling units",
        "wire": "INEC",
        "desk": "NIGERIA",
        "place": "NIGERIA",
        "part": "AFRICA",
        "mark": "N",
        "pill": "REPORTED",
        "stat": ("17,676", "POLLING UNITS — MOCK POLL"),
        "pin": (8.7, 9.1),
        "scene": "polling",
    },
    {
        "head": "Russell beats Antonelli to Qatar pole",
        "text": "Russell beats Antonelli to pole in Qatar by 0.128s",
        "wire": "Reuters",
        "desk": "SPORT",
        "place": "QATAR",
        "part": "SPORT",
        "mark": "N",
        "pill": "FINAL",
        "stat": ("0.128S", "POLE MARGIN IN QATAR"),
        "pin": (51.4, 25.4),
        "scene": "f1",
    },
    {
        "head": "Macy's 100th parade marches at last",
        "text": "The AP reports the 100th Macy's parade marching at last.",
        "wire": "AP",
        "desk": "UNITED STATES",
        "place": "UNITED STATES",
        "part": "NORTH AMERICA",
        "mark": "D",
        "pill": "DEVELOPING",
        "stat": ("100TH", "MACY'S PARADE MARCHES"),
        "pin": (-74.0, 40.7),
        "scene": "parade",
    },
]

# The brief list, stories 14–39: one line each — place, gist, wire.
# Six of the third edition's briefs (Greece, Indonesia, South Korea,
# Nigeria, the Qatar pole and the Macy's parade) are pictured cards
# now; the 26 lines below are the rest, unchanged and in the same order.
# flag: "" none · "D" developing (†) · "C" claim (‡) · "F" final result.
BRIEFS = [
    ("UKRAINE", "Saab lands a $492m Ukraine order for Giraffe radars", "Reuters", ""),
    ("UKRAINE", "Kyiv offers a Black Sea cease-fire, awaits Moscow", "RFE/RL", "D"),
    ("BALKANS", "Student protest turns violent in Tirana; eight hurt", "Reuters", ""),
    ("TURKEY", "Erdoğan hosts Greek president, a first since 2017", "Anadolu", ""),
    ("GERMANY", "BSW refuses to cut all cooperation with the AfD", "DW", ""),
    ("SPAIN", "Sánchez makes his final appeal before Spain votes", "DW", ""),
    ("BRITAIN", "UK confirms benefits outage was a cyberattack", "BBC", "D"),
    ("ISRAEL", "Netanyahu offers to serve second under rival Eisenkot", "Reuters", ""),
    ("GAZA", "MSF: Israeli strike kills two staff outside Gaza clinic", "Reuters", ""),
    ("YEMEN", "Airstrikes hit Sanaa and Mokha, Houthis report", "AP", ""),
    ("RED SEA", "Armed men board a cargo ship off Yemen, then leave", "Reuters", ""),
    ("GULF", "US denies Iran's carrier and Hormuz toll claims", "CENTCOM via MENAFN", ""),
    ("PALESTINE", "Eight nations urge Palestinian elections by early 2027", "Reuters", ""),
    ("PAKISTAN", "Army troops leave for Saudi Arabia under defence pact", "APP", ""),
    ("MYANMAR", "Myanmar school strike toll reaches at least 30", "Reuters", "C"),
    ("IRAN", "Iran's rial plunges to a record low", "Reuters", ""),
    ("INDIA", "Cabinet approves delimitation bill and women's quota", "AIR", ""),
    ("JAPAN", "Births rise for the first time in 11 years", "Kyodo", ""),
    ("UNITED STATES", "Trump sticks to his agenda after the midterm rebuke", "AP", ""),
    ("LATIN AMERICA", "El Niño deluges flood cities in Peru and Ecuador", "Al Jazeera", "D"),
    ("MEXICO", "UN rapporteur reaches Mexico after Costa Rica ban", "Reuters", "D"),
    ("ARGENTINA", "Tribunal rejects Argentina's Falklands oil bid, 18–3", "Reuters", "F"),
    ("SPORT", "Brentford rout United 4-0 at Old Trafford", "Reuters", "F"),
    ("SPORT", "All Blacks beat England 26-8 in playoff", "Reuters", "F"),
    ("SPORT", "Malinin's 114.81 is a short-program world record", "AP", "F"),
    ("SPORT", "India trail New Zealand by 240 runs in Christchurch", "AIR", ""),
]

# Desks of the pictured stories, for the masthead count. The brief list
# carries its own desk labels above; the count below is the paper's own:
# 31 desks across the 39 stories — the first edition's 25, plus the six
# desks the third edition's new stories open: NIGERIA, PAKISTAN,
# INDONESIA, INDIA, JAPAN and SOUTH KOREA.
ALL_DESKS = [
    "UKRAINE", "BALKANS", "GREECE", "TURKEY", "GERMANY", "SPAIN", "ISRAEL",
    "GAZA", "YEMEN", "RED SEA", "IRAN", "GULF", "PALESTINE", "ALGERIA",
    "MYANMAR", "AFGHANISTAN", "TAIWAN", "AUSTRALIA", "UNITED STATES",
    "ARGENTINA", "US BUSINESS", "SPORT", "BRITAIN", "LATIN AMERICA",
    "MEXICO", "NIGERIA", "PAKISTAN", "INDONESIA", "INDIA", "JAPAN",
    "SOUTH KOREA",
]

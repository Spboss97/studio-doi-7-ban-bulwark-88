function reborn(m, now) {
  return Number.isFinite(m.deadAt) && m.deadAt >= 0 && !m.boss && m.hp <= 0 && Number.isFinite(now) && now - m.deadAt >= 300000;
}
function phase(hp, max, chapter) {
    if (hp <= 0 || max <= 0) return 0;
    if (chapter >= 6 && hp * 100 <= max * 25) return 3;
    if (hp * 100 <= max * 55) return 2;
    return 1;
}
const LEGACY={
 "G05": {
  "witness": [
   "smith",
   "widow",
   "page"
  ],
  "proof": [
   "wax",
   "ledger",
   "scar"
  ],
  "liar": [
   "abbot",
   "regent",
   "queen"
  ]
 },
 "S04": {
  "boatman": [
   "blind",
   "child",
   "monk"
  ],
  "toll": [
   "name",
   "shadow",
   "voice"
  ],
  "sign": [
   "reflection",
   "footprints",
   "breath"
  ]
 },
 "S06": {
  "cloak": [
   "red",
   "gold",
   "ivory"
  ],
  "weapon": [
   "sword",
   "spear",
   "axe"
  ],
  "aura": [
   "aqua",
   "amber",
   "violet"
  ]
 },
 "S01": {
  "hp": [
   "26",
   "29",
   "32"
  ],
  "step": [
   "1.8",
   "2.0",
   "2.2"
  ],
  "hit": [
   "5",
   "6",
   "7"
  ],
  "boss": [
   "280",
   "310",
   "340"
  ]
 },
 "G06": {
  "palette": [
   "midnight",
   "storm",
   "pine"
  ],
  "crest": [
   "bell",
   "stag",
   "chalice"
  ],
  "light": [
   "eclipse",
   "crescent",
   "dawn"
  ]
 },
 "S05": {
  "free": [
   "birds",
   "boats",
   "dawn"
  ],
  "keep": [
   "crown",
   "snow",
   "silence"
  ],
  "third": [
   "duet",
   "garden",
   "cradle"
  ]
 },
 "S02": {
  "two": [
   "ring",
   "fan"
  ],
  "four": [
   "drain",
   "mend"
  ],
  "six": [
   "fan",
   "cross"
  ],
  "eight": [
   "cross",
   "ring"
  ],
  "ten": [
   "nova",
   "spiral"
  ]
 },
 "G01": {
  "hp": [
   "120",
   "130",
   "140"
  ],
  "hit": [
   "14",
   "15",
   "16"
  ],
  "wave": [
   "3800",
   "4200",
   "4600"
  ],
  "flask": [
   "36",
   "42",
   "48"
  ]
 },
 "G04": {
  "keepsake": [
   "key",
   "comb",
   "thimble"
  ],
  "clue": [
   "initial",
   "tooth",
   "notch"
  ],
  "place": [
   "well",
   "orchard",
   "chapel"
  ]
 },
 "G02": {
  "hound": [
   "leap",
   "rush"
  ],
  "warden": [
   "shield",
   "charge"
  ],
  "archer": [
   "kite",
   "double"
  ],
  "ghost": [
   "blink",
   "drain"
  ],
  "druid": [
   "mend",
   "curse"
  ]
 }
};

# The earlier completion notes

### Unit stats spreadsheet for the owner - DONE

Project `Tiberium_Noon` (not a git repository, so no commit). Held and wrote only:
`_Balance\build_unit_stats.py` (new, reusable; `python build_unit_stats.py [out.xlsx]`, needs openpyxl, installed),
`_Balance\Unit_Stats.xlsx`, and the copy `C:\Users\Vinicius Facure\Desktop\Unit Stats.xlsx` (byte-identical). No mod
files touched; a temporary `_Balance\_load.py` helper was created and deleted.

Result: workbook with Units (199 rows: 95 native, 104 imported; GDI/Nod only, no Scrin units are produced in the data;
8 weapon slots; 127 columns: cost, time, health, speed, vision, armor, producer, 10+ damage-type % columns, side/rear scalars,
W1..W8 each template/damage type/damage per shot/splash/min+max range/reload ms/clip/DPS/anti-air bonus/hits air/hits ground),
Weapons (1,126 rows, one per unit x slot x variant x nugget, with condition, scalars text), Armors (75 templates, units using
each), Upgrades (60 upgrades, cost/time/producer/units/effect), Legend (sources, DPS formula, gaps). Arial, frozen headers,
autofilter, widths set.

Spot-check against `r2-lane-*.md` (DPS here is raw, before armor and target scalars): native Mammoth 375 + 2 x 73.6 rocket
pods x 75% vehicle armor = 485 (lane 485, match); native Predator 81.6 + 173.9 = 255 raw, x 75% on missiles = 235 (lane 233,
match within the pre-attack delay the script ignores); native Hammerhead 300 (matrix: 10 x 8 per 0.27 s, match); native Orca 129
and native Flame Tank 750 per flamer slot (stream nuggets: tick rate unknown, flagged); imported Flame Tank MK.II 470.6 per
slot x 2 slots = 941 against the lane's 1,000 (6% apart, unexplained, lane formula not re-derived); imported Montauk six
small lasers 6 x 166.7 = 1,000 against the lane's 1,138 (laser tick rate unknown, flagged); armor percentages for Montauk
(28/20/30), Mastodon, Hammerhead, Orca match matrix.md.

Known gaps (in the Legend): Tech prerequisites column is blank for every unit (stock Tiberium Wars construct commands and
prerequisites are not in the recovered data; producer buildings use the command-name convention where the command is
missing); laser/stream/sweep nuggets have no tick rate so their DPS is blank or understated; DamageContainedNugget (garrison
damage) is excluded; fully-upgraded values are not computed (upgrade effects are listed on Upgrades, weapon-set variants as
conditioned rows on Weapons); display names are the DisplayName key, as the string table is not in the data. Live in-game
check of any number is the owner's.

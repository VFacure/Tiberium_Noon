# The AI crawler-dispatch button is hidden from human players (2026-11-17)

Follow-up to `NOD_DUPLICATE_POWERPLANT.md`. Builds: TW `compile-112-063`, KW `compile-ai-071`. Nothing was played; the live checks at the end are the owner's.

## What the owner saw, and why an earlier change did not fix it

The owner tested earlier work and still saw an extra power plant icon as the **last** button of both the Nod **and** the GDI Construction Yard / MCV, in TW and KW. That button is `Command_FR_OpeningCrawlerGDI/NOD`: it builds `FR_OpeningCrawlerDispatchGDI/NOD`, a power plant clone whose `FR_OCL_SelectInitialCrawler*` spawns one random deployed crawler. The AI's 32 opening plans (`SkirmishOpeningMove`, 16 GDI and 16 Nod) order it at 0 s, once per game.

An earlier change moved the Nod command to the last slot on the assumption that the GDI command, already last, was not shown. That assumption was wrong: the last slot is shown, for both factions. A slot position can never hide a command; the yard menu draws every command in its command set. I should have checked that assumption against the owner's screen instead of inferring it, and I own that.

## The mechanism chosen: the human yards no longer have the command; AI yards get it from an AI-only upgrade

r13 (`r13-opening-button.md`) concluded that no AI-only signal exists at 0 s. There is one: the engine grants it.

**Evidence (engine code).** Both executables hard-code eight upgrade names, `Upgrade_{Easy,Medium,Hard,Brutal}AI{SinglePlayer,MultiPlayer}`:

| | TW `cnc3game.dat` 1.9 | KW `cnc3ep1.dat` 1.2 |
|---|---|---|
| Strings | `0xA4F034`..`0xA4F100` | `0xA34ED8`..`0xA34FA4` |
| Grant routine | `0x569708` (player, object, flag) | `0x5703C1`, same shape |

The routine runs only if the object's owner has an AI controller (`[player+0x34]`) whose enable byte is set (`+0x1D6` TW, `+0x1E6` KW). It picks the difficulty (the player's AI difficulty in multiplayer/skirmish, the game difficulty in single player), looks the template up by name and gives it to the object. It is called from `0x6A0239`, which the object-creation pass (`0x71A4EC`, which registers the object and then runs every module's on-create hook) calls whenever a global flag is set; that flag is set to 1 in the game-logic constructor (`0x5F9656`) and on reset (`0x60356D`). So every object an AI player creates carries its difficulty upgrade from its first frame, and a human player's objects never do. The stock data never grants these upgrades itself.

KW already relies on this: its `FR_AIController*` objects deploy the AI crawler on `Upgrade_Easy/Medium/HardAI*` (`kw-generated/CrawlerAI.xml`).

**Gap found and closed.** The stock data declares only the Easy, Medium and Hard templates (`static_9.manifest` in TW, `Upgrade.xml` in KW). The engine looks the Brutal names up and finds nothing, so a Brutal AI got no upgrade at all. This change declares `Upgrade_BrutalAISinglePlayer` and `Upgrade_BrutalAIMultiPlayer` (same attributes as the stock three: `OBJECT`, no cost, `DO_NOT_TRANSFER`). Nothing else reads them.

**The change** (`author_aihide_063.py` TW, `author_aihide_071.py` KW; the same four yards in both):

1. `GDIConstructionYardCommandSet`, `NODConstructionYardCommandSet` and their `PVEGameMode` twins lose `Command_FR_OpeningCrawlerGDI/NOD`. It was the last entry, so no other button moves: the grid is exactly what it would be if the command had never existed.
2. Four new sets `FR_AI_<set>` hold the previous lists unchanged, dispatch last.
3. Each of the four yard objects gets one module, `CommandSetUpgrade ModuleTag_FR_AIDispatchCommandSet` → its `FR_AI_` set, triggered by any of the eight AI-difficulty upgrades, and, as a safety net, by the AI-only `Upgrade_FR_AIChoiceOffensive/Defensive/Support` that the AI controller grants about 3 s in. It has `ConflictsWith Upgrade_FSC_FreeCrawlerChosen`, so a yard built after the free crawler was taken still switches to the Consumed menu exactly as before.

Why this one: it is option (a) of the item (a command-set swap), the cleanest, because the human never has the command at all. Option (b) does not exist: no command option or prerequisite hides a button (a prerequisite only greys it). Option (c), the owner's "lock on free-crawler choice", is already in place (`ModuleTag_FSC_RemoveConsumedButtons`). It was why the button vanished once a free crawler was picked, but it cannot hide the button before the pick.

What the AI keeps: the dispatch command, `FR_OpeningCrawlerDispatchGDI/NOD`, the OCL, all 32 opening plans and the Consumed sets are byte-identical to the previous build. The AI's yard shows the same 31/30-entry menu it had, now under a new set name.

## Evidence (TW `compile-112-063`)

| | |
|---|---|
| Method | incremental merge into the deployed 062 stream: new compile vs control compile of git HEAD, no drift (`build_aihide_063.py`, `package_aihide_063.py`) |
| Changed vs 062 | the four yard sets and the four yard objects; added the four `FR_AI_` sets and the two Brutal templates; 26,283 of 26,297 assets byte-identical |
| Validator | `verify_aihide_063.py`: 53 checks, all pass (`reports/revision-112-r15-aihide-validation.json`), including `verify_gameplay.py` and the new check: only the four `FR_AI_` sets hold a dispatch command, every opening plan is unchanged, and each plan's dispatch object is built by a command in an `FR_AI_` set |
| File | `Tiberium_Noon.big` 2,044,612,417 bytes, SHA-256 `85bbc721f3ceb55d5a90edd768f3118ef729956cced65f4d3922ede310bd06be` |
| Deployed | Documents and project root, hashes equal, game closed |
| Rollback | `_Build/ai-candidates/compile-112-062.big` (`b919191f...c83d`), copied over the installed BIG with the game closed |

The KW evidence is in `KW/docs/DISPATCH_BUTTON_HIDE.md`.

Campaign maps: no TW mission carries its own copy of a yard command set. One mission, Nod 5-4 (Operation Stiletto), carries a map-local copy of `GDIConstructionYardPVEGameMode`. That is the enemy campaign AI's yard, which never uses the dispatch (campaign AI is blocked from it by `Upgrade_FR_CampaignAIBlocked`), so nothing there changes for anyone.

## What the owner should test

1. A skirmish as GDI, then as Nod, and a campaign/PVE yard: open the MCV / Construction Yard. There is no extra power plant icon at the end of the list, and every other button is where it was.
2. The same skirmishes with a GDI AI and a Nod AI, Brutal included: each AI still builds its first power plant and gets one random deployed crawler beside it at the start.
3. Scrin yards and the post-free-crawler menu: unchanged.

## Honest limits

- The human/AI split is proven from the engine code, not seen running. I could not read the meaning of the enable byte at `+0x1D6` directly: it is only zeroed and copied in the code I traced. The difficulty choice is read from the player's AI setting, and stock data never grants these upgrades, so humans should never get them. If a human ever did, the only effect is that their yard looks like 062 (the button comes back). The AI is not hurt either way.
- If the engine did not give an AI its difficulty upgrade, the safety net switches its yard about 3 s in. The AI's 0 s opening order would then wait for the command. Whether the opening planner retries a `Build=` it could not place is undocumented, so test 2 above is the one that matters.

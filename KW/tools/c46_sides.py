"""C-46: the nine sides and their themed uplink (docs/SUBFACTION_UPGRADES.md). One place to change a side's unit list:
to change a side's list: edit it here, then restore the source files `reports/c46-authoring.json` lists (`git checkout`) and rerun `python tools/author_c46.py --write`.

Each side gets ONE upgrade, researchable on every crawler of its family (the Scrin family has no crawlers: its research
structure is the Signal Transmitter), cost $0, research time 1 s, and the upgrade gives +10 % rate of fire and +10 % health
(`RATE_OF_FIRE 110%`, `HEALTH_MULT 110%`, the multiplicative convention of the data) to that side's `units`.
`marker` is the player upgrade every player of that side starts with (PlayerTemplate InitialUpgrades); a subfaction
player also carries its family's marker, so the main side of a family is "the family marker and none of the subfaction
markers" (`conflicts`)."""

# id -> definition. 'units' are the single-model objects that hold health and weapons (a squad's members, not the squad);
# promotion variants (X_Veteran, X_Elite, X_Heroic) are found by the tool.
SIDES = {
    'GDI': dict(family='GDI', marker=None, conflicts=['Upgrade_SteelTalonsFaction', 'Upgrade_ZOCOMFaction'],
                title='Aerial Doctrine Uplink', text_units='all aircraft', placeholder=False, host_icon='FSC_Portrait_GDIDefensiveCrawler',
                units=['GDIOrca', 'GDIHammerhead', 'GDIFireHawk', 'FSC_GDIArcus', 'FSC_GDIHammerhead_EP1', 'FSC_GDIHurricane',
                       'FSC_GDIOrca_EP1', 'FSC_GDIPaladin', 'GDIOrcaBattleFortress']),
    'SteelTalons': dict(family='GDI', marker='Upgrade_SteelTalonsFaction', conflicts=[],
                        title='Talon Armour Uplink', text_units='Predator Tanks, Wolverines, Titan Walkers and Falcons', placeholder=False,
                        host_icon='FSC_Portrait_GDIDefensiveCrawler', units=['GDIPredator', 'GDIWolverine', 'GDITitan', 'GDIFalcon']),
    'ZOCOM': dict(family='GDI', marker='Upgrade_ZOCOMFaction', conflicts=[],
                  title='Zone Command Uplink',
                  text_units='Shockwaves, Zone Raiders, Zone Troopers, Zone Enforcers, Zone Defenders, Zone Lancers and Zone Commandos',
                  placeholder=False, host_icon='FSC_Portrait_GDIDefensiveCrawler',
                  units=['FSC_GDIShockwave', 'GDIZoneRaider', 'GDIZoneTrooper', 'FSC_GDIZoneEnforcer', 'GDIZoneDefender', 'FSC_GDIZoneLancer', 'GDICommando']),
    'NOD': dict(family='NOD', marker=None, conflicts=['Upgrade_BlackHandFaction', 'Upgrade_MarkedOfKaneFaction'],
                title='Raider Cell Uplink', text_units='Attack Bikes, Raider Buggies, Scorpion Tanks and Stealth Tank Mk.IIs', placeholder=False,
                host_icon='FSC_Portrait_NODDefensiveCrawler', units=['NODAttackBike', 'NODScorpionBuggy', 'NODRaiderTank', 'FSC_NODStealthTank_EP1']),
    'BlackHand': dict(family='NOD', marker='Upgrade_BlackHandFaction', conflicts=[],
                      title='Black Hand Zeal Uplink',
                      text_units='Militants, Black Hand Squads, Saboteurs, Fanatics, Shadow Squads and Cobra Commandos', placeholder=False,
                      host_icon='FSC_Portrait_NODDefensiveCrawler',
                      units=['NODMilitant', 'NODMilitantRocket', 'NODBlackHand', 'NODSaboteur', 'NODFanatic', 'NODShadow', 'NODCommando']),
    'MarkedOfKane': dict(family='NOD', marker='Upgrade_MarkedOfKaneFaction', conflicts=[],
                         title='Cyborg Ascension Uplink',
                         text_units='all Secret Shrine units, Cyborg Decimators, Cyborg Obliterators, Cyborg Commandos GR7 and Templars', placeholder=False,
                         host_icon='FSC_Portrait_NODDefensiveCrawler',
                         units=['NODCyborgInfantry', 'NODTiberiumTrooper', 'NODPummeler', 'NODReaper', 'NODCyborgCommando', 'NODDecimator',
                                'NODObliterator', 'FSC_NODTemplar', 'FSC_NODCyborgCommando_EP1']),
    # Owner decision 2026-11-22 (C-48): real lists. 'Drone Ship' is the Scrin MCV (AlienMCV, the aircraft that unpacks into the Drone Platform);
    # 'Disintegrators' are the Razor Drones. The Noon roster has ONE Scrin object set shared by all three sides (the Reaper-17 and Traveler-59 stock objects are not in the
    # compile), so the subfaction lists name the shared Alien* objects; the Seeker is in both lists (two modules, each gated by its own marker); the Reaper Tripod is the
    # Annihilator Tripod.
    'Alien': dict(family='Alien', marker=None, conflicts=['Upgrade_Reaper17Faction', 'Upgrade_Traveler59Faction'],
                  title='Scrin Fleet Uplink', text_units='Devastator Warships, Planetary Assault Carriers, Stormriders and Drone Ships', placeholder=False,
                  host_icon='Portrait_AlienSignalTransmitter', units=['AlienDevastatorWarship', 'AlienPlanetaryAssaultCarrier', 'AlienStormrider', 'AlienMCV']),
    'Reaper17': dict(family='Alien', marker='Upgrade_Reaper17Faction', conflicts=[],
                     title='Reaper Harvest Uplink', text_units='Seekers, Gun Walkers, Devourer Tanks, Corrupters, Reaper Tripods and Shard Walkers', placeholder=False,
                     host_icon='Portrait_AlienSignalTransmitter',
                     units=['AlienSeekerTank', 'AlienGunWalker', 'AlienDevourerTank', 'AlienCorrupter', 'AlienAnnihilatorTripod', 'FSC_AlienShardWalker']),
    'Traveler59': dict(family='Alien', marker='Upgrade_Traveler59Faction', conflicts=[],
                       title='Traveler Swarm Uplink', text_units='Buzzers, Disintegrators, Assimilators, Cultists, Mechapedes and Seekers', placeholder=False,
                       host_icon='Portrait_AlienSignalTransmitter',
                       units=['AlienBuzzers', 'AlienRazorDrones', 'AlienAssimilator', 'AlienCultist', 'AlienMechapede', 'AlienSeekerTank']),
}
FAMILIES = {'GDI': ['GDI', 'SteelTalons', 'ZOCOM'], 'NOD': ['NOD', 'BlackHand', 'MarkedOfKane'], 'Alien': ['Alien', 'Reaper17', 'Traveler59']}
# where each family researches: the six deployed crawlers per family (human objects; the AI copies are FR_AI_<id>), and the
# Scrin research structure, which has no crawlers.
HOSTS = {'GDI': ['FSC_GDIDefensiveCrawler_Deployed', 'FSC_GDIOffensiveCrawler_Deployed', 'FSC_GDISupportCrawler_StructureAircraft'],
         'NOD': ['FSC_NODDefensiveCrawler_Deployed', 'FSC_NODOffensiveCrawler_Deployed', 'FSC_NODSupportCrawler_StructureAircraft'],
         'Alien': ['AlienSignalTransmitter']}


def upgrade_id(side): return 'Upgrade_FSC_C46_%s' % side
def command_id(side): return 'Command_FSC_C46_%sUplink' % side
def modifier_id(side): return 'FSC_AttributeModifier_C46_%s' % side
def name_label(side): return 'UpgradeName:FSC_C46_%s' % side
def desc_label(side): return 'UpgradeDesc:FSC_C46_%s' % side
def desc_text(side): return 'Provides faster rate of fire and increased health to %s.' % SIDES[side]['text_units']

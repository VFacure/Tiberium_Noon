"""Render the coverage tables of TECH_COVERAGE_PROPOSAL.md from final_TW.json and final_KW.json."""
import json,re
T=json.load(open('final_TW.json')); K=json.load(open('final_KW.json'))
def nice(s):
    s=re.sub(r'^Upgrade_','',s); s=re.sub(r'^FSC_','',s)
    s=re.sub(r'^(GDI|NOD|Nod|Alien)(?=[A-Z])','',s) if not s.startswith(('GDIArmory','NODTechCenter')) else s
    s=re.sub(r'_EP1$',' (EP1)',s)
    return re.sub(r'(?<=[a-z])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])',' ',s).replace('_',' ').strip()
HOST={'GDIArmory':'Tech Center (Armory)','GDIAdvancedLab':'Advanced Lab','GDICommandPost':'Command Post','GDIMedicalBay':'Medical Bay','GDISpaceCommandUplink':'Space Command Uplink','GDIAirTower':'Airfield/Air Tower','NODTemple':'Temple of Nod','NODTechAssemblyPlant':'Tech Assembly Plant','NODTiberiumLiquidationFacility':'Tiberium Liquidation Facility','NODSecretShrine':'Secret Shrine','NODOperationsCenter':'Operations Center','NODHangar':'Air Tower (Hangar)','NODHandOfNOD':'Hand of Nod','AlienStatisChamber':'Stasis Chamber','AlienReactor':'Reactor','AlienStormObelisk':'Storm Obelisk','AlienControlCenter':'Control Center','AlienSignalTransmitter':'Signal Transmitter','AlienWarpBeacon':'Warp Sphere (Warp Beacon)'}
out=[]
# tech table
out.append('| Faction | Tech (internal id) | Bought at | Cost | Time |\n|---|---|---|---|---|')
for t,v in sorted(T['techs'].items(), key=lambda kv:(T['tech_fac'][kv[0]],kv[0])):
    fac='/'.join(T['tech_fac'][t]); hosts=', '.join('`'+h+'`' for h in v['hosts'] if 'PVE' not in h)
    out.append(f"| {fac} | {nice(t)} (`{t}`) | {hosts} | ${v['cost']} | {v['time']} |")
techtable='\n'.join(out)
def fmt(xs): return ', '.join(nice(x) for x in xs)
def unit_table(fac):
    rows=['| Unit (internal id) | Type | Cost | TW | KW | Techs counted | Cosmetic-only references (not counted) |','|---|---|---|---|---|---|---|']
    for u,r in sorted(T['units'].items(), key=lambda kv:(kv[1]['n'],kv[0])):
        if r['faction']!=fac or u=='AlienRazorbackDummySpawnerObject': continue
        k=K['units'][u]
        counted=fmt(r['counted'])
        extra=[]
        if r['ability']: extra.append('ability: '+fmt(r['ability']))
        if r['own']: extra.append("unit's own purchase: "+fmt(r['own']))
        cell=counted+('; ' if counted and extra else '')+'; '.join(extra)
        cos=fmt(sorted(set(r['cosmetic'])|set(k['cosmetic'])))
        if set(k['cosmetic'])-set(r['cosmetic']): cos+=' (KW only)'
        flag=' **<2**' if r['n']<2 else ''
        typ='/'.join(x.title() for x in r['kindof'] if x!='HUGE_VEHICLE') or '-'
        rows.append(f"| {nice(u)} (`{u}`){flag} | {typ} | ${r['cost']} | {r['n']} | {k['n']} | {cell or '-'} | {cos or '-'} |")
    return '\n'.join(rows)
open('tables.md','w').write('TECHTABLE\n'+techtable+'\n\nGDI\n'+unit_table('GDI')+'\n\nNOD\n'+unit_table('NOD')+'\n\nScrin\n'+unit_table('Scrin')+'\n')
print(sum(1 for r in T['units'].values() if r['n']<2), len(T['units']))

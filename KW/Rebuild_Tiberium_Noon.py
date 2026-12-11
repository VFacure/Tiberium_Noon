"""Rebuild prepared inputs without requiring PowerShell script execution."""
from pathlib import Path
import subprocess,sys,datetime,os
F=Path(__file__).resolve().parent
name=sys.argv[1] if len(sys.argv)>1 else 'rebuild-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
assert (F/'_Build/tools/runner/KwBuild.exe').exists(),'Extract prepared-source release archive at repository root first.'
core=name+'-core';modes=name+'-modes';env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1')
steps=[('compile_core.py',[core,'--full']),('make_compile_catalogue.py',['--modes','--core',core]),('compile_modes.py',[modes]),('assemble_candidate.py',[core,'--modes',modes,'--write']),('finish_core_stream_files.py',[]),('stage_candidate_media.py',[core]),('patch_kw_campaigns.py',[]),('validate_kw_campaigns.py',[]),('validate_command_queues.py',[]),('validate_gameplay_source_parity.py',[]),('validate_presentation.py',[]),('package_candidate.py',[])]
steps.insert(0,('fix_empty_levelup_ocl.py',['--write']))
# Stage B: the faction templates and the subfaction structure/MCV aliases are authored by every build,
# so the subfactions always mirror the main factions' current objects.
steps.insert(0,('author_campaign_structure_aliases.py',[]))
steps.insert(1,('author_kw_player_templates.py',[]))
steps.insert(2,('author_subfaction_ai.py',[]))  # C-34: subfactions keep their Side; give those sides the family skirmish AI
steps.insert(next(i for i,s in enumerate(steps) if s[0]=='package_candidate.py'),('port_battle_hud_skin.py',['--stage']))
for extra in (('port_kw_button_art_056.py',['--stage']),('complete_gold_hud_ui.py',['--stage'])):
    steps.insert(next(i for i,s in enumerate(steps) if s[0]=='package_candidate.py'),extra)
steps.insert(next(i for i,s in enumerate(steps) if s[0]=='validate_presentation.py'),('build_kw_localization.py',[]))
steps.insert(next(i for i,s in enumerate(steps) if s[0]=='validate_presentation.py')+1,('validate_byte_colours.py',[]))  # C-27
steps.insert(next(i for i,s in enumerate(steps) if s[0]=='validate_command_queues.py')+1,('validate_queue_order.py',[]))  # C-43: master queue order
steps.insert(next(i for i,s in enumerate(steps) if s[0]=='validate_byte_colours.py')+1,('validate_c46.py',[]))  # C-46: the nine themed uplinks
steps.insert(next(i for i,s in enumerate(steps) if s[0]=='validate_kw_campaigns.py')+1,('validate_c109.py',[]))  # C-109: free crawlers kept, formation ghosts
steps.insert(next(i for i,s in enumerate(steps) if s[0]=='validate_c109.py')+1,('validate_zone_defender_gate.py',[]))  # Zone Defenders gated like Lancers and Enforcers
if '--resume' in sys.argv:
    start=sys.argv[sys.argv.index('--resume')+1];assert start in [s[0] for s in steps],start
    steps=steps[next(i for i,s in enumerate(steps) if s[0]==start):]
for tool,args in steps:
    print('Running',tool,*args,flush=True);subprocess.run([sys.executable,str(F/'tools'/tool),*args],cwd=F,env=env,check=True)
print('Built canonical BIG. Deployment and live testing are separate steps.')

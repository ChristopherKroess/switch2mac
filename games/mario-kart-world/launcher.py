#!/usr/bin/env python3
# Mario Kart World's launcher settings (Resources/dm/launcher.json): nxnative's generic list (dm/games/settings.py) plus this build's own rows.
# The dump has no control.nacp, so the language list is fixed to en-US. Usage: launcher.py <nxnative folder> <rewritten modules dir> <out.json>   (switch2mac.py runs it)
import json, os, sys
repo, patched, out = sys.argv[1:4]
sys.path[:0] = [os.path.join(repo, 'dm/games'), os.path.join(repo, 'dm/tools')]
os.environ.update(SETTINGS_PLATFORM='mac', GFXAPI='nvn', DM_LANG='en-US')
import nacp, settings
nacp.languages = lambda control: ['en-US']
d = settings.build('0400C3F00006E000', patched, None)
rows = {s['env']: s for s in d['settings']}
overlay = {'env': 'DM_OVERLAY', 'kind': 'choice', 'section': 'Game', 'label': 'Performance overlay',
           'note': 'Key 1 in game cycles it: compact (FPS + resolution) → detailed (graph, GPU, frame time, CPU, memory) → off.',
           'default': 'compact', 'level': 'basic', 'options': [['compact', 'Compact'], ['detailed', 'Detailed'], ['off', 'Off']]}
enc = rows['DM_NVN_ENC_THREAD']
enc.update(default='1', note='Encodes GPU work on its own thread. Off: about 10 fps slower.')
# The reflection filter's pixel shader: 83ea368cd702b9de in 1.0.0, b655102c70882fe9 in 1.8.0 (same 64x64 → 2x2 cube-mip chain, one draw a level; ~2.5 ms of GPU per player
# and frame on an M4 Pro). Both are listed, so the setting works on either version; 2-player split screen on 1.8.0: 37-47 fps with 83ea only, 53-58 with both
PERF_KEYS = '83ea368cd702b9de,b655102c70882fe9'
perf = {'env': 'DM_NVN_SKIP_FS', 'kind': 'toggle', 'section': 'Performance', 'label': 'Performance mode',
        'note': 'Skips one environment-reflection update (about +7 fps, near 60; more in split screen). Off: every reflection updated each frame.',
        'default': PERF_KEYS, 'level': 'basic', 'on': PERF_KEYS, 'off': 'none'}
# TBDR render-pass optimizations (nvn_mtl.m tbdr_on: merging passes, attaching depth / stencil only where needed, deferred and hoisted passes), without the store decision
# (env.txt DM_NVN_TBDR_OFF=store: it misses readers through bindless textures and leaves karts transparent with white glows on the title screen). 2-player split screen,
# both players driving, 12 minutes each on an M4 Pro: GPU p50 18.2 → 9.2 ms, 40 → 59.8 fps
tbdr = {'env': 'DM_NVN_TBDR', 'kind': 'toggle', 'section': 'Performance', 'label': 'Fast render passes',
        'note': 'Merges render passes and skips loads the picture does not need (2-player: 40 → 60 fps). Off: every pass as the game issues it.',
        'default': '1', 'level': 'basic', 'on': '1', 'off': '0'}
order = []
for s in d['settings']:
    if s['env'] == 'DM_METAL_HUD': continue
    if s['env'] == 'DM_FULLSCREEN': order += [s, overlay]; continue
    if s['env'] == 'DM_PRESENT_SNAP': order += [perf, tbdr]
    order.append(s)
d['settings'] = [s for s in order if s['section'] != 'Controls'] + [s for s in order if s['section'] == 'Controls']   # tabs: Display, Performance, Controls
open(out, 'w', encoding='utf-8').write(json.dumps(d, indent=1, ensure_ascii=False) + '\n')
print(out, len(order), 'settings')

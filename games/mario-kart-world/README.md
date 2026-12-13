# Mario Kart World

Title ID `0400C3F00006E000`. Profile: [`nxnative/dm/games/0400C3F00006E000`](../../nxnative/dm/games/0400C3F00006E000).

| Version | Title version | Status |
|---|---|---|
| 1.0.0 | 0 | Tested on an M1 Max (64 GB, macOS 26): title, menus, Grand Prix, free roam, traffic and movies; ~58 fps in races with Performance mode on, 2560x1440 |
| 1.8.0 | 917504 | Tested on an M4 Pro (24 GB, macOS 27): title, menus, a full race; 60 fps with Performance mode on, 2560x1440. Memory rose to ~18 GB (peak 19 GB) over 11 minutes. Modules `main subsdk0 subsdk1 sdk` (subsdk1 is nnEcli, Mono; `main` takes only its allocator). 20 of 317 run-time shaders are new in 1.8.0 and not in the dump: the first race saves them, then `refresh` + `install` |
| other updates | — | **Untested**, not in the profile |

## Files here

| File | What |
|---|---|
| `game.json` | title ID, name, version and RomFS marker: how `switch2mac.py` knows this game |
| `launcher.py` | writes the app's settings list (`Resources/dm/launcher.json`): nxnative's generic settings plus Performance overlay, Performance mode and this game's defaults |
| `runtime_shaders.tsv` | where each of the 317 shaders the game builds at run time sits in the dump (file, offset, size, checked by its key); `build` extracts them so the first launch has no black screen, black minimap, frozen intro movie or missing models |
| `env.txt` | switches baked into the app (`DM_FPS=60`: frame pacing statistics fixed at 60 so macOS's 30 Hz power-saving pacing never starts) |

## Split-screen performance on 1.8.0

The launcher enables Performance mode, Fast render passes and threaded encoding. The following command also enables the experimental memory and submission settings for a single run from the project root.

```bash
./switch2mac.py run DM_FPS=60 DM_PRESENT_UPSCALE=metalfx \
  DM_NVN_TBDR=1 DM_NVN_TBDR_OFF=store DM_NVN_SKIP_FS=83ea368cd702b9de,b655102c70882fe9 \
  DM_MEM_MAP_LIMIT=1 DM_NVN_PKG_WALL=1 DM_NVN_PKG_EVICT=4 \
  DM_SPARSE_CHUNK_MB=8 DM_SPARSE_DRAIN=1 DM_SPARSE_RT=1 \
  DM_NVN_ENC_THREAD=1 DM_NVN_ASYNC_SUBMIT=0 DM_NVN_SDX_CACHE=1 DM_NVN_CBUF_CACHE=1
```

In a 50-minute four-player VS test on an M4 Pro with 24 GB, the development build averaged 30.6 fps. The process peaked at 13.42 GiB and ended at 13.09 GiB. System swap usage increased by 4.7 GiB. The last three five-minute windows averaged about 13 GiB each. Course selection and memory pressure from other apps affect these results.

| Setting | Effect | To revert |
|---|---|---|
| `DM_MEM_MAP_LIMIT=1` | Count alias mappings against the guest memory budget | `0` |
| `DM_NVN_PKG_WALL=1 DM_NVN_PKG_EVICT=4` | Reclaim idle packaged texture copies after four seconds of elapsed time | Set WALL to `0` and EVICT to `60` for frame-based aging, or EVICT to `0` to disable eviction |
| `DM_SPARSE_CHUNK_MB=8` | Grow sparse heaps in smaller increments | `0` |
| `DM_SPARSE_DRAIN=1` | Check for retired sparse textures on submission even if uploads have stopped | `0` |
| `DM_SPARSE_RT=1` | Keep eligible render targets sparse with separate writable tiles | `0` |
| `DM_NVN_SDX_CACHE=1 DM_NVN_CBUF_CACHE=1` | Cache shader binding slots and uniform buffer address translations | Set either to `0` independently |

For diagnostics, `DM_NVN_MEM_LIFE=1` logs pool lifetimes, delayed releases and texture memory. If the picture changes, try `DM_SPARSE_RT=0` first.

## Known issues

- **Lamp lights shine through walls at night** (local-light shadows are ignored). Not investigated yet.
- **Not a locked 60**: about 58 fps in races. The game's own frame-rate controller switches to 30 fps pacing whenever a frame takes longer than 16.7 ms, so heavy moments feel uneven.
- **Performance mode** skips the update of one environment-reflection chain (pixel shader `83ea368cd702b9de` in 1.0.0, `b655102c70882fe9` in 1.8.0; in split screen it runs once per player, ~4 ms a frame on the Mac for reasons not found yet). No visible difference was seen in play; turn it off in the settings for full reflections.
- **Fast render passes** (`DM_NVN_TBDR=1`, on by default): merges render passes and attaches depth / stencil only where needed. The part that decides an attachment need not be stored stays off (`env.txt`: `DM_NVN_TBDR_OFF=store`): it misses readers through bindless textures and left karts transparent with white glows on the title screen. 2-player split screen, both players driving, 12 minutes each on an M4 Pro (24 GB): GPU 18.2 → 9.2 ms, 40 → 59.8 fps. 4-player: GPU 25-32 → 14 ms, then about 30 fps, limited by the CPU (about 10,000 draws a frame, 17.6 ms to submit) and, after about 10 minutes, by memory.
- **Unused texture copies** are released after 3,600 frames by default and uploaded again on demand. This takes two minutes at 30 fps. Use `DM_NVN_PKG_WALL=1` for elapsed seconds.
- **Vegetation** can disappear and reappear while driving. This predates the split-screen optimizations.
- **Shadows / detail in the distance** can flicker when driving fast (may be the game's own detail switching).
- **Memory**: 13-16 GB typical, peaks up to ~18 GB in long free-roam sessions.
- **First start** shows a progress screen while the shared pipeline list (~12,000 entries) is built; a place the list lacks can still stutter once.
- **First start after each install** waits 1-3 minutes for macOS's scan of the app.
- Only the US English language list is offered (the dump has no control data).

## Other versions

The profile's `game.tsv` names version 1.0.0 by the build IDs of its modules (first 16 bytes each):

```
build	v0	1.0.0	main=9e244438c3d8ef1c703a6a85ef99c4f0	subsdk0=d39a7a3d44530bb61b35690e5b0383d5	sdk=90ebba182862b9ecdc21fcb87b999012
```

An update has other build IDs, and from 1.8.0 on also a `subsdk1` module and a newer SDK. To try one:

1. Pack the update's own `exefs/` and `romfs/` (an update dump's RomFS is the full patched tree) as the dump folder.
2. Add a `build` line for it in `game.tsv` (the IDs are printed when `build` stops) and the modules in its `modules` line, then run `build` again.
3. Expect differences: the update may move functions the rewriter patches, and the original 1.8.0 patch series found the movie player changed (1.8.0 decodes through `movie::VideoDecoder`, 1.0.0 through `nn::codec`; both are handled in `nxnative/dm/host`).

Please report what happens (log + screenshots, no game files). Mark such builds as untested.

1.8.0 re-laid out `Shader/Drive.Nin_Ounce_NVN2.release.sarc.zs`, so `runtime_shaders.tsv` has a second row for each of its run-time shaders; `build` takes the row whose bytes match the key.

`modules` lists the union of the versions' modules. `build` rewrites only those the dump has (and clears a previous version's leftovers from `work/build/patched`), and the host skips a subsdk whose rewritten tables are not there, so one profile builds 1.0.0 and 1.8.0. The app's version string comes from the matched `build` line.

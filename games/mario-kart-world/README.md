# Mario Kart World

Title ID `0400C3F00006E000`. Profile: [`nxnative/dm/games/0400C3F00006E000`](../../nxnative/dm/games/0400C3F00006E000).

| Version | Title version | Status |
|---|---|---|
| **1.8.0 · recommended** | 917504 | Tested on an M4 Pro (24 GB, macOS 27) in menus and one to four player races at 2560×1440. Modules `main subsdk0 subsdk1 sdk` include nnEcli in subsdk1. The game uses its allocator. The first race saves 20 new runtime shaders for `refresh` and `install`. |
| 1.0.0 · legacy | 0 | Earlier M1 Max testing covered menus, Grand Prix, free roam, traffic and movies. The profile still recognizes this build. The current fork has not been retested on it. |
| other updates | — | **Untested**, not in the profile |

## Files here

| File | What |
|---|---|
| `game.json` | title ID, name, version and RomFS marker: how `switch2mac.py` knows this game |
| `launcher.py` | writes the app's settings list (`Resources/dm/launcher.json`): nxnative's generic settings plus Performance overlay, Performance mode and this game's defaults |
| `runtime_shaders.tsv` | where each of the 317 shaders the game builds at run time sits in the dump (file, offset, size, checked by its key); `build` extracts them so the first launch has no black screen, black minimap, frozen intro movie or missing models |
| `env.txt` | Keeps pacing statistics at 60 fps and disables the unsafe attachment-store optimization |

## Split-screen performance on 1.8.0

The Mac app and `./switch2mac.py run` use the **(recommended)** settings below. Open the in-game settings with **2**. The app keeps saved preferences through updates. Hold Option at launch and choose **Reset** and **Play** to restore the current defaults. Raw runs skip saved preferences.

To check the effective raw settings or try one change for a single run, use these commands from the project root.

```bash
./switch2mac.py run --print
./switch2mac.py run DM_SPARSE_RT=0
```

In a 50-minute four-player VS test on an M4 Pro with 24 GB, the development build averaged 30.6 fps. The process peaked at 13.42 GiB and ended at 13.09 GiB. System swap usage increased by 4.7 GiB. The last three five-minute windows averaged about 13 GiB each. Course selection and memory pressure from other apps affect these results.

| Setting | Effect | To revert |
|---|---|---|
| `DM_FULLSCREEN=1` | Start in fullscreen on the selected display | `0` |
| `DM_NVN_NX2_SCENERY=1` | Reset the scenery count before building the list of nearby objects | `0` |
| `DM_NVN_NX2_RANGE_SIZE=1` | Keep scenery draw ranges separate from the shared counter | `0` |
| `DM_PRESENT_UPSCALE=metalfx` | Scale the image with MetalFX | `off` |
| `DM_FULLSCREEN_STYLE=auto` | Use borderless fullscreen on variable refresh rate screens and native fullscreen on fixed-rate screens | `native` or `borderless` |
| `DM_PRESENT_LATENCY_BY_SCREEN=1` | Reduce native fullscreen latency on fixed-rate displays | `0` |
| `DM_NVN_SKIP_FS=83ea368cd702b9de,b655102c70882fe9` | Skip one reflection update on both versions | `none` |
| `DM_NVN_TBDR=1` | Merge render passes. Keep `DM_NVN_TBDR_OFF=store` for correct kart rendering | `0` |
| `DM_NVN_ENC_THREAD=1` | Encode Metal commands on a separate thread | `0` |
| `DM_MEM_MAP_LIMIT=1` | Count alias mappings against the guest memory budget | `0` |
| `DM_NVN_PKG_WALL=1 DM_NVN_PKG_EVICT=4` | Reclaim idle packaged texture copies after four seconds of elapsed time | Set WALL to `0` and EVICT to `60` for frame-based aging, or EVICT to `0` to disable eviction |
| `DM_SPARSE_CHUNK_MB=8` | Grow sparse heaps in smaller increments | `0` |
| `DM_SPARSE_DRAIN=1` | Check for retired sparse textures on submission even if uploads have stopped | `0` |
| `DM_SPARSE_RT=1` | Keep eligible render targets sparse with separate writable tiles | `0` |
| `DM_NVN_SDX_CACHE=1 DM_NVN_CBUF_CACHE=1` | Cache shader binding slots and uniform buffer address translations | Set either to `0` independently |
| `DM_PAD_HOLD=1` | Keep disconnected players in the game with neutral input | `0` |
| `DM_PAD_COMPACT=1` | Assign replacement controllers to the lowest free slot after checking for a reconnect | `0` |
| `DM_RUMBLE_GAIN=3.0 DM_RUMBLE_FLOOR=0.25` | Amplify rumble and make quiet effects perceptible on supported controllers | Set gain to `1.0` and floor to `0`, or use `DM_RUMBLE=0` to silence rumble |

Joy-Con pairs stay together. Toggle **Split Joy-Con pair** in Controls to use the halves as two players immediately (`DM_JOYCON_SPLIT=1`). Each half has separate rumble and no motion input. Turn it off to rejoin the pair.

Set `DM_SETTINGS_GROUPS=0` to show all options without expanding groups. **Testing & diagnostics** offers memory logging, background input testing (`DM_FOCUS_IGNORE`) and scripted controller slots (`DM_TEST_PLAYERS`). The testing options and `DM_NVN_ASYNC_SUBMIT` default to off. For diagnostics, `DM_NVN_MEM_LIFE=1` logs pool lifetimes, delayed releases and texture memory. If the picture changes, try `DM_SPARSE_RT=0` first.

## Known issues

- **Lamp lights shine through walls at night** (local-light shadows are ignored). Not investigated yet.
- **Not a locked 60**: about 58 fps in races. The game's own frame-rate controller switches to 30 fps pacing whenever a frame takes longer than 16.7 ms, so heavy moments feel uneven.
- **Performance mode** skips the update of one environment-reflection chain (pixel shader `83ea368cd702b9de` in 1.0.0, `b655102c70882fe9` in 1.8.0; in split screen it runs once per player, ~4 ms a frame on the Mac for reasons not found yet). No visible difference was seen in play; turn it off in the settings for full reflections.
- **Split screen**. Fast render passes improved the two-player result from 40 to 59.8 fps in a 12-minute test. Three players averaged 30.4 fps with a fourth spectator view in a shorter test. Heavy four-player courses still take more than 16.7 ms per frame on the CPU and GPU.
- **Attachment stores**. Keep `DM_NVN_TBDR_OFF=store` in `env.txt`. The store optimization misses some bindless texture reads and leaves transparent karts with glowing outlines on the title screen.
- **Vegetation** passed a visual check with both fixes enabled on 1.8.0. In two-player testing on Moo Moo Meadows, drops of ten or more scenery instances in a frame fell from 56 to zero across both views over 6,000 frames. Three and four players still need a visual check with these fixes.
- **Shadows / detail in the distance** can flicker when driving fast (may be the game's own detail switching).
- **Memory** can still exceed 12 GiB. Older builds reached about 18 GB in extended free roam. The long test above covers four-player VS racing.
- **First start** shows a progress screen while the shared pipeline list (~12,000 entries) is built; a place the list lacks can still stutter once.
- **First start after each install** waits 1-3 minutes for macOS's scan of the app.
- Only the US English language list is offered (the dump has no control data).

## Other versions

The profile already includes 1.8.0 and 1.0.0. Neither needs manual changes. For reference, the legacy entry identifies each module using the first 16 bytes of its build ID.

```
build	v0	1.0.0	main=9e244438c3d8ef1c703a6a85ef99c4f0	subsdk0=d39a7a3d44530bb61b35690e5b0383d5	sdk=90ebba182862b9ecdc21fcb87b999012
```

For contributors investigating a different, unsupported update, check its build IDs and modules first.

1. Pack the update's own `exefs/` and `romfs/` (an update dump's RomFS is the full patched tree) as the dump folder.
2. Add a `build` line for it in `game.tsv` (the IDs are printed when `build` stops) and the modules in its `modules` line, then run `build` again.
3. Expect differences: the update may move functions the rewriter patches, and the original 1.8.0 patch series found the movie player changed (1.8.0 decodes through `movie::VideoDecoder`, 1.0.0 through `nn::codec`; both are handled in `nxnative/dm/host`).

Report results with a short description and redacted diagnostics only. Mark such builds as untested.

1.8.0 re-laid out `Shader/Drive.Nin_Ounce_NVN2.release.sarc.zs`, so `runtime_shaders.tsv` has a second row for each of its run-time shaders; `build` takes the row whose bytes match the key.

`modules` lists the union of the versions' modules. `build` rewrites only those the dump has (and clears a previous version's leftovers from `work/build/patched`), and the host skips a subsdk whose rewritten tables are not there, so one profile builds 1.0.0 and 1.8.0. The app's version string comes from the matched `build` line.

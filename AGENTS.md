# Notes for AI coding assistants

These notes are for an AI coding assistant (Claude Code, Codex, Cursor and others) helping someone build or port a game with switch2mac. Read [README.md](README.md) first, then [docs/porting.md](docs/porting.md) for bring-up work.

## What this project is

switch2mac builds native Mac apps of Nintendo Switch 2 games from the user's own dump. It is built on [nxnative](https://github.com/seedds/nxnative) (in `nxnative/`) plus Switch 2 work done here: NVN2 on Metal, mesh / task shaders, movies, shader translator fixes and performance work. The game's ARM64 code runs natively; it is not an emulator. Mario Kart World 1.8.0 is recommended in this fork. The 1.0.0 profile remains available for legacy builds (`games/mario-kart-world/`).

## Rules

- **Never commit or upload game content**: RomFS / ExeFS files, shader dumps (`*.ctl`, `*.code`), Metal libraries, saves, built apps, or screenshots and logs with the user's paths or personal data. `work/` and `.venv/` are ignored; keep it that way.
- **Ask before launching the game.** It takes the screen and plays sound. Never send it scripted inputs unless the user asks for that.
- **Ask before anything slow or large**: the shader step takes 10-20 minutes on all cores, and the game image is 22 GB.
- A visual or performance change must not make the picture worse. Give every speed-up an off switch and have the user check the picture.
- Report memory in playtests. The goal is under 16 GB, so it runs on 16 GB Macs.

## Commands

```bash
./switch2mac.py setup
./switch2mac.py build "<dump folder>"
./switch2mac.py run [VAR=value ...]
./switch2mac.py refresh
./switch2mac.py install
```

- **`run`**: runs the build from `work/` with a log in `work/logs/`, and writes control commands to `work/run/ctl.txt`.
- **App log:** `~/Library/Logs/nxnative/<title ID>.log`.
- **Performance summary:** `tools/perf.sh [log]`.
- **Shared pipeline list:** `tools/pipelines.py new` / `merge` (docs/porting.md § 4b).

## Where things are

| Need | Look at |
|---|---|
| Build steps | `switch2mac.py` |
| Game profile (build IDs, memory, flags, shader tables) | `nxnative/dm/games/<title ID>/` |
| NVN2 → Metal | `nxnative/dm/gfx/nvn/nvn_mtl.m`, `nxnative/dm/host/hle_nvn.c` |
| Switch 2 system stubs, movies | `nxnative/dm/host/hle_nx2*.c` |
| Shader split / lowering / translation | `nxnative/dm/gfx/tools/nx2_split.py`, `nx2_lower/`, `dmsh_build.py`, `nxnative/dm/third_party/ryujinx/` |
| Diagnostic switches and control commands | `docs/porting.md` § 5 |
| Known Switch 2 pitfalls | `docs/porting.md` § 6, `docs/mario-kart-world.md` |

After changing translator tools (`dmsh_xlate_bin`, `dmsh_build.py`, `nx2_split.py`, ...), run `nxnative/dm/gfx/tools/dmsh_chain.py --header`, then rebuild (`build` or `refresh --force`). Otherwise the host refuses the libraries.

## Working state (read this first in a new session)

Long sessions get their context compacted again and again; this section is the record that survives. Keep it current when a fix lands, a switch changes its default or a lead is ruled out.

- **Repository (2026-12-18)**. Develop on `codex/development`, the default branch on `fork`. It preserves the full release history through `cecc7b4`. The old `fork/mkw-1.8.0` is reserved for [upstream PR #1](https://github.com/andrea-depasquale/switch2mac/pull/1) (local `codex/profile`). Commit or push only on request.
- **Upstream review split**. PRs against `origin/main` at `4969610` cover #2 scenery, #3 Metal memory and submission, #4 controllers and test players, #5 displays, #6 panels, #7 diagnostics, #8 disabled shader experiment with known regressions, #9 notices, and #10 defaults, tests and guide. Review #10 after selecting #1–6. Keep fork branding and local handoff notes here. All code branches and their combined tree compiled for Mac. All four launcher tests passed on #10 and combined. No new game launch, shader build or image rebuild.
- **Release defaults 2026-12-14**. The raw host and newly packaged builds now use DM_FULLSCREEN=1, DM_FULLSCREEN_STYLE=auto, DM_NVN_NX2_SCENERY=1 and DM_NVN_NX2_RANGE_SIZE=1. Each toggle accepts 0. Installed the clean 21df85a source build in /Applications using the existing image and shader cache. Verified the bundle and host signatures, 1.8.0 version, 32 settings and defaults before and after install. No post-install game launch. The two local CPU diagnostics in loader.c and hle_nvn.c were excluded. The 32 settings include six everyday choices, 19 Advanced settings, four Advanced controls and three Testing & diagnostics options (DM_NVN_MEM_LIFE, DM_FOCUS_IGNORE, DM_TEST_PLAYERS, all 0). DM_SETTINGS_GROUPS=0 expands the list. The launcher and key 2 panel count hidden changes. All four Python tests, packaged launcher fixture (Swift, both bypasses, explicit overrides and old defaults bypass), AppKit panel layout, collapse and reopen checks passed. No game launch for UI work.
- **Defaults as of 2026-12-13**. The memory and submission changes in `4e9f22d` are enabled for Mario Kart World by `a61aa56`. The app and `./switch2mac.py run` use the same recommendations. `8022624` also applies them with the launcher window bypassed. Saved choices and explicit overrides take priority. Key 2 shows the controls. Hold Option at launch and choose Reset then Play to restore the current defaults. Installed the clean fork release `9fbbcf9` on 2026-12-13 via host_and_app using the existing shader cache and RomFS, then `./switch2mac.py install`. Verified version 1.8.0, launcher JSON (27 rows), host signature and executable signing. No vegetation experiments included. No post-install launch.
- **Verified without a game launch**. The Mac host built. `python3 games/mario-kart-world/test_launcher.py` checks the recommendations, packed rules and raw overrides using an empty fixture. A local probe checked 27 rows in normal, `DM_LAUNCHER=0` and `--no-launcher` starts plus explicit off values. The panel test checked layout and edits across reopenings. Controller slot tests passed with both allocation policies under ASan/UBSan. Physical controllers were not re-tested for the default change.
- **Test Mac**: M4 Pro, 24 GB, macOS 27, external 4K monitor. Other apps use about 6 GB; swap is often 3-8 GB before the game starts, so memory pressure shows up early.
- **Installed app** (`/Applications`) moved from `work/Mario Kart World.app` by `install`. A `refresh --force` changes only `work/`; run `install` to update `/Applications`.
- **Test scripts** (local only, not committed, hold the user's paths): `work/test-scripts/`. `go2p.sh` / `go4p.sh` start a 2- / 4-player VS race on the external monitor with test players and driving aids on for every player; `racestat.sh <log> <from frame>` sums up fps, GPU / frame / submit p50 and memory; `frburst.sh`, `frdrive.sh`, `menuburst.sh`, `title.sh` take screenshot bursts; `popdiff` / `sheet` (Swift) diff bursts and make contact sheets.

### Test switches added for unattended runs

| Switch / command | What |
|---|---|
| `DM_FOCUS_IGNORE=1` | the game always sees its window in focus (another app in front no longer pauses the menus) |
| `DM_TEST_PLAYERS=<n>` + ctl `p<n>:<keys>~<hold>` | extra scripted players; `p2:A~0.3` presses A for player 2 only (hle_hid.c) |
| `DM_WINDOW_SCREEN=<n>` | open the window on screen n (1 = external monitor) |
| `DM_NVN_SKIP_CS=<keys>` | diagnostic: drop these compute shaders' dispatches (the picture is wrong) |
| `DM_BURST_KEY=<folder>` + key 3 | the user presses 3 in the game window: 90 frames of screenshots and pass dumps into `<folder>/<time>/` (front_mac.m) |
| ctl `burst <n> <folder>` | screenshots of the next n frames plus a pass dump of each in the app log (about 4.5 MB of log per frame) |
| `DM_DRAW_BT=@<keys file>` (+ `DM_DRAW_BT_N=<n>`, default 3) | log the game's call chain for draws of these shaders, with the frame number (hle_nvn.c) |
| `DM_DRAW_COUNT=1` (with `DM_DRAW_BT`) | instead: one `[drawcnt]` line a frame with the number of such draws; `DM_DRAW_OBJ=<ret>:<slot>` adds the game objects missing in dip frames |
| `DM_TMO_LOG=1` | waits whose timeout ran out: count a frame and call sites (hle_thread.c) |
| `DM_TS_LOG=1` / `DM_NVN_TS_SMOOTH=1` | log the GPU timestamps the game converts / make them advance exactly 16.667 ms a frame (test) |
| `DM_NVN_PRESENT_FINISH=1` | each present waits for the GPU to finish (test) |

### Mario Kart World 1.8.0 on the M4 Pro

Every speed-up has an off switch. See [the game settings](games/mario-kart-world/README.md#split-screen-performance-on-180) for the full list and how to revert each one.

| Change | Switch (default) | Result |
|---|---|---|
| **Fast render passes**: pass merging, depth / stencil only where needed, hoisted / fused passes | `DM_NVN_TBDR=1` (launcher setting, on); `DM_NVN_TBDR_OFF=store` in `env.txt` | 2 players, 12 min: GPU p50 18.2 → 9.2 ms, **40 → 59.8 fps**, 6291 → 14 switches to 30 fps pacing. The `store` part (sdx_decide) misses readers through bindless textures: title-screen karts transparent with white / yellow glows; keep it off. Parts can be switched off one by one: `DM_NVN_TBDR_OFF=store,hoist,fuse,dsneed,merge` |
| **Performance mode** skips one reflection-filter chain | launcher `DM_NVN_SKIP_FS=83ea368cd702b9de,b655102c70882fe9` (both keys: 1.0.0 and 1.8.0) | 2 players: 37-47 fps with only the 1.0.0 key, 53-58 with both |
| **Unused texture copies dropped** | `DM_NVN_PKG_EVICT=4` with `DM_NVN_PKG_WALL=1` (elapsed seconds, EVICT=0 off) | Original 60-second frame-based policy saved 0.5-0.8 GB in a 2-player session |
| Sparse textures: storage textures follow page tables; finalized textures freed; tiles unmapped; tiles of one physical page shared; heaps grow from 1 MB | `DM_SPARSE_STORE`, `DM_SPARSE_FREE`, `DM_SPARSE_UNMAP`, `DM_SPARSE_SHARE`, `DM_SPARSE_GROW` (all 1) | memory: before, every sparse texture took a 64 MB heap |
| Unmapped guest pages leave the footprint at once (MADV_FREE_REUSABLE) | `DM_ALIAS_REUSABLE=1` | lower footprint after the game unmaps |
| MetalFX upscaling on by default | `DM_PRESENT_UPSCALE=metalfx` (settings.tsv) | |
| Fullscreen: borderless or native, auto | `DM_FULLSCREEN_STYLE=auto`, `DM_FULLSCREEN`, `DM_PRESENT_LATENCY_BY_SCREEN=1` | latency 2 only on screens where misses were seen |
| Joy-Con halves as separate players (live toggle), rumble per half | `DM_JOYCON_SPLIT=0` (setting); `joycon_split_mac.h` | |
| Rumble: stronger default, floor for motor controllers | `DM_RUMBLE_GAIN=3.0`, `DM_RUMBLE_FLOOR=0.25` | |
| Keep disconnected players neutral and fill empty slots | `DM_PAD_HOLD=1`, `DM_PAD_COMPACT=1` | A replacement takes the lowest free slot after checking for a reconnect. Set either to 0 for its previous behavior |
| Memory readout fixed: plain textures counted once per Metal object | (diagnostic, `DM_MEMSTAT`) | the earlier "137 shadow arrays, 3.3 GB" was a double count; real plain textures are 0.4-0.9 GB |
| `DM_NVN_DIRTYCHECK` SIGBUS fixed: hashing clamped to the pool end (`pool_span`) | | |

### Measurements (2 players, both driving, external monitor, about 12 min, from frame 9000)

| Run | fps | GPU p50 | frame p50 | footprint |
|---|---|---|---|---|
| Baseline | 40.1 | 18.2 ms | 24.6 ms | 14.4 GB |
| Fast render passes with `store` | 28.2 | 11.2 ms | 34.5 ms (memory stalls, broken picture) | |
| **Fast render passes without `store`** (shipped) | **59.8** | 9.2 ms | 16.7 ms | 13.8 GB |

Earlier 4-player baseline with fast render passes, before the memory changes below. GPU 14.3 ms but submit 17.6 ms (about 10,000 draws a frame), about 31 fps, falling to 12-22 fps after about 10 minutes when memory runs out (footprint 14.7 GB). Long frames of 70-190 ms there while GPU and submit stay fast are memory pressure (120k-400k decompressions per 30 s), not rendering. The game's own memory is about 9.5 GB of the footprint.

### Next work (handoff 2026-12-13): memory growth and 3- / 4-player performance

The open vegetation issue is detailed below. The performance goals remain stable memory usage below 16 GB, ideally below 12 GB, and a steady frame rate for three and four players. Rules as above: every change gets an off switch, the picture must not get worse (the user checks it), and every playtest reports memory.

**Measured 2026-12-13.** Local `memtrend.sh` used to treat the pool count as MB and the resident pool size as sparse heaps, and printed the preceding footprint/fps. Fixed in work/test-scripts (backup memtrend.pre13.sh). The "resident" number at the start of the Metal line is actually phys_footprint (hle_nvn.c), and Mac headroom "none" is a constant. Read corrected MiB below for `tbdr-nostore-4p-m7.log`.

| frame | footprint | Metal allocated | packaged | pool bytes (resident pool bytes) | sparse heaps | fps |
|---|---|---|---|---|---|---|
| 2100 | 10039 | 12233 | 1244 | 7485 (3270) | 2288 | 60.0 |
| 10200 | 10938 | 13091 | 995 | 8279 (3523) | 2432 | 60.0 |
| 13200 | 13003 | 13944 | 1891 | 8125 (3752) | 2560 | 27.8 |
| 17400 | 14173 | 15051 | 2088 | 9051 (4389) | 2560 | 10.8 |
| 22200 | 14698 | 15538 | 2028 | 9580 (4751) | 2560 | 14.2 |

- Packed 4P baseline `run-app-20261213-023727.log`, 900 s total including ~4 minutes of menus. Confirmed all driving. From frame 12600 (first 9997 draws), racestat: 30.3 fps, GPU / frame / submit 16.93 / 32.85 / 21.92 ms. Earlier numbers included menus (m7 from frame 12900 is 21.2 fps, submit 22.62 ms). At frame 2100 footprint 10104 MiB, race start 12955, peak 15093, last 14923. No sustained collapse this time. VM sampler ~100 ms every second. Guest charged 5319 → 8798 MiB from 31 s to 899 s, alias maps reached 2.75 GiB alongside 8.02 GiB heap. Pool buffers wrap game pages with no copy. Never add those totals together.
- During racing, sparse heaps exactly 2560 MiB throughout, finalized-but-live pool buffers 0 MiB at every readout, deferred queue 1–558 (drains between courses). Packaged 1769–2210 MiB. The 512 ghost entries form a bounded ring. Eviction assumes 60 fps (3600 frames = 120 s at 30 fps), refreshes busy candidates for another full period, and fast view hits bypassed the age update.
- Pre-change sample of Presentation Thread (`work/logs/mem13base.sample`, 8 s, includes a sampler hitch): 1965 submit_now samples, 475 encode_args_, 180 tex_by_id, 143 mtl_gpu_addr, 175 sdx_walk, 84 ds_scan (inclusive, overlap). The store index still serves cross-submit validation and pass scheduling, so do not simply remove it. Packed test bypasses launcher, no encoding worker message. The normal launcher defaults encode thread ON, raw profile OFF.
- Local `race13.sh 3|4 tag seconds-in-race [VAR=value ...]` adapts go4p to raw host, waits for timing output, scopes termination to its child PID. `sum13.py log firstFrame` summarizes all, ≥6500 draws and last ten windows. Keep all helpers and captures local.

### Memory and submission experiments (2026-12-13)

The `visual50` combination is now the recommended default for this title, including `DM_NVN_ENC_THREAD=1` and the switches below except for the diagnostic `DM_NVN_MEM_LIFE`. Keep `DM_NVN_ASYNC_SUBMIT`, `DMSH_SHARED_PRIVATE`, the unsafe TBDR store optimization and all test instrumentation off for normal play. The existing shader experiment and matching header are in `5a6b4dd` (chain `b458c3fe98e4`). Its earlier hypothesis about missing vegetation was disproved. The Mac host alone does not apply the launcher rows.

| Switch | Behavior |
|---|---|
| `DM_NVN_MEM_LIFE=1` | Adds Metal pool adds/removals (includes sparse mapped runs), deferred retirements versus reference drops, overdue entries and ghost/alias-only bytes. Includes the normal texture breakdown without the full VM scan. Off by default. |
| `DM_MEM_MAP_LIMIT=1` | Enables the existing profile policy at runtime, accounting mapped alias pages in GetInfo, SetHeapSize and MapPhysicalMemory. 0 disables, unset keeps the profile (off here). Test for loading failures before enabling elsewhere. |
| `DM_NVN_PKG_WALL=1` | Elapsed uptime for `DM_NVN_PKG_EVICT`, sweep every 0.5 s, include fast view hits and keep the actual last lookup time. 0 restores frame aging. `DM_NVN_PKG_EVICT=0` disables eviction. The game defaults to 4 seconds and the bare host to 60. |
| `DM_SPARSE_CHUNK_MB=8` | Cap the growth increment of each heap, preserving contiguous tails and the overall tile budget. 0 or unset restores 64 MiB increments. Requires DM_SPARSE_GROW. |
| `DM_SPARSE_DRAIN=1` | Check retired sparse textures on submission even without another upload or any live storage textures. Wait for the Metal texture to disappear before retiring heaps. 0 restores prior scheduling. Corrected storage heap subtraction and duplicate spare accounting. These paths were not a measured source of the large increase. |
| `DM_NVN_SDX_CACHE=1` | Cache the reflection slot list per program for draws and dispatches, re-read each serial every operation. 0 scans every time. Local ASan/UBSan check: all 20000 randomized binding lists matched the original ordered reads. |
| `DM_NVN_CBUF_CACHE=1` | Cache the GPU address for each uniform slot by stage, guest address and pool generation. Recheck inline updates on each draw, bypass when dumping bindings or validating residency. 0 uses mtl_gpu_addr directly. Local ASan/UBSan test matched 1 million simulated lookups including failed translations and pool changes. |
| `DM_SPARSE_RT=1` | Create the two-layer, fully tiled RGBA8Snorm arrays with render-target usage. Separate writable tiles even if uploaded from the same physical page. 0 restores the previous dense texture upgrade on first render. The 50-minute four-player picture check passed apart from the pre-existing vegetation issue. |

All raw comparisons use `DM_MEM_MAP_LIMIT=1 DM_NVN_MEM_LIFE=1 DM_NVN_PKG_WALL=1 DM_NVN_PKG_EVICT=8` unless noted. From the first full racing window, means of 300-frame summaries (ms for p50, MiB for footprint). The four-minute probes are different random courses. Compare draws as well as time. Logs are local under work/logs.

| log | conditions | start frame | fps | GPU / frame / submit | draws/frame | peak → last footprint |
|---|---|---|---|---|---|---|
| mem13limit | 4P, 15 minutes racing, both workers off, original heaps | 25200 | 30.5 | 15.83 / 32.65 / 18.78 | 6966 | 14312 → 14250 |
| mem13enc | 4P, 4 min, 8 MiB chunks + drain, ENC only | 9600 | 28.9 | 16.66 / 33.78 / 19.31 | 9478 | 13022 → 12974 |
| mem13async | 4P, 4 min, 8 MiB chunks + drain, ASYNC only | 9600 | 30.5 | 15.99 / 32.72 / 17.68 | 7762 | 12470 → 12371 |
| mem13three | 3P, 4 min, 8 MiB chunks + drain, ENC only | 9000 | 30.4 | 16.82 / 33.27 / 16.19 | 7896 | 12191 → 12191 |
| mem13final | 4P, 15 min, 8 MiB chunks + drain, ENC, SDX cache, 4 s eviction | 9600 | 30.3 | 16.20 / 32.96 / 16.73 | 8119 | 13086 → 12905 |
| mem13cold | 4P, 15 min, same as mem13final plus sparse RT and CBUF | 12000 | 30.6 | 15.98 / 32.70 / 17.42 | 8513 | 12648 → 12536 |

- mem13limit included a long title/menu warm-up (first navigation selected single player, backed out). Race footprint 13049 → 14250. Last Metal pool counts 33464 added / 27311 removed, 6153 live. Ghost-only 7 MiB, alias-only 228 MiB at last memory sample, not safe to discard shared content just because it has no current serial. Last queue 392 entries but zero retirements, zero past the fence. No MapPhysicalMemory refusals. The logged mapping high-water address is not the mapped size.
- Smaller chunks reduced the observed sparse heap plateau from 2560 to 2088 MiB. Async alone still had waits including 101 s cumulative in BufferFinalize by the last report. No demonstrated fps benefit, keep async off (docs/porting.md also reports bloom regressions). The 3P mode renders a fourth spectator view.
- mem13final started at 11111 MiB. First three 5-minute means ~11980, 12411, 12753 MiB. macOS footprint at frames 9900 → 34800 showed untagged (includes guest) +1279 MiB, unmapped graphics +295 MiB. Last sample 31414 Metal pool adds / 25126 removals, zero past the fence, 13 MiB ghost-only, 231 alias-only, 1 distinct spare. 881 MiB of packaged textures from sparse pools stayed outside eviction. Five sparse arrays (one 6144² and four 3072²) were upgraded to dense render targets while the sparse sources stayed in the upload table. This explains ~765 MiB, no reason to evict unrelated dynamic textures. The last logged cumulative 4 s evictions were 51981 copies / 16213 MiB, not a simultaneous saving.
- Follow-up Presentation Thread sample in mem13final: 329 submit_now, 95 encode_args_, 37 tex_by_id, 19 mtl_gpu_addr, 4 sdx_walk and 22 ds_scan. The small raw pre-cache sample (mem13enc) only had 3 sdx_walk / 243 submit_now. Cannot attribute gains to the slot cache alone.
- Excluded runs with the mem13final settings plus sparse RT and CBUF. mem13rt landed in single-player time trial from frame 9900 (59.5 fps, 10319 → 10290 MiB peak → last). mem13rt4 waited at the home screen ~7 h (4500–1524600, 59.3 fps, 14296 → 14084 MiB). Resuming that process reached 4P Grand Prix with P2–4 stationary (1533900 onward, four windows, 29.4 fps, 14515 → 14379 MiB). Stopped and excluded. Local gated13.sh now times out after 90 s at the manual checkpoint. Avoid editing a running zsh script in place.
- Long menu observation: Metal memory log has a 400-line cap (last frame 197100). From frame 36000 to 197100 pool bytes rose 10480 → 14464 MiB with nearly the same live count (6339 at 39600, 6122 at 197100) and resident pool bytes 3769 → 3718. Sparse runs can wrap the same physical pages at many addresses. At frame 1522800 macOS footprint -v showed 5431 MiB dirty in the guest heap, 1836 alias and 50 stack (swapped bytes included). The heap had essentially stopped growing by frame 289200 (5403 MiB). Four 128 MiB dirty Malloc Large regions appeared late, owner unconfirmed. Keep this warm result separate from cold starts.
- `play13.sh players tag secondsOfRacing enc async [VAR=value ...]` uses the 8 MiB chunks, drain and 8 s eviction. Test on screen 1. The raw control script waits for timing output because some starts lack on-screen samples. Use unbuffered Python output to avoid waiting for 128 KiB batches. None of these local helpers belongs in git.

### Current finding and next steps (2026-12-13)

- 50-minute external-screen 4P VS visual test `visual50.log` with mem13cold settings. All driving. Frame 12600 onward, 304 windows, 30.6 fps mean (minimum window 29.0), GPU/frame/submit 15.86/32.84/15.75 ms, 7262 draws. Footprint 11696 → 13401 MiB, sampled peak 13597, macOS peak 13744. Last three five-minute means 13340, 13294, 13304. Sparse heaps 2392 MiB throughout, last 6337 Metal pools live, 56649 removed, 401 deferred entries, zero past fence. System swap used 5828 → 10681 MiB (local work/run/visual50/stats), first new swapouts about 1 minute into racing, no sustained fps collapse. System counters cannot attribute individual disk writes to dmhost. The picture review passed except for the known vegetation problem.

- Best measured 4P test to date: `zsh work/test-scripts/playslow13.sh 4 <new-tag> 900 1 0 DM_NVN_SDX_CACHE=1 DM_NVN_PKG_EVICT=4 DM_SPARSE_RT=1 DM_NVN_CBUF_CACHE=1`. Its longer menu delays and checkpoints worked for mem13cold. Checked 150cc VS, 32 random races, all four moving at the start and on a later course. For manual visual review use `work/test-scripts/check-picture13.sh` (real controllers, no automatic inputs). Check ground and water across all views, missing blocks, lighting, bloom, opaque karts, returns from menus and course changes. Compare with `DM_SPARSE_RT=0` first if anything regresses. For historical comparisons, pass `DM_LAUNCHER_DEFAULTS=0` to avoid inheriting any new launcher rows.
- Still above goal. mem13cold first 11541 MiB, peak 12648, last 12536. Approximate successive five-minute means 12016, 12294, 12443. Last 10 readouts 12475–12593 MiB at 30.27 fps. No sustained collapse, no proof of flat memory. Sampled dirty pages via local regions13.py (macOS footprint -v, includes swapped): frames 13500 → 38400 guest heap 4458 → 4871 MiB, alias 1349 → 1544, stack 38 → 38. No MapPhysicalMemory refusals, tile-cap or GPU fault messages. The packed baseline used the full VM sampler, the raw runs used lifetime counters. Course order and setup time vary.
- Sparse package bytes 881 → 112 MiB vs mem13final. Independent writable tiles cost 304 MiB more (stable 2392 vs 2088), about 465 MiB net saved in those two categories. Final sampled residency count 7753, including 3329 resident pool buffers. 31771 Metal pool adds / 25312 removals, 398 queue entries with zero pending releases and zero past the fence, finalized pool bytes under 1 MiB across racing samples. 22 MiB ghost-only, 227 alias-only. Avoid releasing alias-only resources without proving GPU contents are no longer needed.
- Local same13.py restricted to 9000–10999 draws/frame: packed baseline 27 windows, 9887 draws, submit 23.46 ms / GPU 17.49 / 29.47 fps. mem13cold 37 windows, 9833 draws, 19.47 / 17.15 / 29.91. ENC alone 20.14 ms, ASYNC alone 21.23 ms, ENC plus SDX 19.33 ms. The CBUF cache hit about 61% but a speed-up from it alone is unproven. GPU and submit each exceed 16.67 ms on heavy courses. Profile encode_args_ and texture validation next with repeatable courses. Do not promise 60 fps.
- For remaining memory, split guest alias dirty pages into live vs fully unmapped host pages, check guest heap allocation high-water and the large malloc regions in longer sessions. The guest still owns mapped pages. Avoid discarding live game data or reducing the tile limit. The vegetation issue is separate from the memory changes.

**How to test** (the test scripts in `work/test-scripts/` are local, hold the user's paths and must not be committed):
- `./switch2mac.py run VAR=value ...` runs the freshly built host (`make -C nxnative/dm/host GAME=0400C3F00006E000 dmhost`) without repacking. It writes to `work/logs/run-*.log`, reads `env.txt`, and generates current launcher rows. `run --print` shows effective values without starting a game. Raw runs skip saved preferences. `DM_LAUNCHER_DEFAULTS=0` restores the previous behavior for raw or bypassed starts. For the packed app, also pass `DM_LAUNCHER=0` or `--no-launcher` to use that path.
- `work/test-scripts/go2pr.sh <prefix> <seconds> [VAR=value ...]` does that for a 2-player race on the external monitor (test players, driving aids, autopilot) and kills the game after the given seconds; `go4p.sh <prefix> <seconds>` starts a 4-player race from the packed app in `work/` (`DM_TEST_PLAYERS=4`). For 3 players use `DM_TEST_PLAYERS=3` and adapt the menu navigation of `go4p.sh` (the menu steps are timed key presses; if the game is slower than usual they get out of step and the karts stand still: check a screenshot, `s.sh`). Courses rotate; some have no plants or few objects, so compare runs of the same length (10-15 min).
- Summaries: `racestat.sh <log> <from frame>` (fps, GPU / frame / submit p50, footprint) and `memtrend.sh <log> [every]` (memory components over time).
- Pitfalls: a `go2pr.sh` kill timer (`sleep <seconds>`) left from an earlier run kills the next game; `pkill -f <pattern>` also kills your own shell when the pattern appears in your command line; a plain `refresh` without `--force` does nothing when no shader changed; after translator changes run `nxnative/dm/gfx/tools/dmsh_chain.py --header` and rebuild. Ask the user before launching the game (they have allowed unattended test runs in this project) and before the 10-20 minute shader step.

### Historical investigation of disappearing plants (see 2026-12-14 fix below)

The user confirmed the picture looked good in the 50-minute four-player run except for the same vegetation problem as before. The new defaults do not address this issue.

Rechecked two existing 2P logs (lst3 and run-20261213-021608) after frame 9000. For dips of at least 10 draws below both neighbours, deduplicate identical records per frame, skip conflicting or incomplete triples and compare range-list addresses only (strip the optional `| view lists` suffix). At least one address present on both sides was missing in 84/90 and 31/36 triples respectively, 115/126 total. This is a draw-submission signal. Check it against actual visible disappearances before assuming it explains the multi-second fades. The local listdip.py expects the older format. Old logs can have duplicate records from concurrent writers. In `9848071`, matched draws now sample the frame and update the counts and object history under one lock. A four-writer local test recorded exactly 8,000 draws for each of 30 frames. Confirm overhead and the diagnostic signal in a race before comparing against those historical logs.

Trees, cacti, flowers and tall grass fade out (briefly transparent) and back in, sometimes only after a few seconds, on every course and on the home-screen background; not while standing still. It was there from the first builds.

Ruled out so far (do not repeat):
- occlusion queries: the game uses only counter types 0 and 16 (timestamps);
- stale texture copies: `DM_NVN_DIRTYCHECK` reported "missed 0";
- min / max reduction samplers: already mapped to Metal's reduction mode;
- `DM_NVN_LOAD_SKIP=0`, `UNWRITTEN_DC=0`, `LAZY_CLEAR=0`, `UB_DEFER=0`, `GPU_TS=segment`: no change;
- the 32 KB shared-memory cap of the bone builders (62d2f8445ab5978d, 4e0e8de032095269, 5a61f84aaef9f359, e1ea31ef25e558e3; the game asks for 48 KB): a per-thread array instead (`DMSH_SHARED_PRIVATE=1`, off by default) broke characters' caps and hair, cost about 30 fps and did not stop the vanishing;
- skipping the other capped compute shaders: trees stayed;
- the per-player tile-depth pass `e112e7890542b976` (32x32-pixel tiles of the 320x360 depth: min, max, average, read by the CPU): skipped, plants still vanished; `d8d98b14868b4187` is a per-region maximum (exposure), `63253add1b558f8c` samples a fixed 512x512 course map;
- conditional rendering: only 2 draws a frame, stable.
- the bone builders' cap in races: the only dispatch there (62d2f8445ab5978d) handles 1-4 objects of 7-24 bones (under 5 KB), far below 32 KB;
- `nvnCommandBufferPushGraphicsConstants` (unimplemented, about one call a frame: x1 = 0, x2 = 0, x3 = 16 bytes, x4 = data = 1/2560, 1/1440, 2560, 1440): it fills constant bank 24 (lowered to 17), which the host already synthesizes from the render target (`NVN_RB_DRV17`); none of the 5 shaders reading it draws in a race;
- the 195 pixel shaders reading `c0` offset 0x540: that is the pixel stage's storage-buffer table, which the host fills.

- same-core scheduling: `DM_PREEMPT=1` (existing approximation) — the user still saw many trees vanish, and menus dropped to 23-42 fps; a real per-core lock (a thread pinned to one core 1-5 holds it while running guest code, tried and removed) — flicker unchanged (0.127 vs 0.120 dips a frame), 60 → 30 fps.

**What the captures show** (key 3 bursts, `work/logs/keybursts.log`): the game itself sends a plant group in one frame and leaves it out of the next. In the main 2560x1440 pass the pair `4f29e760/df4930fb` (vertex shader with sin / cos: wind sway) alternates 88 → 144 → 84 → 144 → 87 draws, whole different objects (different index counts). So the decision is on the game's CPU side, not in our rendering. Measure with `work/test-scripts/flick.py <log> <view WxH>` (one-frame dips: a shader pair at least 3 draws below both neighbours): 0.21 dips a frame in the user's 1-player captures, 0.12 in a 2-player race (`go2pr.sh` + `flick.sh`, 1280x1440 views). The game pins its three job workers (one entry, priority 47) to cores 2 / 3 / 4 in turn, about 500 re-pins a minute each, and uses cores 0-5 although the host reports mask 7 (`DM_THR=1` logs `SetThreadCoreMask`). Reporting mask 0x3f changed nothing (same 103 threads).

Flowers and tall grass vanish too (user, 2026-12-12), so it is plants in general, not trees. The unimplemented-call log line repeats only every 256 calls (`g_unimpl_seen` is a byte), so its count understates calls 256 times.

**Measuring without disturbing the game** (2026-12-13): captures slow the game into 30 fps pacing, so count instead. `DM_DRAW_BT=@work/run/plant_keys.txt` (one line: `4f29e7608bfd0a75`) + `DM_DRAW_COUNT=1` logs `[drawcnt] frame N count` once a frame; `work/test-scripts/plantcnt.py <log>...` counts one-frame dips (3+ below both neighbours). A 10-12 minute 2-player race (`go2pr.sh <prefix> 720 VAR=...`, then wait for dmhost to exit) gives 0.033-0.048 dips a frame at a steady 60 fps; the spread between runs comes from the courses, so only a large drop means anything. The user still sees plants vanish at 60 fps, so it is not tied to 30 fps pacing.

**Which draws go missing**: all plant draws come from one game path (`DM_DRAW_BT` call chain: main+0xb9cc0 ← 0xb6750 ← 0xb52bc ← 0x77938 ← 0x76dec ← 0x6f948). `DM_DRAW_OBJ=76dec:50` (the object pointer x20, saved by main+0x76f60 at its fp+0x50) logs `[drawobj] dip frame` lines: every dip comes from just two objects, one per player view, each drawing about 50 plant ranges; a dip drops part of them (70 → 38, 48 → 32). In the captures the dip frame replaces runs of draws by fewer draws with other index counts (8 draws → 1): a **level-of-detail switch for one frame**, not a truncated list. The ranges are drawn in main+0xb8480 (the draw at 0xb9cbc, a range list from `[x28+0x70]` entries of 0x18 bytes picked by the byte at `[sp+0x100]`).

Ruled out on 2026-12-13 (dip rate unchanged within the 0.033-0.048 spread):
- the CPU occlusion data: the tile-depth shader e112e7890542b976 patched to report every tile at the far plane (dips 0.039, plant count not higher);
- GPU completion timing: `DM_NVN_PRESENT_FINISH=1` (each present waits for the GPU, still 60 fps): 0.039;
- waits that time out: `DM_TMO_LOG=1` shows about 3.4 a frame, all one 5 ms condvar wait at sdk+0x104ac0c, the same in dip and normal frames;
- GPU timestamps: the game reads two report pairs a frame (`DM_TS_LOG=1`), each about 0.5 µs apart; `DM_NVN_TS_SMOOTH=1` (timestamps exactly 16.667 ms a frame): 0.047;
- x18: no instruction in any rewritten module (main, sdk, subsdk0/1) still names x18 (`work/test-scripts/x18scan.py`);
- `DM_DETCLOCK` (guest clock advancing per frame) cannot be tested: the game stays at 0 fps while loading.

**Correction (later on 2026-12-13): it is culling, not level of detail.** In a dip frame the plant index total falls by about half (94,302 → 51,168 → 97,860 in the captures) and whole clusters are missing. `DM_DRAW_OBJ` now also logs `[drawlist]` lines around each dip: the range lists drawn (address:field; the caller's x21 / x24 read at the entry of `h_nvnCommandBufferDrawElementsInstanced`, since the game's thunk is a tail jump) and the per-view item list (`view lists address:count`, from main+0xb8480's stack at frame record + 16: `[sp+0x58]` owner, `[[owner+8]+0x40]` holder, `[holder+0x38] + view*16` = {u32 count, items}). Results (`work/test-scripts/listdip.py <log>`): a dip frame draws from fewer clusters (57 → 41 → 58 range lists); the missing ones are spread through the draw order (mean position 0.53, 1 of 496 dips was a cut-off list); the range lists stay at the same addresses every frame; each view's item list holds one item (the plant system), so the per-cluster choice is made inside that item's processing in main+0xb8480 and below (the range-list loop at 0xb9c08 reads `[x28+0x70]` entries of 0x18 bytes matched against the view byte). A pattern search for 0x28-byte item writers (`itemscan.py`) found only a reference-counted pool (main+0xa9cec).

### Vegetation follow-up (2026-12-13, local experiments only)

- Found the per-view list writers statically. The signed byte at entry +0x10 matches a level-of-detail selector at main+0xb9c20. The view selects the 24-byte entry. The writers initialize the byte at +0x3d68 / +0x45b08 and set it at +0x4f0c / +0x46560. Both paths test bounds and optionally consult a hierarchical visibility grid. Other tests occur earlier and in the draw fallback at +0xb9f70.
- Local host only, off by default. `DM_MKW_SUBMESH_FRUSTUM=1` selects the two existing frustum-only branches at +0x46a4 and +0x45d14 for the matching 1.8.0 main module in memory. Guard tests passed. `DM_DRAW_COUNT=2` adds submitted direct index totals to the existing count log. Both built, no race validation yet. Exclude from release.
- veg13base landed in solo Mario Bros. Circuit time trial (58.8 fps, 10401 MiB peak, 10237 last), little driving. veg13ref, 2P 150cc Open VS Moo Moo Meadows, both driving with recommended defaults, frames 10800–19800, 59.6 fps, 11690 MiB peak, 11489 last. Only 19 strict dips in 8990 triples, one of 10+ draws. Older high dip rates cannot be assumed on this track. veg13grid confirmed both sites enabled but ended at Crown City selection (menu only, 60.0 fps, 10241 MiB peak and last from frame 9000). No paired conclusion. Next match courses manually via Open VS, compare indices as well as counts and have the user check fades. The initial map cursor varies. Helpers under work/run/veg13 are local only.

### Vegetation follow-up (2026-12-14)

- Correction to the old "wind sway" identification. VS 4f29e7608bfd0a75 bends distant scenery around the horizon (camera-relative distance and a curvature radius). FS df4930fb3dcc413f outputs constant white. This is a general scenery pass. On frame 26702 all 93 direct draws in the 97954f83/5c28565a pair match a subset of its 143 index counts. A dip in this signal cannot establish that vegetation disappeared.
- Local 2P 150cc Open VS Moo Moo Meadows tests with DM_DRAW_COUNT=2, both moving. veg14ref frames 13200–19200, 60.0 fps, footprint 12013 peak / 11952 last MiB. veg14grid frames 11100–17100 with DM_MKW_SUBMESH_FRUSTUM=1, 59.5 fps, 11668 / 11555 MiB. Strict draw dips 12 → 1, mean draws 82.6 → 85.5, mean indices 69583 → 69888. Neither showed a one-frame index drop over 20% and 5000 indices. Route, lighting, screenshot and dump timing varied. Leave CPU experiment off. Do not equate fewer dips with a visual fix.
- With DM_NVN_PASSDUMP_ALL=1 and ctl passdump 1, match j indirect addresses to st5 sbufp writes. The cutout geometry with wind (VS 164be193 / 8b919da2, FS 375afcbe) uses indexed indirect draws. Frame 437 in veg14grid shows 58b75ed5 counts objects, 2bbf6355 constructs indirect records, cef01713 fills 80-byte instance records. 0dfb6f86 is the corresponding smaller table builder. Only these two compute shaders read a storage buffer size from c0 in the cached 1.8.0 layout (work/run/veg13/sizes14.py). Both have one uniform and four storage slots, putting slot 3 size at 0x58, missing from the NVN1-style table at 0x310.

- Host fix `DM_NVN_NX2_RANGE_SIZE=1` (1 via the launcher, bare host off, also accepts ab with DM_AB). Populate the actual bound slot 3 byte count at c0+0x58 only for the two measured NVN2 builders. Without it, (size / 8 - 1) wraps and the last worker writes a non-atomic base over the shared counter at index 703 or 255. No shader changes or install. Local diagnostic patch work/run/veg13/trace14.patch adds DM_NVN_RANGE_LOG to snapshot the GPU table before and after each builder. Exclude the readbacks from normal runs.
- veg14ab, 2P 150cc Open VS Moo Moo Meadows. DM_NVN_NX2_RANGE_SIZE=ab DM_AB=120 with table readback. Frames 12900–18899, both driving, 59.8 fps, GPU/frame/submit 8.73/16.68/8.52 ms, footprint 11650 peak / 11637 last MiB. Exactly four tables per frame. Of nonempty tables, 5209/9773 counters wrong off vs 0/9776 on, no actual slot overlaps either way in the racing window. Frames 1–12899 including opening scenes and menus, 1999/7009 counters wrong off, 5 tables with 11 overlapping slots across 4 frames, vs 0/7122 wrong and no overlaps on. F2754 lost 7 of 32 distinct slots in the 704 table. This fixes a real race but does not establish a visual fix.
- The 256 table's frequent drops follow a six-frame cycle. In veg14grid F11255 these draws feed a 128×128 pass (1099021), separate from the 704 table and its 1280×1440 main view (1099031). In the old keybursts capture two palms and a tree appear between F26708 and F26709. VS 164be193 and 8b919da2 stay at 28 and 24 indirect draws throughout F26700–26719. Argument and instance contents are missing from that log. The 4f29e760 scenery pass dips several times while the trees remain visible.

### Scenery candidate list (2026-12-14, visual review passed, now enabled by default)

- Found an earlier race in the GPU work. DM_GPUW_LOG identifies CS e00784275819936d as the writer of the 64-byte dispatch header and the 5707776-byte array feeding 58b75ed5. It runs intermittently as the camera moves. One thread clears the header while other groups can already be appending. The threadgroup barrier cannot order the 929 groups globally. The resulting incomplete array lasts until the next rebuild. The two later range builders cannot recover those records.
- New host switch `DM_NVN_NX2_SCENERY=1` (1 via the launcher, bare host off, supports ab) uses a separate ordered 16-byte reset before compacting the same 96-byte records using the five centres and the existing distance test. Only for this exact NVN2 indirect shader, falling back to the original on pipeline creation failure. No retention of old objects. To test both fixes use `./switch2mac.py run DM_NVN_NX2_SCENERY=1 DM_NVN_NX2_RANGE_SIZE=1`. No shader cache rebuild, install or launcher default change.
- Opening scene veg14inst, range fix alone, 60.0 fps, 9935 MiB peak and last from frame 300. Tracked packed positions after cef01713. F4459→4460 candidates 394→37 and packed instances 127→8, 86 identical positions returned at F4473. At F1542 nine disappeared until F1686, one just 66 units away. veg14probe, 60.0 fps, 8719/8701 MiB peak/last. 839/1945 CPU-side header observations had inconsistent count vs groups, indicative only because CPU reads can be early. veg14fix 60.0 fps 8709/8664 MiB, excluded as the initial direct-dispatch guard skipped the indirect kernel.
- Opening scene veg14oracle with range fix on and DM_NVN_NX2_SCENERY=ab DM_AB=300. 59.5 fps, 10086/10053 MiB from frame 300. Captured GPU inputs, outputs and header after each rebuild, checked count, all dimensions and an order-independent checksum of whole records against an independent CPU distance test. Off, 39/39 failed, 171 of 5009 expected candidates across rebuilds. On, 39/39 passed, 4913/4913. The openings vary, do not compare scene totals across runs. Local Metal synthetic14.sh checked 48 dispatches from empty to full, 2853888 inputs, 131159 accepted, exact records and guards passed. Temporary diagnostics in work/run/veg13 only. Apply inst14.patch then oracle14.patch with DM_NVN_INST_LOG=1 for GPU checks. Remove both before a normal build.

- veg14race, both GPU fixes on, CPU frustum experiment off, two moving players 150cc Open VS Moo Moo Meadows. Frames 10200–16199, 59.8 fps, GPU/frame/submit 9.55/16.68/9.10 ms, footprint 11861 peak / 11853 last MiB. All 141 candidate rebuilds passed CPU checks (44717/44717 records). All 12000 view samples had matching counts. With smooth camera movement (<3 units/frame), at most two positions vanished and returned together within 240 frames in either view. This does not distinguish normal frustum exits from glitches.
- Compare against veg14ab on the same course, with different lighting, driver positions and diagnostics. Main-view 704-table counts before packing (veg14ab) vs after packing (veg14race). Per-player averages 25.1 / 25.1 → 35.0 / 35.2, zero-instance frames 135 / 108 → 0 / 0, drops of 10+ in one frame 30 / 26 → 0 / 0, largest single-frame drops 31 / 35 → 5 / 5. The old general scenery signal still showed 16 strict dips. No reason to turn on DM_MKW_SUBMESH_FRUSTUM. Rebuilt raw host without readbacks. Added a 59456-record bound after the race and repeated the synthetic test with an extra threadgroup, guards passed. User confirmed trees stopped glitching and the picture looks normal. Both fixes were subsequently enabled in the game settings and installed. No 3P/4P tests of these switches yet.

- User picture check run-20261214-175653 logged the ordered reset, window latency 1, 59.8 fps from frame 9000, 10567 MiB last. Auto fullscreen verified by reading the two current NSScreen refresh intervals using the front_mac.m predicate. Built-in Retina chooses borderless and external fixed 60 Hz chooses native. No new native ProMotion test. At the time of this check, display mode still defaulted to Window.

### Ideas not done yet

- 4-player: CPU submit cost (10,000 draws) and memory after 10 minutes are the limits (see "Next work" above).
- Performance mode's reflection chain costs about 4 ms on the Mac for no known reason.

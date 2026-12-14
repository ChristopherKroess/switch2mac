# switch2mac · Mario Kart World on Apple silicon

**Build a native Mac app from your own copy of Mario Kart World 1.8.0.** Double-click to play, connect up to four controllers and race on the same screen. The game’s ARM64 code runs directly on Apple silicon, with graphics translated to Metal.

[Quick start](#quick-start) · [Performance](#performance) · [Controls](#controls-and-settings) · [Compatibility](#compatibility) · [Changelog](CHANGELOG.md)

> Independent, unofficial project. Bring your own lawfully obtained, extracted game files. This repository provides build tools and source code. It does not supply the game, keys or a downloadable game app. [Read the usage and rights notes](LEGAL.md).

## Why this fork

- **Split screen comes first.** On an M4 Pro, two-player racing went from 40.1 to 59.8 fps in comparable 12-minute tests. Four-player VS averaged 30.6 fps over 50 minutes.
- **Fullscreen chooses the right mode for the display.** The app starts borderless on ProMotion and uses native macOS fullscreen on fixed-rate monitors. Switch back to a window whenever you like.
- **Trees stay in view.** This fork fixes two GPU timing issues that could make groups of plants disappear. The fix passed a visual check on 1.8.0.
- **Controllers can drop out and reconnect.** A Joy-Con pair stays together by default. Split it into two players in the game settings, with separate rumble for each half.
- **Six everyday controls.** Change the display, overlay, performance mode, Joy-Con split, rumble and rumble strength. Advanced tuning and test tools stay tucked away until needed.

## Quick start

### Before you build

| You need | Details |
|---|---|
| Mac | Apple silicon, macOS 26.6 or later. We tested 1.8.0 on an M4 Pro with 24 GB of unified memory. |
| Tools | Xcode and its command line tools, the Metal Toolchain in Xcode → Settings → Components, [Python 3.12+](https://www.python.org/downloads/macos/) and the [.NET 10 SDK](https://dotnet.microsoft.com/download/dotnet/10.0) |
| Storage | Allow about 50 GB free during the build. The game image alone is about 22 GB. |
| Game | Your own extracted **1.8.0** folder containing matching `exefs/` and `romfs/` directories from that update. The build also recognizes a `base/` directory containing both. |

### Build and play

Run these commands in Terminal. Replace the example path with the folder containing both game directories.

```bash
git clone https://github.com/ChristopherKroess/switch2mac.git
cd switch2mac
./switch2mac.py setup
```

Check the output for missing tools before building. The first shader compilation can take 10–20 minutes and use all CPU cores.

```bash
./switch2mac.py build "/path/to/your/extracted-game" && ./switch2mac.py install
```

1. Open **Applications → Mario Kart World**. Installation replaces an earlier copy. The first macOS scan can take 1–3 minutes without a window or Dock icon. Launch once and wait for the pipeline preparation screen.
2. For local multiplayer, connect your controllers in macOS, then choose **Multiplayer** in the game. Press **2** to adjust settings.

The app is locally signed and has not been notarized. Game files and build outputs stay on your Mac. Keep the finished app and the entire `work/` folder private.

## Performance

![Four-player VS Race on an M4 Pro over 50 minutes. Mean frame rate was 30.6 fps. Memory footprint rose from 11.4 GiB to 13.1 GiB and levelled off near the end.](docs/split-screen.svg)

Measurements for **1.8.0 at 2560 × 1440** on an M4 Pro with 24 GB, macOS 27 and performance mode enabled. These are separate runs with different courses.

| Players | Mean fps | Test |
|---|---:|---|
| 1 | 59.5 | Short single-player time trial |
| 2 | 59.8 | 6,000 frames on Moo Moo Meadows with both vegetation fixes |
| 3 | 30.4 | Four minutes, including the fourth spectator view |
| 4 | 30.6 | 50 minutes of VS racing with all four karts driving |

The chart shows 304 consecutive 300-frame samples, including course changes. The four-player process peaked at **13.42 GiB** according to macOS. System swap usage still rose by about 4.7 GiB. Three- and four-player benchmarks predate the vegetation fixes. Results vary by course, display and available memory. [Test details, limitations and individual off switches](games/mario-kart-world/README.md#split-screen-performance-on-180)

## Controls and settings

| Action | Key or setting |
|---|---|
| Cycle compact, detailed and hidden performance overlay | **1** |
| Open settings / close settings | **2** / **Esc** |
| Toggle fullscreen | **Control + Command + F** or the green window button |
| Move / D-pad | **WASD** / **arrow keys** |
| A, B, X, Y / L, R / ZL, ZR | **J K U I** / **Q E** / **L R** |
| Plus, minus / stick presses | **Return, Tab** / **F, G** |
| Quit | **Command + Q** |

Controller buttons follow Nintendo positions. On an Xbox controller, **B confirms** and **A goes back**. Hold split Joy-Con halves sideways. Motion controls are unavailable while split.

**Play** and **Controls** show everyday choices first. Expand **Advanced settings**, **Advanced controls** or **Testing & diagnostics** for more. A change count shows which groups have overrides. Display mode, the overlay and Joy-Con splitting apply immediately. Restart for other changes.

To restore the recommended defaults, hold **Option** while opening the app, then choose **Reset** and **Play**. Performance mode skips one reflection update. Turn it off for full reflections.

## Compatibility

| Mario Kart World version | Status |
|---|---|
| **1.8.0 · recommended** | Tested on this fork in menus and one- through four-player races |
| 1.0.0 · legacy | Its build ID remains recognized. Earlier builds were tested on M1 Max. This revision has not been retested on 1.0.0. |
| Other versions | Unsupported. The build stops on an unknown build ID. |

The app displays the version detected from your game files. See [the game profile](games/mario-kart-world/README.md) for known issues, including distant shadows, lighting and occasional first-use stutter.

## Troubleshooting

<details>
<summary>Missing graphics or a stutter in a new area</summary>

The app saves new shaders locally. After quitting the game, run the following from the project directory to incorporate new captures.

```bash
./switch2mac.py refresh && ./switch2mac.py install
```

If refresh finds nothing new, the command skips installation. If the ground or water looks wrong, try switching off **Sparse render targets** in Advanced settings and restart.

</details>

<details>
<summary>Save data, logs and local testing</summary>

- Saves live in `~/Library/Application Support/nxnative/0400C3F00006E000/save`.
- The app log is `~/Library/Logs/nxnative/0400C3F00006E000.log`.
- `./switch2mac.py run` starts the local development build without saved launcher preferences. Use `./switch2mac.py run --print` to check effective settings without launching.
- For a windowed test, run `./switch2mac.py run DM_FULLSCREEN=0`.

</details>

## Help test more Macs

If this fork helped you get a race running, **star the repository** to help other Mac players find it. A useful performance report includes the Mac model, memory, macOS version, game version, player count, course, frame rate and peak footprint. Share only the relevant measurements and redacted error messages. Keep game content, screenshots, full logs, personal paths and saves out of public reports.

Pull requests are welcome. For pipeline coverage, run `./tools/pipelines.py new` after playing and review the generated table of keys and settings before submitting it. See [the porting guide](docs/porting.md), [technical notes](docs/mario-kart-world.md) and [contributor instructions](AGENTS.md).

## Credits and licensing

This fork builds on [andrea-depasquale/switch2mac](https://github.com/andrea-depasquale/switch2mac), the original work by azmasm, [nxnative](https://github.com/seedds/nxnative) by seedds, and Switch 2 work by potentialad9091. The shader tools incorporate Eglantine and Ryujinx work. MacNativeGames inspired the shared pipeline list and settings design.

See [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md) for the MIT terms, the [GPL-3.0-or-later shader tool](nxnative/dm/gfx/tools/nx2_lower/COPYING) and third-party licenses. Nintendo, Nintendo Switch 2 and Mario Kart are trademarks of Nintendo. This independent project has no affiliation with or endorsement from Nintendo.

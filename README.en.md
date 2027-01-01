# PiPie

<p align="left">
  <a href="https://github.com/lifeFxxker/pipie/releases"><img src="https://img.shields.io/github/v/release/lifeFxxker/pipie?color=black&label=release" alt="Release"></a>
  <img src="https://img.shields.io/badge/platform-Windows%2010%2F11%20x64-1f1f1f" alt="Platform">
  <img src="https://img.shields.io/badge/language-Rust-1f1f1f" alt="Rust">
  <img src="https://img.shields.io/badge/license-MIT-1f1f1f" alt="License">
</p>

**English · [简体中文](README.md)**

A cursor-centred radial launcher for Windows. Hold the upper side button and the ring opens at the pointer; hover an app and its windows fan out beside it, with live previews. Clipboard history, sticky notes and a full-disk search ride on the same ring. One file, no runtime, no installer.

## Demo

![Interaction demo](design/preview-demo.gif)

Hover an app to fan out its windows; drag an inner-ring icon to reorder.

## Resource usage

Measured on Windows 11 (build 26200), i3-12100F (4C/8T), 16 GB RAM, release build of `PiPie.exe` (3.6 MB).

| State | CPU | Memory (Task Manager "Memory" column) | Commit | Handles | Threads |
| --- | --- | --- | --- | --- | --- |
| Idle (tray only, v1.4.1) | 0.01% | 1.9 MB | 30.2 MB | 628 | 15 |
| After the search card maps the full index (v1.4.1) | — | 3.4 MB | 4.2 MB | — | — |
| Ring open (5 s average) | 2.15% | 4.9 MB | 13.1 MB | 366 | 12 |

- CPU is a share of the whole machine, not of one core.
- The "Memory" column is **private working set** (`WorkingSetPrivate`), the number Task Manager shows by default. The filename index (890k entries, 97 MB here) and the body index (30 MB) are memory-mapped read-only, so they do not count toward it — the column stays at a few MB no matter how large the index grows.
- Idle keeps the mapping of the full-disk index plus **one** directory-watch thread (an I/O completion port that drains change events for all ~90 watched roots). Before 1.4.1 this was one thread per root, and the thread stacks alone pushed commit past 60 MB.
- The ring-open row is from v1.0.2 (the 745 KB build) and is only an order-of-magnitude reference.
- The 2% while open comes from software rendering and sampling the desktop behind the glass — frames are redrawn continuously.

## Features

- **Opens at the pointer** — no travelling to a screen corner.
- **Two rings** — apps on the inner ring, their open windows as capsules on the outer ring, hugging the app instead of scattering around the circle.
- **Live window previews** — DWM thumbnails, including the last frame of a minimised window. Not screenshots.
- **Drag to pin** — shortcuts, `.exe` files, folders and files can be dropped on the inner ring; reorder, rename and remove in the same view.
- **Up to 50 apps** — the inner ring shows 12 at a time; scroll the wheel to keep going, tiles cross-fade at the seam.
- **Clipboard history** — text, images and files; click one to put it back on the clipboard. Number keys pick directly, the wheel pages, and it searches.
- **Sticky notes** — multi-page Markdown notes with todos, bold, lists, rules and inline images; undo/redo, and IME typing just works.
- **Full-disk search** — a built-in filename index; pinyin initials work. Results come in a four-column table you can multi-select, sort by column and reveal in Explorer.
- **File preview** — Markdown, Word, PDF and images open on the right side of the results, no external app needed.
- **A talking centre avatar** — every hint comes out of its speech bubble, and it gets nervous when you drag a tile toward the edge. Click it to dress it up (34 hats, glasses and blush, stackable) or drop in your own image or GIF.
- **One file, no dependencies** — a 3.6 MB `PiPie.exe`. No .NET, no runtime.
- **Several ways to summon, separate side buttons** — upper side button by default; middle button and long right-press each have their own toggle and can be enabled together; a custom trigger can record a key combo or the lower side button. The lower side button is left untouched for other apps by default.
- **Fly-out open animations** — new windows and the clipboard, notes and search cards fly out from the clicked tile and settle into place (Genie / Shatter / Origami / Blinds, or off). Opening a URL switches to its existing browser tab if one is already open, instead of spawning extra windows.

## Screenshots

| Inner ring | Outer ring — windows of one app |
| :---: | :---: |
| ![Inner ring](design/preview-ring.png) | ![Outer ring](design/preview-chips.png) |
| Running apps get a dot under their icon. | Hover an app and its windows fan out as capsules beside it. |

| Live preview | Settings |
| :---: | :---: |
| ![Live preview](design/preview-live.png) | ![Settings](design/preview-apps.png) |
| Hover a capsule for a live DWM thumbnail. | Flat, paper-like preferences. |

> The binary is unsigned; SmartScreen will ask for "More info → Run anyway" on first launch. Download only from this repository's Releases.

## Install

Grab `pipie-vX.Y.Z-win64.zip` from [Releases](https://github.com/lifeFxxker/pipie/releases), extract anywhere, run `PiPie.exe`. Nothing to install.

### Build from source

You need Windows 10/11 x64, [Rust](https://rustup.rs/), the MSVC toolchain (`winget install Microsoft.VisualStudio.BuildTools`) and the Windows SDK (used to embed the icon; skipped if missing).

```bash
cargo build --release      # -> target/release/PiPie.exe
python package.py          # -> dist/pipie-v<version>-win64.zip
```

> **Do not change `lto = "thin"` in `Cargo.toml`.** With fat LTO (`"true"`) the current toolchain miscompiles this project's `unsafe` FFI and the app dies on startup (`0xC0000409`).

## Usage

- **Summon (upper side button)** — hold it to pop the ring open at the pointer; drag onto an icon or capsule and release to launch, or release in place to dismiss. `Esc` or clicking empty space also cancels.
- **Summon (middle / right button)** — a short click of the middle button opens the ring and keeps it open for left-click selection (click the middle button again or press `Esc` to close); holding the middle button and dragging onto an icon also launches on release. A long right-press opens the ring for left-click selection. All three are toggled independently under Settings → Interaction → Summon.
- **Side-button split** — the upper side button (X2) summons PiPie while the lower side button (X1) is passed straight through to browser Back or other apps' hotkeys. To use the lower button for summoning too, record it under Custom.
- **Pin** — drag a shortcut, `.exe`, folder or file onto an inner-ring tile.
- **Adopt a window** — drag a window onto the ring to attach it to its app.
- **Preview** — hover an app to fan out its windows; hover a capsule for a live thumbnail.
- **Scroll** — once there are more apps than one screen, the wheel moves the inner ring, one tile per notch.
- **Cards** — the built-in Clipboard, Notes and Search tiles open their cards; `Esc` or a click outside closes them. `Enter` previews a search result, `Ctrl+Enter` always does.
- **Dress-up** — click the centre avatar and the inner ring turns into decorations; click once to wear, again to take off.
- **Settings** — right-click the tray icon → Settings.

## Configuration

`%APPDATA%\PiPie\settings.ini`, created on first run; normally edited through the settings page. Logs go to `%LOCALAPPDATA%\PiPie\logs\`. Upgrading from the old Pigo build copies the legacy config automatically on first launch.

## License

[MIT](LICENSE). Use it, modify it, redistribute it, sell it — including in closed-source products — as long as you keep the copyright and permission notice.
If paid services are added later, the client stays open source; see [LICENSING.md](LICENSING.md) for the boundary.

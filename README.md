<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/wav_combiner-dark.jpeg">
  <source media="(prefers-color-scheme: light)" srcset="assets/wav_combiner-light.jpeg">
  <img src="assets/wav_combiner-light.jpeg" alt="(正 Code Guy) JingCodeGuy WAV Combiner banner">
</picture>

[廣東話（繁體中文）](README.zh-HK.md)

# WAV Combiner

**Join WAV recordings into one file without re-encoding.** Your audio stays on your computer.

Install Python once. The first launch needs internet access to install the required package. After that, just double-click the launcher. No Conda, Homebrew, or `winget` needed.

<!-- Keep the language switch separate from the centered section navigation in both READMEs. -->
<p align="center">
  <a href="#why-i-made-this">Why I made this</a> ·
  <a href="#install-on-macos">Install on macOS</a> ·
  <a href="#install-on-windows">Install on Windows</a> ·
  <a href="#join-recordings">Join recordings</a> ·
  <a href="#what-we-tested">What we tested</a> ·
  <a href="#troubleshooting">Troubleshooting</a>
</p>

## Why I made this

A Thai friend helps organize recordings of a monk’s Dhamma talks at a temple. The wireless recorder splits the audio into 256 MB files, which makes the talks awkward to edit. I made WAV Combiner so my friend could put the recordings back together before editing them.

My friend isn’t very proficient with computers, so I kept it to two steps: add the recordings and change the order if needed, then combine and save. No commands to type.

### Using the source code

### Install on macOS

1. **Download Python.** On the [official macOS downloads page](https://www.python.org/downloads/macos/), choose a stable release's **macOS 64-bit universal2 installer** (`.pkg`). It works on Intel and Apple silicon Macs.
2. **Install Python.** Double-click the `.pkg`, then click **Continue** and **Install**. Enter your Mac password if prompted and click **Close** when installation finishes.
3. **Unzip WAV Combiner.** If you received a ZIP, double-click it first. In the extracted folder, make sure `wav_combiner.py` and `wav_combiner.command` are next to each other.
4. **Open it for the first time.** Double-click `wav_combiner.command`. A Terminal window is expected. Wait for the **WAV Combiner** window to open.
5. **Open it again anytime.** Double-click the same `.command` file and [add your recordings](#join-recordings).

### Install on Windows

1. **Download Python.** On the [official Windows downloads page](https://www.python.org/downloads/windows/), choose a stable release's **Windows installer** (`.exe`). To choose between **64-bit** (x64) and **ARM64**, check **Settings → System → About → System type**.
2. **Open the installer.** Double-click the `.exe` and tick **Add python.exe to PATH** on the first screen.
3. **Install Python.** Click **Install Now**. If you customize the installation, keep **tcl/tk and IDLE** selected. Click **Close** when you see **Setup was successful**.
4. **Unzip WAV Combiner.** If you received a ZIP, right-click it and choose **Extract All**. In the extracted folder, make sure `wav_combiner.py` and `wav_combiner.bat` are next to each other.
5. **Double-click `wav_combiner.bat`.** A black setup window is expected the first time. Wait for the **WAV Combiner** window to open. Use the same `.bat` file next time.

### Join recordings

1. **Add recordings.** Drag at least two `.wav` files, or a folder containing them, onto the list. You can also use **Add Files** or **Add Folder**. If needed, use **Move Up** or **Move Down** to change the order. Recordings are joined from top to bottom.
2. **Combine and save.** Click **Combine WAV Files…** and choose a location and a new filename. The default is `combined.wav`. Original files are left untouched, and existing files aren't overwritten.

Use uncompressed PCM WAVs recorded with the same settings: channel count (such as mono or stereo), sample rate (such as 44.1 kHz), and bit depth (such as 16-bit). The app writes a new WAV and doesn't carry over extras like cue points or tags. Keep the originals. The output limit is about 4 GB.

### What we tested

- **Apple M1 Max — macOS Tahoe 26.7.2 (25G332):** `wav_combiner.command` set up its Python environment and opened the app window. The standalone `.dmg` mounted and its `.app` opened. Local tests also checked that joining matching 8-, 16-, 24- and 32-bit PCM inputs preserved the sample bytes, that mismatched sample rates and truncated files were rejected without leaving a partial output, and that existing files weren't overwritten.
- **Windows 11 Arm in UTM:** The standalone Windows x64 `.exe` opened the app window under x64 emulation. The source launcher `wav_combiner.bat` hit a setup error with an existing `.venv`; the launcher was updated, but the updated version hasn't been retested there.

We haven't tested a full join through either standalone app's UI, or tested on macOS Sequoia, an Intel Mac, or a native Windows x64 PC.

### Troubleshooting

- **Windows says `The system cannot find the path specified`:** If you moved the tool from a Mac, copy only `wav_combiner.py` and `wav_combiner.bat` into a fresh folder on Windows. Don't copy `.venv`; the launcher creates it on that computer.
- **First-time setup failed:** Check your internet connection and try again. If it still fails, keep the full error message.
- **macOS says the launcher isn't executable:** Open Terminal, type `chmod +x` followed by a space, drag `wav_combiner.command` into Terminal, and press Return. Then double-click the launcher again. If macOS blocks it for security reasons, verify where you got it and follow [Apple's instructions](https://support.apple.com/102445).
- **Can't save to a USB drive or shared folder:** Save to a local drive first, then copy the finished WAV to the destination.

<details>
<summary>Optional on macOS: make an Automator app icon</summary>

In Automator, create an **Application** and add **Run Shell Script**. Set **Shell** to `/bin/zsh` and **Pass input** to **as arguments**. Replace the example path with the full path to your launcher, then save as `WAV Combiner.app`.

```zsh
"/path/to/wav_combiner.command" "$@"
```

</details>

## Releasing

See [Contributing and releasing](CONTRIBUTING.md) for when to pick and push a version tag.

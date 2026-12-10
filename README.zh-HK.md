<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/wav_combiner-dark.jpeg">
  <source media="(prefers-color-scheme: light)" srcset="assets/wav_combiner-light.jpeg">
  <img src="assets/wav_combiner-light.jpeg" alt="(正 Code Guy) JingCodeGuy WAV Combiner 橫幅">
</picture>

[English](README.md)

# WAV Combiner

**將幾段 WAV 錄音接成一個檔案，唔重新編碼。** 所有音訊都喺你部電腦處理。

第一次要裝一次官方 Python，並保持上網，等啟動檔自動設定。之後雙擊啟動檔就可以開，唔需要 Conda、Homebrew 或 `winget`。

<p align="center">
  <a href="#緣起">緣起</a> ·
  <a href="#macos-安裝">macOS 安裝</a> ·
  <a href="#windows-安裝">Windows 安裝</a> ·
  <a href="#點樣合併">點樣合併</a> ·
  <a href="#測試過啲乜">測試過啲乜</a> ·
  <a href="#常見問題">常見問題</a>
</p>

## 緣起

我有位泰國朋友喺寺廟幫手，負責整理師父開示嘅錄音。佢用嘅無線錄音裝置會將錄音切成一份份 256 MB 嘅檔案，剪接嗰陣要處理好多段，好唔方便。於是我就諗，不如整個小工具，畀佢剪接之前先將錄音接返埋一齊。

因為佢唔太熟電腦，我想將操作減到兩步：加錄音，有需要就調整次序；然後合併同儲存。成個過程唔使打指令。


## 使用原始碼安裝
### macOS 安裝

1. **下載 Python。** 去 [Python 官網 macOS 下載頁](https://www.python.org/downloads/macos/)，揀正式版嘅 **macOS 64-bit universal2 installer**（`.pkg`，Intel 同 Apple 晶片都用得）。
2. **安裝 Python。** 雙擊 `.pkg`，跟住撳 **Continue（繼續）** → **Install（安裝）**。Mac 要求時輸入密碼；見到安裝成功就撳 **Close（關閉）**。
3. **解壓工具。** 如果收到 ZIP，先雙擊解壓。打開解壓後嘅資料夾，確認 `wav_combiner.py` 同 `wav_combiner.command` 喺同一層。
4. **第一次開。** 雙擊 `wav_combiner.command`。見到 Terminal 視窗係正常，等佢裝好所需套件，直至 **WAV Combiner** 視窗出現。
5. **下次點開。** 再雙擊同一個 `wav_combiner.command`，然後[將錄音拖入視窗](#點樣合併)。

### Windows 安裝

1. **下載 Python。** 去 [Python 官網 Windows 下載頁](https://www.python.org/downloads/windows/)，揀正式版嘅 **Windows installer**（`.exe`）。一般 Intel／AMD 電腦揀 **64-bit**；如果唔肯定，去 **Settings → System → About → System type** 睇係 x64 定 ARM64，再揀對應版本。
2. **開安裝檔。** 雙擊下載好嘅 `.exe`，喺第一個畫面勾選 **Add python.exe to PATH**。
3. **完成安裝。** 撳 **Install Now**。如果揀自訂安裝，保留 **tcl/tk and IDLE**。見到 **Setup was successful** 就撳 **Close**。
4. **解壓工具。** 如果收到 ZIP，先右鍵揀 **Extract All（解壓縮全部）**。打開解壓後嘅資料夾，確認 `wav_combiner.py` 同 `wav_combiner.bat` 喺同一層。
5. **雙擊 `wav_combiner.bat`。** 第一次見到黑色視窗係正常，等佢裝好所需套件，直至 **WAV Combiner** 視窗出現。下次都係雙擊同一個檔案。

### 點樣合併

1. **加錄音。** 將至少兩個 `.wav` 檔或包含錄音嘅資料夾拖入視窗清單，亦可以撳 **Add Files** 或 **Add Folder**。想改次序就撳 **Move Up** 或 **Move Down**；程式會由上至下合併。
2. **合併同儲存。** 撳 **Combine WAV Files…**，揀儲存位置同新檔名（預設係 `combined.wav`）。原檔會保留，程式亦唔會覆寫已有檔案。

建議用同一部機、以相同設定錄製嘅未壓縮 PCM WAV：聲道數（例如單聲道或立體聲）、取樣率（例如 44.1 kHz）同位元深度（例如 16-bit）要一致。輸出係新 WAV，唔會保留 cue 點、標籤等附加資料；請保留原檔。輸出上限約 4 GB。

### 測試過啲乜

- **Apple M1 Max — macOS Tahoe 26.7.2（25G332）：** `wav_combiner.command` 成功設定 Python 環境同開啟程式視窗。獨立版 `.dmg` 成功掛載，入面嘅 `.app` 亦開到。本機另外測過合併設定一致嘅 8、16、24 同 32-bit PCM，確認音訊樣本逐位元組一致；取樣率唔同或檔案截斷會拒絕合併，唔留低未完成嘅輸出，亦唔會覆寫已有檔案。
- **UTM 入面嘅 Windows 11 Arm：** 獨立版 Windows x64 `.exe` 透過 x64 模擬成功開啟程式視窗。原始碼啟動檔 `wav_combiner.bat` 遇到已有 `.venv` 時曾經設定失敗；啟動檔已修改，但未喺嗰部虛擬機重試。

兩個獨立版都未試過由介面完成一次合併；亦未喺 macOS Sequoia、Intel Mac 或原生 Windows x64 電腦測試。

### 常見問題

- **Windows 顯示 `The system cannot find the path specified`？** 如果係由 Mac 搬過嚟，只複製 `wav_combiner.py` 同 `wav_combiner.bat` 去 Windows 嘅新資料夾，再雙擊 `.bat`。`.venv` 係啟動檔按電腦建立嘅環境，唔需要一齊複製。
- **第一次安裝套件失敗？** 確認部機有上網，再雙擊一次啟動檔。若停喺錯誤畫面，可以記低完整訊息方便排查。
- **macOS 話啟動檔冇執行權限？** 開 Terminal，輸入 `chmod +x` 再打一個空格，將 `wav_combiner.command` 從 Finder 拖入 Terminal，撳 Return，然後再雙擊檔案。如果係安全性封鎖，先確認檔案來源，再跟 [Apple 嘅開啟指引](https://support.apple.com/102445)。
- **儲存去 USB 手指或共享資料夾失敗？** 先儲存到電腦嘅本機磁碟，再將完成嘅 WAV 複製過去。

<details>
<summary>macOS 進階選項：整成 Automator App 圖示</summary>

開 Automator → 新增 **Application** → 加入 **Run Shell Script**。Shell 揀 `/bin/zsh`，**Pass input** 揀 **as arguments**。貼入以下一行，換成你部機上啟動檔嘅完整路徑，再儲存為 `WAV Combiner.app`。

```zsh
"/你的實際路徑/wav_combiner.command" "$@"
```

</details>

## 發佈版本

幾時揀版本同點樣推 tag，請睇[發佈步驟（英文）](CONTRIBUTING.md#cut-a-release)。

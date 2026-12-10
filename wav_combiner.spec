import os
import re
import sys


tag = os.environ.get("GITHUB_REF_NAME", "")
if not re.fullmatch(r"v[0-9]{1,5}\.[0-9]{1,5}\.[0-9]{1,5}", tag):
    raise SystemExit("Expected a release tag like v0.3.1 in GITHUB_REF_NAME.")

version = tag[1:]
version_parts = tuple(int(part) for part in version.split("."))
if any(part > 65535 for part in version_parts):
    raise SystemExit("Version components must fit the Windows version resource (0–65535).")

analysis = Analysis(["wav_combiner.py"])
pyz = PYZ(analysis.pure)

if sys.platform == "darwin":
    exe = EXE(pyz, analysis.scripts, exclude_binaries=True, name="WAV Combiner", console=False, upx=False)
    files = COLLECT(exe, analysis.binaries, analysis.datas, name="WAV Combiner", upx=False)
    app = BUNDLE(
        files,
        name="WAV Combiner.app",
        icon="assets/mac_icon.icns",
        bundle_identifier="com.simongcc.wavcombiner",
        version=version,
    )
elif sys.platform == "win32":
    from PyInstaller.utils.win32 import versioninfo

    windows_version = (*version_parts, 0)
    version_resource = versioninfo.VSVersionInfo(
        ffi=versioninfo.FixedFileInfo(filevers=windows_version, prodvers=windows_version),
        kids=[
            versioninfo.StringFileInfo([
                versioninfo.StringTable("040904b0", [
                    versioninfo.StringStruct("FileDescription", "WAV Combiner"),
                    versioninfo.StringStruct("FileVersion", version),
                    versioninfo.StringStruct("ProductName", "WAV Combiner"),
                    versioninfo.StringStruct("ProductVersion", version),
                ]),
            ]),
            versioninfo.VarFileInfo([versioninfo.VarStruct("Translation", [1033, 1200])]),
        ],
    )
    exe = EXE(
        pyz,
        analysis.scripts,
        analysis.binaries,
        analysis.datas,
        name="WAV-Combiner-Windows-x64",
        icon="assets/win_icon.ico",
        console=False,
        upx=False,
        version=version_resource,
    )
else:
    raise SystemExit("Release packaging is supported on macOS and Windows.")

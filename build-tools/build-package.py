import platform
import subprocess
import os
import itertools
import glob
import shutil
import sys
from pathlib import Path

PKG_BASE = os.fspath(Path(__file__).resolve().parents[1])
sys.path.insert(0, PKG_BASE)
os.chdir(PKG_BASE)

from kikakuka.kicad_cli import resolve_kicad_cli
from tools.package_dependencies import check_dependencies
from build_addon_archives import unresolved_link_placeholders

kicad_cli, _ = resolve_kicad_cli()
try:
    check_dependencies(kicad_cli)
except RuntimeError as error:
    sys.exit(str(error))

# Without Git symlink support these are text files holding the target path;
# PyInstaller silently drops them (e.g. cadhoc.kicad_compat) and the app
# fails at startup.
placeholders = unresolved_link_placeholders()
if placeholders:
    sys.exit(
        "Tracked symlinks are checked out as text placeholders and would be "
        "missing from the build:\n"
        + "\n".join(f"  {path.relative_to(PKG_BASE)}" for path in placeholders)
        + "\nRun tools\\materialize-symlinks.ps1 (or enable Git symlinks) "
        "and build again."
    )
if "--check-dependencies" in sys.argv[1:]:
    print("Build dependencies OK")
    sys.exit(0)

import PyInstaller.__main__
import kikit
kikit_base = os.path.dirname(kikit.__file__)

# Build the exact addon payloads embedded in this Kikakuka release without
# assuming that make(1) or zip(1) exists on the target packaging platform.
subprocess.run([
    sys.executable,
    os.path.join(PKG_BASE, "build-tools", "build_addon_archives.py"),
], cwd=PKG_BASE, check=True)
freekicad_runtime = os.path.join(PKG_BASE, "build", "freekicad-runtime")
shutil.rmtree(freekicad_runtime, ignore_errors=True)
shutil.unpack_archive(
    os.path.join(PKG_BASE, "build", "addons", "freekicad.zip"),
    freekicad_runtime,
)

# macOS
## brew install create-dmg
## xcrun notarytool store-credentials notarytool-creds  --apple-id your@apple.id --team-id "XXXXXXXXXX" --password "xxxx-xxxx-xxxx-xxxx"

create_dmg = False
codesign_identity = None

pyinstaller_args = []
create_dmg_args = []
if platform.system()=="Darwin":
    pyinstaller_args.extend(["--add-binary", f"/Applications/KiCad/KiCad.app/Contents/Frameworks/*.dylib:."])
    pyinstaller_args.extend(["--add-binary", f"/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/lib/*.dylib:."]) # for pygit2
    pyinstaller_args.extend(["-i", 'resources/icon.icns'])
    subprocess.run(["security", "find-identity", "-v", "-p", "codesigning"])
    codesign_identity = input("Enter the codesign identity \"Developer ID Application: XXXXXX (XXXXXXXXXX)\" (leave empty for no signing): ").strip()
    if codesign_identity:
        create_dmg_args.extend(["--codesign", codesign_identity])
        create_dmg_args.extend(["--notarize", "notarytool-creds"])
    create_dmg = True
else:
    pyinstaller_args.extend(["-i", 'resources/icon.ico'])

# KiKit's footprint library, primarily for mouse bites and fiducials
pyinstaller_args.extend(["--add-data", f"{os.path.join(kikit_base, 'resources', 'kikit.pretty')}:kikit.pretty"])

# Internal graphics-free placeholder used by BOM/CPL import.  The user-facing
# KiCad footprints live separately under kicad-addon/library/.
pyinstaller_args.extend([
    "--add-data",
    f"{os.path.join(PKG_BASE, 'resources', 'kikakuka-internal.pretty')}:kikakuka-internal.pretty",
])

# Offline installers managed from the Add-ons tab.
pyinstaller_args.extend([
    "--add-data",
    f"{os.path.join(PKG_BASE, 'build', 'addons')}:addons",
    "--add-data",
    f"{os.path.join(PKG_BASE, 'kikakuka', 'freecad_addon_installer.py')}:addons",
    "--add-data",
    f"{freekicad_runtime}:freekicad",
])

# pypdfium2 for differ
pyinstaller_args.extend(["--collect-all=pypdfium2_raw", "--collect-all=pypdfium2"])

# fix for pygit2
pyinstaller_args.extend(["--collect-all=pygit2"])

# Preserve distribution metadata used by the workspace title.
pyinstaller_args.extend(["--copy-metadata=kicad-python"])

print(pyinstaller_args)

PyInstaller.__main__.run([
    os.path.join(PKG_BASE, "kikakuka", "__main__.py"),
    "--name", "Kikakuka",
    "--onedir",
    "--noconfirm",
    "--windowed",
    "--add-data=resources/icon.ico:.",
    "--add-data=resources/icon.png:.",
    "--add-data=resources/fabplanner-icon.png:.",
    "--add-data=resources/differ-icon.png:.",
    "--add-data=resources/fabplanner-icon.ico:.",
    "--add-data=resources/differ-icon.ico:.",
    *pyinstaller_args
])

# kicad-cli for differ
if platform.system() == "Darwin":
    if os.path.exists(kicad_cli):
        shutil.copy(kicad_cli, "dist/Kikakuka.app/Contents/MacOS")
    else:
        print("KiCad CLI not found at", kicad_cli)
        exit(1)
    os.makedirs("dist/Kikakuka.app/Contents/PlugIns", exist_ok=True)
    shutil.copy("/Applications/KiCad/KiCad.app/Contents/PlugIns/_eeschema.kiface", "dist/Kikakuka.app/Contents/PlugIns")
    shutil.copy("/Applications/KiCad/KiCad.app/Contents/PlugIns/_pcbnew.kiface", "dist/Kikakuka.app/Contents/PlugIns")
    shutil.copytree("/Applications/KiCad/KiCad.app/Contents/PlugIns/sim", "dist/Kikakuka.app/Contents/PlugIns/sim")
elif platform.system() == "Windows":
    if os.path.exists(kicad_cli):
        kicad_bin = os.path.dirname(kicad_cli)
        kicad_dist_bin = "dist/Kikakuka/_internal/KiCad/bin"
        os.makedirs(kicad_dist_bin, exist_ok=True)
        shutil.copy(kicad_cli, kicad_dist_bin)
        for dll in glob.glob(os.path.join(kicad_bin, "*.dll")):
            shutil.copy(dll, kicad_dist_bin)
    else:
        print("KiCad CLI not found at", kicad_cli)
        exit(1)

elif platform.system() == "Linux":
    from tools.linux_appimage import build_appimage

    build_appimage(
        Path(PKG_BASE) / "dist/Kikakuka", Path(kicad_cli),
        Path(PKG_BASE) / "dist", Path(PKG_BASE) / "build/linux-tools",
    )

if codesign_identity:
    for path in itertools.chain(
        glob.glob("dist/Kikakuka.app/**/*.so", recursive=True),
        glob.glob("dist/Kikakuka.app/**/*.kiface", recursive=True),
        glob.glob("dist/Kikakuka.app/**/*.dylib", recursive=True),
        glob.glob("dist/Kikakuka.app/**/Python3", recursive=True),
        glob.glob("dist/Kikakuka.app/**/kicad-cli", recursive=True),
        ["dist/Kikakuka.app"],
    ):
        print("codesign", path)
        subprocess.run(["codesign",
            "--sign", codesign_identity,
            "--entitlements", "resources/entitlements.plist",
            "--timestamp",
            "--deep",
            str(path),
            "--force",
            "--options", "runtime"
        ])

if create_dmg:
    if os.path.exists("Kikakuka.dmg"):
        os.unlink("Kikakuka.dmg")
    subprocess.run([
        "create-dmg",
        "--volname", "Kikakuka",
        "--volicon", "resources/icon.icns",
        "--app-drop-link", "0", "0",
        *create_dmg_args,
        "Kikakuka.dmg", "dist/Kikakuka.app"
    ])
    if codesign_identity:
        subprocess.run(["spctl", "-a", "-t", "open", "--context", "context:primary-signature", "-v", "Kikakuka.dmg"])

"""Build the release and embedded addon ZIP archives."""

from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import xml.etree.ElementTree as ET
import zipfile


ROOT = Path(__file__).resolve().parents[1]


def _git_symlinks() -> dict[Path, str]:
    """Map Git-tracked symlinks to the targets recorded in the index."""
    if not (ROOT / ".git").exists():
        return {}
    git = ["git", "-c", f"safe.directory={ROOT.as_posix()}"]
    result = subprocess.run(
        [*git, "ls-files", "--stage", "-z"],
        cwd=ROOT, check=True, stdout=subprocess.PIPE,
    )
    entries = []
    for record in result.stdout.split(b"\0"):
        if record:
            metadata, name = record.split(b"\t", 1)
            mode, blob, _ = metadata.split()
            if mode == b"120000":
                entries.append((ROOT / name.decode("utf-8"), blob))
    if not entries:
        return {}
    blobs = subprocess.run(
        [*git, "cat-file", "--batch"],
        cwd=ROOT, check=True, stdout=subprocess.PIPE,
        input=b"".join(blob + b"\n" for _, blob in entries),
    ).stdout
    links = {}
    offset = 0
    for path, _ in entries:
        header_end = blobs.index(b"\n", offset)
        size = int(blobs[offset:header_end].split()[2])
        start = header_end + 1
        links[path] = blobs[start:start + size].decode("utf-8")
        offset = start + size + 1
    return links


def _placeholder_target(path: Path, links: dict[Path, str]) -> str | None:
    """Return the link target if path is Git's text stand-in for a symlink.

    A materialized copy (tools/materialize-symlinks.ps1) is a real file or
    directory whose content differs from the target, so it is used as-is.
    """
    target = links.get(path.absolute())
    if target is None or path.is_symlink() or not path.is_file():
        return None
    try:
        content = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None
    return target if content.rstrip("\r\n") == target.rstrip("\r\n") else None


def unresolved_link_placeholders() -> list[Path]:
    """Tracked symlinks checked out as text stand-ins instead of real content."""
    links = _git_symlinks()
    return sorted(path for path in links if _placeholder_target(path, links))


def _dereference(source: Path, links: dict[Path, str]) -> Path:
    seen = set()
    while True:
        if source.is_symlink():
            target = source.readlink()
        else:
            placeholder = _placeholder_target(source, links)
            if placeholder is None:
                break
            target = Path(placeholder)
        source = source.absolute()
        if source in seen:
            raise ValueError(f"Symlink cycle: {source}")
        seen.add(source)
        source = Path(os.path.abspath(source.parent / target))
    if not source.exists():
        raise FileNotFoundError(f"Missing archive source or symlink target: {source}")
    return source


def _json_version(path: Path) -> str:
    data = json.loads(path.read_text(encoding="utf-8"))
    return str(data["versions"][0]["version"])


def _freecad_version(path: Path) -> str:
    value = ET.parse(path).getroot().findtext("{*}version")
    if not value:
        raise ValueError(f"No version in {path}")
    return value.strip()


def _excluded(relative: Path) -> bool:
    return any(part in {".git", "__pycache__"} for part in relative.parts) or (
        relative.name == ".DS_Store" or relative.suffix == ".pyc"
    )


def _add_tree(
    archive: zipfile.ZipFile,
    source: Path,
    archive_root: Path = Path(),
    links: dict[Path, str] | None = None,
    overrides: set[Path] | None = None,
    ancestors: frozenset[Path] = frozenset(),
) -> None:
    """Store target contents, including Git's regular-file link placeholders."""
    links = _git_symlinks() if links is None else links
    source = _dereference(source, links)
    if source.is_dir():
        identity = source.resolve()
        if identity in ancestors:
            raise ValueError(f"Directory symlink cycle: {source}")
        for child in sorted(source.iterdir()):
            destination = archive_root / child.name
            if _excluded(destination) or destination in (overrides or set()):
                continue
            _add_tree(archive, child, destination, links, overrides,
                      ancestors | {identity})
    else:
        archive.write(source, archive_root.as_posix())


def _build_archive(
    output: Path,
    entries: list[tuple[Path, Path]],
    generated: dict[Path, str] | None = None,
) -> None:
    output.unlink(missing_ok=True)
    links = _git_symlinks()
    overrides = {destination for _, destination in entries}
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        for source, archive_path in entries:
            _add_tree(archive, source, archive_path, links, overrides)
        for archive_path, content in (generated or {}).items():
            archive.writestr(archive_path.as_posix(), content + "\n")


def build() -> list[Path]:
    library_version = _json_version(ROOT / "kicad-addon/library/metadata.json")
    plugin_version = _json_version(ROOT / "kicad-addon/plugin/metadata.json")
    freecad_version = _freecad_version(ROOT / "FreekiCAD/package.xml")

    library = ROOT / f"kikakuka-library-{library_version}.zip"
    plugin = ROOT / f"kikakuka-plugin-{plugin_version}.zip"
    freecad = ROOT / f"freekicad-{freecad_version}.zip"

    library_root = ROOT / "kicad-addon/library"
    _build_archive(
        library,
        [
            (library_root / "metadata.json", Path("metadata.json")),
            (library_root / "footprints", Path("footprints")),
            (library_root / "3dmodels", Path("3dmodels")),
            (library_root / "resources", Path("resources")),
        ],
        {Path("footprints/.kikakuka-version"): library_version},
    )

    plugin_root = ROOT / "kicad-addon/plugin"
    _build_archive(
        plugin,
        [
            (plugin_root / "metadata.json", Path("metadata.json")),
            (plugin_root / "plugins", Path("plugins")),
            (ROOT / "cadhoc", Path("plugins/cadhoc")),
            (plugin_root / "resources", Path("resources")),
        ],
        {Path("plugins/.kikakuka-version"): plugin_version},
    )

    _build_archive(freecad, [(ROOT / "FreekiCAD", Path())])

    embedded = ROOT / "build/addons"
    embedded.mkdir(parents=True, exist_ok=True)
    shutil.copy2(library, embedded / "kicad-library.zip")
    shutil.copy2(plugin, embedded / "kicad-plugin.zip")
    shutil.copy2(freecad, embedded / "freekicad.zip")
    return [library, plugin, freecad]


if __name__ == "__main__":
    for archive in build():
        print(archive)

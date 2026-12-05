#!/usr/bin/env python3
"""Read-only inventory checks for the declared scientific distribution formats.

No package code is imported or executed. Nested archives are hashed as opaque
files. This is a local integrity check, not authentication or scientific proof.
Code follows this project's existing BSD-3-Clause licence.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import zipfile

MANIFEST_NAMES = {"KIT_MANIFEST.json", "FILE_MANIFEST.json"}
DIGEST = re.compile(r"[0-9a-f]{64}\Z")


def safe_name(name: object, directory: bool = False) -> bool:
    if not isinstance(name, str) or not name or "\x00" in name:
        return False
    if "\\" in name or ":" in name or name.startswith("/"):
        return False
    if directory and name.endswith("/"):
        name = name[:-1]
    return bool(name) and all(part not in {"", ".", ".."} for part in name.split("/"))


def unique_json_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


class Inventory:
    def __init__(self, path: Path):
        self.path = path
        self.files = {}
        self.issues = []
        self.archive = None
        self.kind = "directory"
        self.prefix = ""
        self.digests = {}
        if path.is_symlink():
            self.issue(".", "symlink input")
        elif path.is_dir():
            self._directory(path.resolve())
        elif path.is_file():
            self.kind = "ZIP archive"
            self._zip(path)
        else:
            self.issue(".", "input is not a regular file or directory")
        for name in sorted(self.files):
            parts = name.split("/")
            for i in range(1, len(parts)):
                if "/".join(parts[:i]) in self.files:
                    self.issue(name, "file/directory path collision")

    def issue(self, path, reason):
        self.issues.append({"path": str(path), "reason": reason})

    def _directory(self, root):
        def on_error(error):
            self.issue(".", f"directory traversal failed: {type(error).__name__}")
        for current, dirs, names in os.walk(root, followlinks=False, onerror=on_error):
            base = Path(current)
            for name in list(dirs):
                child = base / name
                rel = child.relative_to(root).as_posix()
                if child.is_symlink():
                    self.issue(rel, "symlink directory")
                    dirs.remove(name)
                elif not safe_name(rel):
                    self.issue(rel, "unsafe directory path")
                    dirs.remove(name)
            for name in names:
                child = base / name
                rel = child.relative_to(root).as_posix()
                if not safe_name(rel):
                    self.issue(rel, "unsafe file path")
                    continue
                try:
                    mode = child.lstat().st_mode
                except OSError as error:
                    self.issue(rel, f"cannot stat file: {type(error).__name__}")
                    continue
                if stat.S_ISLNK(mode):
                    self.issue(rel, "symlink file")
                elif not stat.S_ISREG(mode):
                    self.issue(rel, "non-regular file")
                else:
                    self.files[rel] = child

    def _zip(self, path):
        try:
            self.archive = zipfile.ZipFile(path)
            infos = self.archive.infolist()
        except (OSError, zipfile.BadZipFile) as error:
            self.issue(".", f"cannot read ZIP: {type(error).__name__}")
            return
        counts = Counter(info.filename for info in infos)
        for name, count in counts.items():
            if count > 1:
                self.issue(name, "duplicate ZIP member")
        candidates = [info.filename for info in infos
                      if not info.is_dir() and safe_name(info.filename)
                      and info.filename.split("/")[-1] in MANIFEST_NAMES
                      and len(info.filename.split("/")) <= 2]
        if len(candidates) != 1:
            self.issue(".", "expected exactly one root or single-folder manifest")
            return
        chosen = candidates[0]
        self.prefix = chosen[:-len(chosen.split("/")[-1])]
        for info in infos:
            name = info.filename
            if not safe_name(name, directory=info.is_dir()):
                self.issue(name, "unsafe ZIP member path")
                continue
            mode = info.external_attr >> 16
            if stat.S_ISLNK(mode):
                self.issue(name, "symlink ZIP member")
                continue
            if stat.S_IFMT(mode) not in {0, stat.S_IFREG, stat.S_IFDIR}:
                self.issue(name, "non-regular ZIP member")
                continue
            if not name.startswith(self.prefix):
                self.issue(name, "member outside declared package root")
                continue
            rel = name[len(self.prefix):]
            if not rel and info.is_dir():
                continue
            if info.is_dir():
                continue
            if not safe_name(rel):
                self.issue(name, "unsafe relative ZIP member path")
                continue
            if counts[name] == 1:
                self.files[rel] = info

    def read(self, name):
        item = self.files[name]
        if self.archive is not None:
            return self.archive.read(item)
        return item.read_bytes()

    def digest(self, name):
        if name not in self.digests:
            item = self.files[name]
            stream = self.archive.open(item) if self.archive is not None else item.open("rb")
            with stream:
                digest = hashlib.sha256()
                size = 0
                for block in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(block)
                    size += len(block)
            self.digests[name] = (size, digest.hexdigest())
        return self.digests[name]

    def close(self):
        if self.archive is not None:
            self.archive.close()


def verify(path: Path):
    inventory = Inventory(path)
    report = {
        "input": str(path),
        "status": "FAIL",
        "scope": "All regular files in the declared package root; empty directories are not manifested. Nested archives are opaque hashed files.",
        "limits": ["No package code is executed", "No authenticity or scientific correctness claim", "No recursive semantic audit of nested archives"],
        "input_kind": inventory.kind,
        "declared_root_prefix": inventory.prefix,
        "files_observed": len(inventory.files),
        "manifest_files_checked": 0,
        "checksum_files_checked": 0,
        "failures": inventory.issues,
    }
    try:
        manifests = sorted(MANIFEST_NAMES & set(inventory.files))
        if len(manifests) != 1:
            inventory.issue(".", "exactly one recognised root manifest is required")
            return report
        manifest_name = manifests[0]
        report["manifest"] = manifest_name
        try:
            manifest = json.loads(inventory.read(manifest_name).decode("utf-8"), object_pairs_hook=unique_json_pairs)
        except (ValueError, UnicodeError, OSError, zipfile.BadZipFile) as error:
            inventory.issue(manifest_name, f"invalid or unreadable manifest: {type(error).__name__}")
            return report
        if not isinstance(manifest, dict) or not isinstance(manifest.get("files"), list):
            inventory.issue(manifest_name, "manifest must be an object with a files list")
            return report
        excluded = {manifest_name}
        if manifest_name == "KIT_MANIFEST.json":
            excluded.add("SHA256SUMS.txt")
        report["declared_inventory_exclusions"] = sorted(excluded)
        entries = {}
        for entry in manifest["files"]:
            if not isinstance(entry, dict):
                inventory.issue(manifest_name, "non-object manifest entry")
                continue
            name = entry.get("path")
            if not safe_name(name):
                inventory.issue(name, "unsafe manifest path")
                continue
            if name in excluded:
                inventory.issue(name, "self-referential or excluded manifest entry")
                continue
            if name in entries:
                inventory.issue(name, "duplicate manifest path")
                continue
            size, digest = entry.get("bytes"), entry.get("sha256")
            if type(size) is not int or size < 0 or not isinstance(digest, str) or not DIGEST.fullmatch(digest):
                inventory.issue(name, "invalid manifest size or SHA-256")
                continue
            entries[name] = (size, digest)
        expected = set(entries) | excluded
        actual = set(inventory.files)
        for name in sorted(expected - actual):
            inventory.issue(name, "missing file")
        for name in sorted(actual - expected):
            inventory.issue(name, "unexpected file")
        for name, expected_digest in entries.items():
            if name not in inventory.files:
                continue
            try:
                observed = inventory.digest(name)
                report["manifest_files_checked"] += 1
                if observed != expected_digest:
                    inventory.issue(name, "size or SHA-256 mismatch")
            except (OSError, zipfile.BadZipFile, RuntimeError) as error:
                inventory.issue(name, f"cannot hash member: {type(error).__name__}")
        if manifest_name == "KIT_MANIFEST.json" and "SHA256SUMS.txt" in inventory.files:
            checksums = {}
            try:
                lines = inventory.read("SHA256SUMS.txt").decode("utf-8").splitlines()
                for line in lines:
                    match = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
                    if not match or not safe_name(match.group(2)):
                        inventory.issue("SHA256SUMS.txt", "invalid checksum line or unsafe checksum path")
                        continue
                    digest, name = match.groups()
                    if name in checksums:
                        inventory.issue(name, "duplicate checksum path")
                    checksums[name] = digest
                checksum_expected = set(entries) | {manifest_name}
                if set(checksums) != checksum_expected:
                    inventory.issue("SHA256SUMS.txt", "checksum inventory mismatch")
                for name, expected_digest in checksums.items():
                    if name in inventory.files:
                        report["checksum_files_checked"] += 1
                        if inventory.digest(name)[1] != expected_digest:
                            inventory.issue(name, "checksum-list SHA-256 mismatch")
            except (ValueError, UnicodeError, OSError, zipfile.BadZipFile, RuntimeError) as error:
                inventory.issue("SHA256SUMS.txt", f"unreadable checksum list: {type(error).__name__}")
        report["status"] = "PASS" if not inventory.issues else "FAIL"
        return report
    finally:
        inventory.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="distribution ZIP or extracted package root")
    args = parser.parse_args(argv)
    try:
        report = verify(args.path)
    except (OSError, ValueError, zipfile.BadZipFile, RuntimeError) as error:
        report = {"input": str(args.path), "status": "FAIL", "failures": [{"path": ".", "reason": f"unhandled input error: {type(error).__name__}"}]}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())

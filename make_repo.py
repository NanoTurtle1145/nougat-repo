#!/usr/bin/env python3
"""Regenerate the flat APT index (Packages / Packages.gz / Release) for this repo."""
import gzip, hashlib, os, subprocess, sys
from datetime import datetime, timezone

BASE = "https://nanoturtle1145.github.io/nougat-repo"
DEB_DIR = "debs"
FIELDS = ["Package", "Name", "Version", "Architecture", "Description", "Section",
          "Maintainer", "Author", "Depends", "Installed-Size", "Tag"]

def deb_field(path, key):
    try:
        out = subprocess.check_output(["dpkg-deb", "-f", path, key], text=True).strip()
        return out
    except subprocess.CalledProcessError:
        return ""

def build_stanza(path):
    size = os.path.getsize(path)
    with open(path, "rb") as fh:
        data = fh.read()
    lines = []
    for key in FIELDS:
        value = deb_field(path, key)
        if value:
            lines.append(f"{key}: {value}")
    lines.append(f"Filename: {path}")
    lines.append(f"Size: {size}")
    lines.append(f"MD5sum: {hashlib.md5(data).hexdigest()}")
    lines.append(f"SHA256: {hashlib.sha256(data).hexdigest()}")
    lines.append(f"Icon: {BASE}/CydiaIcon.png")
    lines.append(f"Depiction: {BASE}/depic/nougat.html")
    return "\n".join(lines) + "\n"

def main():
    debs = sorted(p for p in os.listdir(DEB_DIR) if p.endswith(".deb"))
    if not debs:
        sys.exit("no debs found in ./debs")
    stanzas = [build_stanza(os.path.join(DEB_DIR, d)) for d in debs]
    packages = "\n".join(stanzas)
    with open("Packages", "w") as fh:
        fh.write(packages)
    with open("Packages.gz", "wb") as fh:
        with gzip.GzipFile(fileobj=fh, mode="wb", mtime=0) as gz:
            gz.write(packages.encode())

    def digest(path, algo):
        h = hashlib.new(algo)
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(65536), b""):
                h.update(chunk)
        return h.hexdigest()

    release = f"""Origin: NanoTurtle's Jailbreak Repo
Label: NanoTurtle
Suite: stable
Version: 1.0
Codename: ios
Architectures: iphoneos-arm iphoneos-arm64
Components: main
Description: Nougat (Android notification shade) for iOS 15
Date: {datetime.now(timezone.utc).strftime('%a, %d %b %Y %H:%M:%S UTC')}
MD5Sum:
 {digest('Packages','md5')} {os.path.getsize('Packages')} Packages
 {digest('Packages.gz','md5')} {os.path.getsize('Packages.gz')} Packages.gz
SHA256:
 {digest('Packages','sha256')} {os.path.getsize('Packages')} Packages
 {digest('Packages.gz','sha256')} {os.path.getsize('Packages.gz')} Packages.gz
"""
    with open("Release", "w") as fh:
        fh.write(release)
    print(f"indexed {len(debs)} package(s)")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Index the Joy HTML sprite table against its companion PNG archive."""
import argparse
import json
import math
import os
from pathlib import Path
import re
import struct
import tempfile
from html.parser import HTMLParser
from zipfile import BadZipFile, ZipFile


class DimensionsTable(HTMLParser):
    def __init__(self):
        super().__init__()
        self.inside = False
        self.count = 0
        self.row = None
        self.cell = None
        self.rows = []

    def handle_starttag(self, tag, attrs):
        if tag == "table" and dict(attrs).get("id") == "sprite-dimensions":
            self.inside = True
            self.count += 1
        if self.inside and tag == "tr":
            self.row = []
        if self.row is not None and tag == "td":
            self.cell = []

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag == "td" and self.cell is not None:
            self.row.append("".join(self.cell).strip())
            self.cell = None
        if tag == "tr" and self.row is not None:
            if self.row:
                self.rows.append(self.row)
            self.row = None
        if tag == "table":
            self.inside = False


def pixel_size(value):
    match = re.fullmatch(r"(\d+)\s*[×x]\s*(\d+)", value)
    if not match:
        raise ValueError(f"Invalid dimensions: {value!r}")
    dims = [int(part) for part in match.groups()]
    if min(dims) <= 0:
        raise ValueError(f"Nonpositive dimensions: {value!r}")
    return dims


def read_png_size(archive, member):
    with archive.open(member) as stream:
        header = stream.read(24)
    if len(header) != 24 or header[:16] != b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR":
        raise ValueError(f"Invalid PNG header: {member}")
    return list(struct.unpack(">II", header[16:24]))


def build_index(html, archive_path):
    parser = DimensionsTable()
    parser.feed(html.read_text(encoding="utf-8-sig"))
    parser.close()
    if parser.count != 1 or not parser.rows:
        raise ValueError("Expected one populated HTML table with id sprite-dimensions")

    bundles = {}
    with ZipFile(archive_path) as archive:
        members = [m.filename for m in archive.infolist() if m.filename.lower().endswith(".png")]
        remaining = set(members)
        if len(remaining) != len(members):
            raise ValueError("Duplicate PNG paths in archive")
        for number, row in enumerate(parser.rows, start=1):
            if len(row) != 6:
                raise ValueError(f"Expected six columns at data row {number}")
            bundle, name, png_size, rect_size, ppu_text, path_id = row
            if not bundle or not name or "/" in bundle + name or not re.fullmatch(r"-?\d+", path_id):
                raise ValueError(f"Invalid sprite identity at data row {number}")
            member = f"{bundle}/{name}__{path_id}.png"
            if member not in remaining:
                raise ValueError(f"Missing PNG or repeated table row: {member}")
            remaining.remove(member)
            size = pixel_size(png_size)
            if read_png_size(archive, member) != size:
                raise ValueError(f"PNG dimensions differ from HTML: {member}")
            ppu = float(ppu_text)
            if ppu <= 0 or not math.isfinite(ppu):
                raise ValueError(f"Invalid PPU at data row {number}")
            by_id = bundles.setdefault(bundle, {}).setdefault(name, {})
            by_id[path_id] = {
                "member": member,
                "png_px": size,
                "sprite_rect_px": pixel_size(rect_size),
                "ppu": ppu,
                "trim_offset_px": None,
            }
        if remaining:
            raise ValueError(f"{len(remaining)} PNG(s) absent from HTML, including {min(remaining)}")
        corrupt_member = archive.testzip()
        if corrupt_member:
            raise ValueError(f"Corrupt archive member: {corrupt_member}")

    return {
        "schema_version": 1,
        "source_html": html.name,
        "source_zip": archive_path.name,
        "sprite_count": len(parser.rows),
        "bundle_count": len(bundles),
        "bundles": bundles,
    }


def write_new(index, output):
    # Publish only a complete index, including when two invocations race.
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=output.parent, delete=False) as tmp:
        name = tmp.name
    try:
        with open(name, "w", encoding="utf-8") as stream:
            json.dump(index, stream, ensure_ascii=False, indent=2, sort_keys=True)
            stream.write("\n")
        os.link(name, output)
    finally:
        os.unlink(name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("html", type=Path)
    parser.add_argument("archive", type=Path)
    parser.add_argument("out", type=Path, help="New JSON path in an existing directory")
    args = parser.parse_args()
    try:
        index = build_index(args.html, args.archive)
        write_new(index, args.out)
    except (OSError, ValueError, BadZipFile) as exc:
        parser.exit(1, f"{parser.prog}: {exc}\n")
    print(f"{index['sprite_count']} sprites in {index['bundle_count']} bundles → {args.out}")


if __name__ == "__main__":
    main()

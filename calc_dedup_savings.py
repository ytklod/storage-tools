#!/usr/bin/env python3

# ============================================================================
# calc_dedup_savings.py
#
# Author      : MITSUISHI Yutaka
# Version     : 1.0.0
# Created     : 2026-05-28
# Updated     : 2026-05-28
# Description : Calculates potential disk space savings
#               from duplicate files based on md5sum output
#
# Part of     : storage-tools
#
# License     : MIT License
#               https://opensource.org/licenses/MIT
# ============================================================================


import argparse
from collections import defaultdict
from pathlib import Path


def load_groups(tsv_path, ignore_size=False, ignore_filename=False):
    groups = defaultdict(list)

    total_size = 0

    with open(tsv_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")

            if not line:
                continue

            try:
                md5, path_str = line.split(maxsplit=1)
            except ValueError:
                print(f"ERROR: invalid line: {line}")
                continue

            path_str = path_str.lstrip("*")
            path = Path(path_str)

            try:
                stat = path.stat()
            except Exception as e:
                print(f"ERROR: {path} : {e}")
                continue

            total_size += stat.st_size

            key = [md5]

            if not ignore_size:
                key.append(stat.st_size)

            if not ignore_filename:
                key.append(path.name)

            groups[tuple(key)].append(path)

    return groups, total_size


def print_duplicate_stats(groups, total_size):
    total_saved = 0

    duplicate_entries = []

    for key, paths in groups.items():
        if len(paths) <= 1:
            continue

        try:
            size = paths[0].stat().st_size
        except Exception as e:
            print(f"ERROR: {paths[0]} : {e}")
            continue

        before = size * len(paths)
        after = size
        saved = before - after

        total_saved += saved

        filename = paths[0].name

        duplicate_entries.append(
            (size, filename, key, paths, before, after, saved)
        )

    duplicate_entries.sort(key=lambda x: (-x[0], x[1]))

    for size, filename, key, paths, before, after, saved in duplicate_entries:
        print("=" * 79)
        print(f"Key   : {key}")
        print(f"Count : {len(paths)}")
        print(f"Size  : {size}")
        print()

        for path in paths:
            print(f"  {path}")

        print()

    final_size = total_size - total_saved

    print("=" * 79)
    print("TOTAL")
    print(f"{total_size} -> {final_size}")
    print(f"Saved: {total_saved}")


def main(md5txt, ignore_size, ignore_filename):
    groups, total_size = load_groups(
        md5txt,
        ignore_size=ignore_size,
        ignore_filename=ignore_filename,
    )

    print_duplicate_stats(groups, total_size)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument("md5txt", help="md5sum output file")
    parser.add_argument("--ignore-size", action="store_true", help="ignore file size")
    parser.add_argument("--ignore-filename", action="store_true", help="ignore filename")

    args = parser.parse_args()

    main(
        md5txt=args.md5txt,
        ignore_size=args.ignore_size,
        ignore_filename=args.ignore_filename,
    )

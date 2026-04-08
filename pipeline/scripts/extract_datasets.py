#!/usr/bin/env python3
from __future__ import annotations

import argparse
import io
import tarfile
import zipfile
from pathlib import Path


def extract_kaggle(archive_path: Path, output_root: Path) -> None:
    destination_root = output_root / "landing/raw/kaggle"
    destination_root.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive_path) as archive:
        for name in archive.namelist():
            if name.endswith(".txt") and "PokerData/" in name:
                destination = destination_root / Path(name).name
                destination.write_bytes(archive.read(name))
                print(destination)


def extract_poker_hand(archive_path: Path, output_root: Path) -> None:
    destination_root = output_root / "landing/reference/poker-hand"
    destination_root.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive_path) as archive:
        for name in archive.namelist():
            destination = destination_root / Path(name).name
            destination.write_bytes(archive.read(name))
            print(destination)


def extract_irc(archive_path: Path, output_root: Path, holdem_months: list[str]) -> None:
    archive_destination = output_root / "landing/raw-archives"
    archive_destination.mkdir(parents=True, exist_ok=True)
    raw_copy = archive_destination / archive_path.name
    if not raw_copy.exists():
        raw_copy.write_bytes(archive_path.read_bytes())
        print(raw_copy)

    if not holdem_months:
        return

    destination_root = output_root / "landing/raw/irc"
    destination_root.mkdir(parents=True, exist_ok=True)

    with tarfile.open(archive_path, "r:gz") as outer:
        for month in holdem_months:
            member_name = f"IRCdata/holdem.{month}.tgz"
            try:
                member = outer.getmember(member_name)
            except KeyError:
                continue

            payload = outer.extractfile(member)
            if payload is None:
                continue

            with tarfile.open(fileobj=io.BytesIO(payload.read()), mode="r:gz") as inner:
                for inner_member in inner.getmembers():
                    if not inner_member.isfile():
                        continue
                    extracted = inner.extractfile(inner_member)
                    if extracted is None:
                        continue
                    destination = destination_root / inner_member.name
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    destination.write_bytes(extracted.read())
                    print(destination)


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract local poker datasets into the project landing zone.")
    parser.add_argument("--data-dir", type=Path, required=True)
    parser.add_argument("--output-root", type=Path, required=True)
    parser.add_argument(
        "--datasets",
        nargs="+",
        default=["kaggle", "poker-hand", "irc"],
        choices=["kaggle", "poker-hand", "irc"],
    )
    parser.add_argument(
        "--irc-holdem-months",
        nargs="*",
        default=["199802"],
        help="Optional holdem months from IRCdata to extract, e.g. 199802 199803.",
    )
    args = parser.parse_args()

    output_root = args.output_root
    output_root.mkdir(parents=True, exist_ok=True)

    archive_map = {
        "kaggle": args.data_dir / "kaggle.zip",
        "poker-hand": args.data_dir / "poker+hand.zip",
        "irc": args.data_dir / "IRCdata.tgz",
    }

    if "kaggle" in args.datasets and archive_map["kaggle"].exists():
        extract_kaggle(archive_map["kaggle"], output_root)
    if "poker-hand" in args.datasets and archive_map["poker-hand"].exists():
        extract_poker_hand(archive_map["poker-hand"], output_root)
    if "irc" in args.datasets and archive_map["irc"].exists():
        extract_irc(archive_map["irc"], output_root, args.irc_holdem_months)


if __name__ == "__main__":
    main()

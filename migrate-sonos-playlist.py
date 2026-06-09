#!/usr/bin/env python3

import argparse
import sys
from copy import deepcopy
from urllib.parse import unquote

from soco import SoCo


OLD_PREFIX = "x-sonos-http:"
NEW_PREFIX = "x-sonosapi-hls-static:"
OLD_SN = "sn=5"
NEW_SN = "sn=13"


def convert_uri(uri: str) -> str:
    return (
        uri.replace(OLD_PREFIX, NEW_PREFIX)
           .replace("%2f.flac", "%2f")
           .replace("/.flac", "/")
           .replace(OLD_SN, NEW_SN)
    )


def convert_embedded_uri(text: str) -> str:
    return (
        text.replace(OLD_PREFIX, NEW_PREFIX)
            .replace("%252f.flac", "%252f")
            .replace("/.flac", "/")
            .replace(OLD_SN, NEW_SN)
    )


def convert_track(item):
    new_item = deepcopy(item)

    if not new_item.resources:
        raise ValueError(f"No resources for track: {item.title}")

    new_item.resources[0].uri = convert_uri(new_item.resources[0].uri)
    new_item.item_id = convert_embedded_uri(new_item.item_id)

    if getattr(new_item, "album_art_uri", None):
        new_item.album_art_uri = convert_embedded_uri(new_item.album_art_uri)

    return new_item


def find_playlist(speaker, playlist_name):
    for playlist in speaker.get_sonos_playlists():
        if playlist.title == playlist_name:
            return playlist
    return None


def playlist_exists(speaker, playlist_name):
    return find_playlist(speaker, playlist_name) is not None


def main():
    parser = argparse.ArgumentParser(
        description="Migrate old Amazon Music Sonos playlist URIs to the newer HLS URI format."
    )

    parser.add_argument(
        "-s", "--speaker",
        required=True,
        help="IP address of any Sonos speaker"
    )

    parser.add_argument(
        "-p", "--playlist",
        required=True,
        help="Name of the existing Sonos playlist to migrate"
    )

    parser.add_argument(
        "-o", "--output",
        help="Name of the new playlist. Default: '<playlist>-New'"
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show converted entries but do not create a playlist"
    )

    args = parser.parse_args()

    speaker = SoCo(args.speaker)
    old_playlist_name = args.playlist
    new_playlist_name = args.output or f"{old_playlist_name}-New"

    old_playlist = find_playlist(speaker, old_playlist_name)

    if old_playlist is None:
        print(f"ERROR: playlist not found: {old_playlist_name}", file=sys.stderr)
        return 1

    if not args.dry_run and playlist_exists(speaker, new_playlist_name):
        print(f"ERROR: output playlist already exists: {new_playlist_name}", file=sys.stderr)
        return 1

    tracks = speaker.music_library.browse(
        ml_item=old_playlist,
        max_items=1000
    )

    if not tracks:
        print(f"ERROR: no tracks found in playlist: {old_playlist_name}", file=sys.stderr)
        return 1

    print(f"Speaker:      {args.speaker}")
    print(f"Old playlist: {old_playlist_name}")
    print(f"New playlist: {new_playlist_name}")
    print(f"Tracks:       {len(tracks)}")
    print(f"Dry run:      {args.dry_run}")
    print()

    new_playlist = None

    if not args.dry_run:
        new_playlist = speaker.create_sonos_playlist(new_playlist_name)

    for n, item in enumerate(tracks, start=1):
        try:
            new_item = convert_track(item)
        except Exception as exc:
            print(f"ERROR converting track {n}: {item.title}: {exc}", file=sys.stderr)
            return 1

        print(f"{n:03d}: {new_item.title} | {getattr(new_item, 'creator', '')}")

        if args.dry_run:
            old_uri = item.resources[0].uri if item.resources else ""
            new_uri = new_item.resources[0].uri if new_item.resources else ""

            print(f"     old: {unquote(old_uri)}")
            print(f"     new: {unquote(new_uri)}")
        else:
            speaker.add_item_to_sonos_playlist(new_item, new_playlist)

    print()
    print("Done.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


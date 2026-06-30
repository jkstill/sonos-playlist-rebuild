# Sonos Amazon Music Playlist Repair

Repair older Sonos playlists that contain Amazon Music tracks which no
longer play and instead report:

> **The song is not encoded correctly**

This utility creates a new Sonos playlist with updated Amazon Music
track references while leaving the original playlist untouched.

## Quick Start

Install SoCo:

``` bash
python -m pip install soco
```

Run a dry run:

``` bash
python migrate-sonos-playlist.py \
    --speaker 192.168.1.45 \
    --playlist "70s Pop R&B" \
    --dry-run
```

Repair the playlist:

``` bash
python migrate-sonos-playlist.py \
    --speaker 192.168.1.45 \
    --playlist "70s Pop R&B"
```

A new playlist named `70s Pop R&B-New` is created. Verify it plays
correctly before deleting the original playlist.

------------------------------------------------------------------------

# Background

Some Sonos users have encountered a situation where:

-   Local music plays normally.
-   Amazon Music tracks play normally when selected directly from Amazon
    Music.
-   The same tracks fail when played from older Sonos playlists.
-   Some playlists are affected while others continue to work.

The Sonos controller reports:

> **The song is not encoded correctly**

Third-party applications such as Phonos may instead report:

> **ERROR_CORRUPT_FILE**

## What "Encoded Correctly" Means

The message is misleading.

The audio itself is not corrupt and its encoding is not the problem. The
same track can usually be played directly from Amazon Music.

The failure occurs because the playlist contains an obsolete Sonos
playback URI that no longer works with Amazon Music.

## Root Cause

Inspection of playlist metadata using SoCo showed that older playlists
referenced Amazon Music using an older Sonos URI format.

Old playlist entry:

``` text
x-sonos-http:catalog/tracks/B00122KTCO/.flac?sid=201&flags=0&sn=5
```

New playlist entry for the same song:

``` text
x-sonosapi-hls-static:catalog/tracks/B00122KTCO/?sid=201&flags=0&sn=13
```

The Amazon catalog identifier remained identical:

``` text
B00122KTCO
```

Only the Sonos transport URI changed.

## How This Utility Works

The script:

1.  Reads an existing Sonos playlist.
2.  Retrieves every track entry.
3.  Converts obsolete Sonos playback URIs to the newer format.
4.  Creates a new Sonos playlist.
5.  Writes the converted entries into the new playlist.

The original playlist is never modified.

## Requirements

This utility assumes a moderate level of technical experience.

You should be comfortable with:

-   Python
-   Installing Python packages
-   Running command-line programs
-   Finding the IP address of a Sonos speaker

Required software:

-   Python 3
-   SoCo
-   Access to your Sonos system on the local network

## Usage

Dry run:

``` bash
python migrate-sonos-playlist.py \
    --speaker 192.168.1.45 \
    --playlist "70s Pop R&B" \
    --dry-run
```

Create a repaired playlist:

``` bash
python migrate-sonos-playlist.py \
    --speaker 192.168.1.45 \
    --playlist "70s Pop R&B"
```

Specify a different output name:

``` bash
python migrate-sonos-playlist.py \
    --speaker 192.168.1.45 \
    --playlist "70s Pop R&B" \
    --output "70s Pop R&B Fixed"
```

## Development Workflow

The repair process was developed by:

1.  Verifying affected tracks still played directly from Amazon Music.
2.  Creating a new Sonos playlist containing one of the same tracks.
3.  Comparing playlist metadata using SoCo.
4.  Identifying the URI differences.
5.  Updating the stored URI while preserving the Amazon catalog
    identifier.
6.  Creating a replacement playlist.

## Future Compatibility

This utility is based on the URI formats observed during development.

If Sonos or Amazon Music changes the playback mechanism again, compare a
working playlist entry with a failing one and update the conversion
logic in:

-   `convert_uri()`
-   `convert_embedded_uri()`

The Amazon catalog identifier may remain unchanged while the Sonos
playback URI changes.

## Notes

-   The original playlist is never modified.
-   Album artwork may initially appear as generic icons. In testing,
    Sonos refreshed the artwork automatically after a short period.
-   After verifying the new playlist, you may manually delete the
    original playlist and optionally rename the new playlist.

## Tested Environment

  Component                  Version
  -------------------------- ----------------------
  Sonos Platform             S1
  Sonos Firmware             *(fill in)*
  Sonos Desktop Controller   *(fill in)*
  Amazon Music               Current subscription
  Python                     *(fill in)*
  SoCo                       *(fill in)*

## License

This project is released under the MIT License.

## Disclaimer

This project is not affiliated with Sonos or Amazon.

The URI transformation implemented here was derived by comparing working
and non-working Sonos playlist metadata. Future Sonos or Amazon Music
updates may require corresponding changes to the conversion logic.

## Acknowledgements

Thanks to the SoCo project for making Sonos metadata accessible:

https://github.com/SoCo/SoCo

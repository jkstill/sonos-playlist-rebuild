
from soco import SoCo

speaker = SoCo("192.168.1.22")

for playlist in speaker.get_sonos_playlists():
    if playlist.title == "70s Pop R&B":
        print("playlist:", playlist.title)
        print("item_id:", playlist.item_id)
        print("resources:", playlist.resources)

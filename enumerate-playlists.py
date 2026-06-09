
from soco import SoCo

speaker = SoCo("192.168.1.22")  # your Office speaker IP

for playlist in speaker.get_sonos_playlists():
    print(playlist.title)


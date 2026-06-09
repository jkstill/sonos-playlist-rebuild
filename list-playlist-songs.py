
from soco import SoCo

speaker = SoCo("192.168.1.22")

for playlist in speaker.get_sonos_playlists():
    #if playlist.title == "70s Pop R&B":
    if playlist.title == "test-playlist":
        results = speaker.music_library.browse(
            ml_item=playlist,
            max_items=1000
        )

        #for item in results:
            # item.uri fails
            #print(item.title, "|", getattr(item, "creator", ""), "|", item.uri)
            #print(item.title + " | " + getattr(item, "creator", "") )

        for item in results:
            print(type(item))
            print(vars(item))
            print()
            #break

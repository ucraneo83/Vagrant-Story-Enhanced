# The opening film's song after Start (build 14)

Seen on 2026-12-28: the sound stutters when Start interrupts the opening film.

- In the original the song plays on over the title menu after a skip (TITLE.PRG, `_stopMovieIfComplete`: 4401 fields after the first picture). So does ours.
- Cause: the film handed the song to the sound chip field by field, 33 ms ahead. When the game was held up, the song ran dry, and each time 33 ms of silence were added as a new lead.
- Correction: `pc_movie_fill` (movie.c). With a sound device the sound thread fetches the song's next part itself, as it does for the ending's music. While pictures run it may get half a second ahead of them at most.

| `tests/pc_film_skip.py`, silences of 5 ms and more after Start | build 13 | build 14 |
|---|---|---|
| game held for 150 ms once a second, 8 s | 11 (15 to 189 ms) | 0 |
| Handheld look 1280x800, busy PC, 11 s | 7 (94 to 1504 ms) | 0, but the game ran at full speed that time |

New Game still stops the song at once, and left alone it ends by itself (4401 fields after the first picture) (`tests/pc_intro_song.py`). The 15 tests of `tests/pc_all.sh` pass on the Steam Deck build.
Not checked: a real Steam Deck. How long the Deck is held up at that moment is not known.

# ♪ SUNWAY PLAYLIST MANAGER PROGRAM ♪

A text-based Python program for managing songs, playlists and listening activity from a command-line menu.
Group project for **CSC1024 Programming Principles**, Sunway University (September 2026).

## Features

| Menu | Feature |
|---|---|
| 1 | Add a New Song |
| 2 | Update Song Details |
| 3 | Delete a Song |
| 4 | Log Listening Activity (Plays and Rating) |
| 5 | Manage Playlists (Add, Edit, Display Songs, Delete) |
| 6 | Generate a Listening Summary |
| 7 | Export the Summary to a File |
| 8 | Exit |

## How to Run

1. Download or clone this repository.
2. Keep all the `.txt` files in the **same folder** as the `.py` file.
3. Run `sunway_music_playlist_manager_final.py` in a code editor.
4. Choose a menu number from 1 to 8.

No extra libraries are needed. The program uses standard Python only.

## Files

| File | Purpose |
|---|---|
| `sunway_music_playlist_manager_final.py` | The main program (final version) |
| `songs.txt` | Song details: `SongID|Title|Artist|Genre|PlaylistID` |
| `playlists.txt` | Playlist details: `PlaylistID|Name|Mood` |
| `listening.txt` | Listening data: `SongID|Plays|Rating` |
| `summary.txt` | The exported summary (created by Menu 7) |

## Team Members

| Name | Menu | Part |
|---|---|---|
| Teh Jun Yi | 1 | Add a New Song |
| Baraka Didace | 2, 3 | Update Song Details; Delete a Song |
| Myo Min Tun | 4, 8 | Log Listening Activity (Plays and Rating); Main Menu and Exit |
| Thant Naing Hein | 5 | Manage Playlists (Add, Edit, Display Songs, Delete) |
| Nanda Bhone Naing | 6, 7 | Generate a Listening Summary; Export the Summary to a File |

## Links

- [Presentation Slides](https://canva.link/a3kp8iz9r8agu8a)
- [Video recording](https://youtu.be/jbYjF0Dz47o?si=BFa951y1cjRI85vK)

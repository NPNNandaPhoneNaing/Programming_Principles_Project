# ===============================================================
# 1. addSongs.py
# ===============================================================

def read_lines(filename):
    try:
        file=open(filename,"r")
        lines=file.readlines()
        file.close()
        return lines
    except FileNotFoundError:
        return[]
def get_playlists():
    playlists={}
    for line in read_lines("playlists.txt"):
        parts=line.strip().split("|")
        if len(parts)>=2:
            playlists[parts[0].strip().upper()]=parts[1].strip()
    return playlists
def check_duplicate_song(title, artist):
    for line in read_lines("songs.txt"):
        parts=line.strip().split("|")
        if len(parts)>=5:
            existing_title=parts[1].strip().casefold()
            existing_artist=parts[2].strip().casefold()

            if existing_title==title.strip().casefold() and existing_artist==artist.strip().casefold():
                return True
    return False
def check_valid_id_format(song_id):
    if len(song_id)<4 or song_id[0]!="S":
        return False
    return song_id[1:].isdigit()

def get_song_id():
    while True:
        song_id=input("Song ID (exp. S001, or 'CANCEL' to go back): ").strip().upper()
        if song_id=="CANCEL":
            return None
        elif song_id=="":
            print("Song ID cannot be empty.")
        elif not check_valid_id_format(song_id):
            print("Song ID is not in the correct format, please enter a valid ID.")
        else:
            return song_id
def get_text(prompt):
    while True:
        text=input(prompt).strip()
        if text.upper()=="CANCEL":
            return None
        elif text=="":
            print("Please enter a value!")
        elif "|" in text:
            print("This '|' character is not allowed!")
        elif len(text)>50:
            print("Maximum of 50 characters allowed only!")
        else:
            return text
def get_playlist_id(playlists):
    while True:
        playlist_id=input("Playlist ID: ").strip().upper()
        if playlist_id=="CANCEL":
            return None
        elif playlist_id in playlists:
            return playlist_id
        print("Playlist ID does not exists, please enter a valid ID.")
        print("Available playlists: "+", ".join(sorted(playlists)))
def display_song_library():
    songs = []
    for line in read_lines("songs.txt"):
        parts = line.strip().split("|")
        if len(parts) >= 5:
            songs.append([parts[0].strip().upper(), parts[1].strip(), parts[2].strip(), parts[4].strip().upper()])

    print("\n---- Current Songs in Player ----")
    print("Total songs in player: " + str(len(songs)))

    if len(songs) == 0:
        print("No songs have been added yet.")
    else:
        print("-" * 65)
        print(f"{'Song ID':<12}{'Title':<25}{'Artist':<20}{'Playlist':<10}")
        print("-" * 65)
        for song in songs:
            print(f"{song[0]:<12}{song[1][:24]:<25}{song[2][:19]:<20}{song[3]:<10}")
        print("-" * 65)

    used_numbers = []
    for song in songs:
        song_id = song[0]
        if song_id.startswith("S") and song_id[1:].isdigit():
            used_numbers.append(int(song_id[1:]))

    next_number = max(used_numbers, default=0) + 1
    next_song_id = "S" + str(next_number).zfill(3)
    print("Suggested next Song ID: " + next_song_id)
    print("(You can still enter another unused Song ID.)")


def add_song():
    print("\n---- Add New Songs ----")
    display_song_library()
    playlists=get_playlists()
    if len(playlists)==0:
        print("No playlist found, please create a playlist first!")
        return

    print("Available playlists: ")
    for playlist_id in sorted(playlists):
        print(" "+playlist_id+"-"+playlists[playlist_id])
    print("(Type 'CANCEL' to go back.)")

    song_id=get_song_id()
    if song_id is None:
        print("Cancelled adding a new song.")
        return
    while True:
        title=get_text("Song title: ")
        if title is None:
            print("Cancelled adding a new song.")
            return

        artist=get_text("Artist: ")
        if artist is None:
            print("Cancelled adding a new song.")
            return

        if check_duplicate_song(title, artist):
            print("This song already exists in the player!")
            print("Please enter a different song.")
        else:
            break
    genre=get_text("Genre: ")
    if genre is None:
        print("Cancelled adding a new song.")
        return
    playlist_id=get_playlist_id(playlists)
    if playlist_id is None:
        print("Cancelled adding a new song.")
        return
    try:
        file=open("songs.txt","a")
        file.write(f"{song_id}|{title}|{artist}|{genre}|{playlist_id}\n")
        file.close()

        file=open("listening.txt","a")
        file.write(f"{song_id}|0|0\n")
        file.close()
    except OSError:
        print("Could not write to file, please check if the file is open in another program or if you have permission to write to the file!")
        return
    print(f"Song {song_id} - {title} by {artist} added to playlist {playlist_id}.")
    print("Initial listening count set to: 0")
    print("Initial rating set to: 0")


# ===============================================================
# 2. update/delete songs + file syncing
# ===============================================================

import os

SONGS_FILE = "songs.txt"
PLAYLISTS_FILE = "playlists.txt"
LISTENING_FILE = "listening.txt"

# ---------------------------------------------------------------
# File handling helpers
# ---------------------------------------------------------------
def read_lines(filename):
    """Return all lines of a file, or an empty list if the file does not exist."""
    try:
        file = open(filename, "r")
        lines = file.readlines()
        file.close()
        return lines
    except FileNotFoundError:
        return []


def write_lines_safely(filename, lines):
    """Write lines to a temporary file first, then replace the real file.
    This prevents the data file from being corrupted/half-written if
    something goes wrong while saving."""
    temp_name = filename + ".tmp"
    file = open(temp_name, "w")
    for line in lines:
        file.write(line)
    file.close()
    os.replace(temp_name, filename)

def get_playlists():
    playlists = {}
    for line in read_lines(PLAYLISTS_FILE):
        parts = line.strip().split("|")
        if len(parts) >= 2:
            playlists[parts[0].strip().upper()] = parts[1].strip()
    return playlists

def find_song(song_id):
    """Return the song as a list [id, title, artist, genre, playlist_id], or None."""
    for line in read_lines(SONGS_FILE):
        parts = [p.strip() for p in line.strip().split("|")]
        if len(parts) >= 5 and parts[0].upper() == song_id.upper():
            return parts[:5]
    return None

# ---------------------------------------------------------------
# File syncing: keep songs.txt and listening.txt consistent
# ---------------------------------------------------------------
def save_updated_song(song):
    """Replace the matching song's line in songs.txt with the updated data.
    All other lines are kept exactly as they were."""
    new_lines = []
    for line in read_lines(SONGS_FILE):
        parts = [p.strip() for p in line.strip().split("|")]
        if len(parts) >= 5 and parts[0].upper() == song[0].upper():
            new_lines.append(f"{song[0]}|{song[1]}|{song[2]}|{song[3]}|{song[4]}\n")
        else:
            new_lines.append(line if line.endswith("\n") else line + "\n")
    write_lines_safely(SONGS_FILE, new_lines)


def remove_song_from_files(song_id):
    """Remove the song from songs.txt AND its record from listening.txt.
    Returns True if a listening record was removed."""
    # songs.txt
    song_lines = []
    for line in read_lines(SONGS_FILE):
        parts = line.strip().split("|")
        if parts[0].strip().upper() != song_id.upper():
            song_lines.append(line if line.endswith("\n") else line + "\n")

    # listening.txt
    listening_lines = []
    record_removed = False
    for line in read_lines(LISTENING_FILE):
        parts = line.strip().split("|")
        if parts[0].strip().upper() == song_id.upper():
            record_removed = True
        else:
            listening_lines.append(line if line.endswith("\n") else line + "\n")

    # Only write once both lists are ready, so the two files stay in sync
    write_lines_safely(SONGS_FILE, song_lines)
    if os.path.exists(LISTENING_FILE):
        write_lines_safely(LISTENING_FILE, listening_lines)
    return record_removed

# ---------------------------------------------------------------
# Input / validation helpers
# ---------------------------------------------------------------
def check_valid_id_format(song_id):
    if len(song_id) < 4 or song_id[0] != "S":
        return False
    return song_id[1:].isdigit()

def ask_existing_song_id(prompt):
    """Keep asking until the user enters an existing Song ID.
    Returns (song_id, song) or (None, None) if the user cancels."""
    while True:
        song_id = input(prompt).strip().upper()
        if song_id == "CANCEL":
            return None, None
        elif song_id == "":
            print("Song ID cannot be empty.")
        elif not check_valid_id_format(song_id):
            print("Song ID is not in the correct format (example: S001).")
        else:
            song = find_song(song_id)
            if song is None:
                print(f"Song ID {song_id} was not found, please try again.")
            else:
                return song_id, song

def get_new_text(prompt):
    """Ask for a new text value. Returns the value, or None if the user types CANCEL."""
    while True:
        text = input(prompt).strip()
        if text.upper() == "CANCEL":
            return None
        elif text == "":
            print("Please enter a value!")
        elif "|" in text:
            print("This '|' character is not allowed!")
        elif len(text) > 50:
            print("Maximum of 50 characters allowed only!")
        else:
            return text

def get_new_playlist_id(playlists):
    """Ask for a new playlist ID that exists. Returns the ID, or None if cancelled."""
    print("Available playlists:")
    for playlist_id in sorted(playlists):
        print(" " + playlist_id + " - " + playlists[playlist_id])
    while True:
        text = input("New playlist ID: ").strip().upper()
        if text == "CANCEL":
            return None
        elif text in playlists:
            return text
        print("Playlist ID does not exist, please enter a valid ID.")

def get_all_songs():
    """Return every valid song in songs.txt as a list of [id, title, artist, genre, playlist_id]."""
    songs = []
    for line in read_lines(SONGS_FILE):
        parts = [p.strip() for p in line.strip().split("|")]
        if len(parts) >= 5:
            songs.append(parts[:5])
    return songs


def display_song_list():
    """Show all songs in a formatted table, sorted by Song ID.
    Returns False if there are no songs to show."""
    songs = get_all_songs()
    if len(songs) == 0:
        print("No songs found in the library.")
        return False
    songs.sort(key=lambda s: s[0])
    print("\n" + "ID".ljust(7) + "TITLE".ljust(25) + "ARTIST".ljust(20) + "GENRE".ljust(14) + "PLAYLIST")
    print("-" * 72)
    for s in songs:
        print(s[0].ljust(7) + s[1][:23].ljust(25) + s[2][:18].ljust(20) + s[3][:12].ljust(14) + s[4])
    print("-" * 72)
    print(f"Total songs: {len(songs)}\n")
    return True

# ---------------------------------------------------------------
# Function 2 | Update song details
# ---------------------------------------------------------------
def show_current_details(song):
    print("\nCurrent details of " + song[0] + ":")
    print(" 1. Title    : " + song[1])
    print(" 2. Artist   : " + song[2])
    print(" 3. Genre    : " + song[3])
    print(" 4. Playlist : " + song[4])

def update_song():
    print("\n---- Update Song Details ----")
    if not display_song_list():
        return
    print("(Type 'CANCEL' at any prompt to go back.)")

    playlists = get_playlists()
    song_id, song = ask_existing_song_id("Song ID to update: ")
    if song_id is None:
        print("Cancelled updating a song.")
        return

    original = list(song)          # keep a copy so we can detect changes
    changed = False

    while True:
        show_current_details(song)
        print(" 5. Save and finish")
        print(" 6. Cancel (discard changes)")
        choice = input("Which part do you want to update? (1-6): ").strip()

        if choice in ("1", "2", "3"):
            names = {"1": "title", "2": "artist", "3": "genre"}
            new_value = get_new_text("New " + names[choice] + ": ")
            if new_value is not None:
                song[int(choice)] = new_value
                changed = True
                print("Updated " + names[choice] + " (not saved yet).")
        elif choice == "4":
            if len(playlists) == 0:
                print("No playlist found, please create a playlist first!")
                continue
            new_value = get_new_playlist_id(playlists)
            if new_value is not None:
                song[4] = new_value
                changed = True
                print("Updated playlist ID (not saved yet).")
        elif choice == "5":
            break
        elif choice == "6":
            print("Cancelled updating a song. No changes were saved.")
            return
        else:
            print("Invalid choice, please enter a number from 1 to 6.")

    if not changed or song == original:
        print("No changes were made.")
        return

    try:
        save_updated_song(song)
    except OSError:
        print("Could not write to file, please check if the file is open in another program or if you have permission to write to the file!")
        return
    print(f"\nSong {song_id} updated successfully!")


# ---------------------------------------------------------------
# Function 3 | Delete a song
# ---------------------------------------------------------------
def delete_song():
    print("\n---- Delete a Song ----")
    if not display_song_list():
        return
    print("(Type 'CANCEL' to go back.)")

    song_id, song = ask_existing_song_id("Song ID to delete: ")
    if song_id is None:
        print("Cancelled deleting a song.")
        return

    print(f"Found: {song[1]} - {song[2]}")

    while True:
        confirm = input("Confirm deletion (Y/N): ").strip().upper()
        if confirm in ("Y", "N"):
            break
        print("Please enter Y or N only.")

    if confirm == "N":
        print("Deletion cancelled. The song was not deleted.")
        return

    try:
        record_removed = remove_song_from_files(song_id)
    except OSError:
        print("Could not write to file, please check if the file is open in another program or if you have permission to write to the file!")
        return

    print("\nSong deleted successfully.")
    if record_removed:
        print("Related listening record removed.")
    else:
        print("No related listening record was found.")

# ===============================================================
# 3. Playlist display & title sorting.py
# ===============================================================

def read_lines(filename):
    try:
        file=open(filename,"r")
        lines=file.readlines()
        file.close()
        return lines
    except FileNotFoundError:
        return[]
def get_display_playlists():
    playlists={}
    for line in read_lines("playlists.txt"):
        parts=line.strip().split("|")
        if len(parts)>=3:
            playlists[parts[0].strip().upper()]=[parts[1].strip(),parts[2].strip()]
    return playlists
def get_listening():
    listening={}
    for line in read_lines("listening.txt"):
        parts=line.strip().split("|")
        if len(parts)>=3:
            try:
                listening[parts[0].strip().upper()]=[int(parts[1]),int(parts[2])]
            except ValueError:
                pass
    return listening
def get_songs_in_playlist(playlist_id):
    songs=[]
    for line in read_lines("songs.txt"):
        parts=line.strip().split("|")
        if len(parts)>=5 and parts[4].strip().upper()==playlist_id:
            songs.append([parts[0].strip().upper(),parts[1].strip(),parts[2].strip(),parts[3].strip()])
    return songs
def get_title(song):
    return song[1].lower()
def get_display_playlist_id(playlists):
    while True:
        playlist_id=input("Playlist ID (or 'CANCEL' to go back): ").strip().upper()
        if playlist_id=="CANCEL":
            return None
        elif playlist_id=="":
            print("Playlist ID cannot be empty.")
        elif playlist_id in playlists:
            return playlist_id
        else:
            print("Playlist ID does not exist, please enter a valid ID.")
            print("Available playlists: "+", ".join(sorted(playlists)))
def display_playlist():
    print("\n---- Display Playlist ----")
    playlists=get_display_playlists()
    if len(playlists)==0:
        print("No playlist found, please create a playlist first!")
        return

    print("Available playlists: ")
    for playlist_id in sorted(playlists):
        print(" "+playlist_id+"-"+playlists[playlist_id][0]+" ("+playlists[playlist_id][1]+")")

    playlist_id=get_display_playlist_id(playlists)
    if playlist_id is None:
        print("Cancelled displaying playlist.")
        return

    songs=get_songs_in_playlist(playlist_id)
    songs.sort(key=get_title)
    listening=get_listening()

    print(f"\nPlaylist: {playlists[playlist_id][0]} | Mood: {playlists[playlist_id][1]}")
    if len(songs)==0:
        print("This playlist has no songs yet.")
        return

    print("-"*82)
    print(f"{'No.':<5}{'Title':<25}{'Artist':<22}{'Genre':<14}{'Plays':<8}{'Rating':<8}")
    print("-"*82)
    number=1
    for song in songs:
        if song[0] in listening:
            plays=listening[song[0]][0]
            rating=listening[song[0]][1]
        else:
            plays=0
            rating=0
        if rating>=1 and rating<=5:
            rating_text=str(rating)
        else:
            rating_text="Unrated"
        print(f"{number:<5}{song[1][:24]:<25}{song[2][:21]:<22}{song[3][:13]:<14}{plays:<8}{rating_text:<8}")
        number+=1
    print("-"*82)
    print("Total songs: "+str(len(songs)))


# ===============================================================
# 4. summary_generation.py
# ===============================================================

def get_songs():
    songs = {}
    for line in read_lines("songs.txt"):
        parts = line.strip().split("|")
        if len(parts) == 5:
            song_id = parts[0].strip().upper()
            songs[song_id] = {
                "title": parts[1].strip(),
                "artist": parts[2].strip(),
                "genre": parts[3].strip(),
                "playlist_id": parts[4].strip().upper() # Insurance just in case other forgot to uppercase it or someone manually edited the file
            }
    return songs

def get_listening_counts():
    plays_dict = {}
    for line in read_lines("listening.txt"):
        parts = line.strip().split("|")
        if len(parts) == 3:
            song_id = parts[0].strip().upper() # later to ask if to use upper or not?
            try:
                plays = int(parts[1].strip()) # making text to number
            except ValueError:
                plays = 0 # To handle if the number is not valid, it will be defaulted to 0
            plays_dict[song_id] = plays
    return plays_dict

def create_summary_data():
    playlists = get_playlists()
    songs = get_songs()
    plays_dict = get_listening_counts()

    playlist_counts = {}
    for pid in playlists:
        playlist_counts[pid] = 0

    max_song_plays = 0
    top_songs = []
    genre_plays = {}

    for song_id in songs:
        title = songs[song_id]["title"]
        genre = songs[song_id]["genre"]
        pid = songs[song_id]["playlist_id"]

        # Counting songs in a playlist
        if pid in playlist_counts:
            playlist_counts[pid] = playlist_counts[pid] + 1
        else:
            playlist_counts[pid] = 1

        # Play count for each song (prevent KeyError and for comparing later)
        if song_id in plays_dict:
            plays = plays_dict[song_id]
        else:
            plays = 0

        # Most-played songs
        if plays > max_song_plays:
            max_song_plays = plays
            top_songs = [title]
        elif plays == max_song_plays and plays > 0:
            top_songs.append(title)

        # Counting plays per genre
        if genre in genre_plays:
            genre_plays[genre] = genre_plays[genre] + plays
        else:
            genre_plays[genre] = plays # first time genre appearing

    
    top_genres = []
    max_genre_plays = 0

    for genre in genre_plays:
        total = genre_plays[genre]
        if total > max_genre_plays:
            max_genre_plays = total
            top_genres = [genre] # To ensure multiple genres can win the top spot
        elif total == max_genre_plays and total > 0:
            top_genres.append(genre)

    return playlists, playlist_counts, top_songs, max_song_plays, top_genres, max_genre_plays


def generate_summary():
    playlists, playlist_counts, top_songs, max_song_plays, top_genres, max_genre_plays = create_summary_data() # Assign each value back to use

    print("\n    ♪ LISTENING SUMMARY ♪    ")

    if len(playlist_counts) == 0:
        print("No playlists or songs found.")
    else:
        for pid in sorted(playlist_counts):
            if pid in playlists:
                name = playlists[pid]
            else:
                name = "Unknown Playlist"
            print(f"Songs in {name} ({pid}): {playlist_counts[pid]}")

    if len(top_songs) > 0:
        print(f"Most-played song: {', '.join(top_songs)} ({max_song_plays} plays)")
    else:
        print("Most-played song: None")

    if len(top_genres) > 0:
        print(f"Genre with most plays {', '.join(top_genres)} ({max_genre_plays} plays)")
    else:
        print("Genre with most plays: None")



def export_summary():
    print("\nGenerating listening summary...")
    playlists, playlist_counts, top_songs, max_song_plays, top_genres, max_genre_plays = create_summary_data() # Assign each value back to use

    output_lines = []
    if len(playlist_counts) == 0:
        output_lines.append("No playlists or songs are found.")
    else:
        for pid in sorted(playlist_counts):
            output_lines.append(f"Songs in {pid}: {playlist_counts[pid]}")

    if len(top_songs) > 0:
            output_lines.append(f"Most-played song: {', '.join(top_songs)} ({max_song_plays})")
    else:
            output_lines.append("Most-played song: None")
    
    if len(top_genres) > 0:
            output_lines.append(f"Top genre: {', '.join(top_genres)} ({max_genre_plays})")
    else:
            output_lines.append("Top genre: None")
    
    print("Writing file: summary.txt")
    try:
        file = open("summary.txt", "w")
        for line in output_lines:
            file.write(line + "\n")
        file.close()
    except OSError:
        print("Could not write to summary.txt, please check if the file is open in another program!")
        return

    print("Summary exported successfully!\n")
    print("File contents:")
    for line in output_lines:
        print(line)

# Menu 4. Log listening activity

listening_file = "listening.txt"

def read_listening():
    """Read listening.txt and return all its lines as a list."""

    try:
        file = open(listening_file, "r")       # "r" -> reading file
        lines = file.readlines()
        file.close()
        return lines
    except FileNotFoundError:                   # Error handling for 'File Not Found'
        print(f"{listening_file} was not found. No listening records yet.")
        return []                               # Output empty list

def find_song_index(lines, song_id):
    """Return the position of song_id in lines. It will show '-1' if not found."""

    for i in range(len(lines)):
        line = lines[i]

        if line.startswith('#') or line.strip() == "":
            continue                # skips the header & blank lines
        parts = line.split("|")

        if parts[0].strip().upper() == song_id.strip().upper():
            return i                # If checked exist -> show index number

    return -1                       # If doesn't exist -> show -1

def ask_plays():
    """Ask for additional plays until a whole number 0 or more is numbered."""

    while True:
        try:
            plays = int(input("Additional plays: "))
        except ValueError:
            print("Invalid input. Please enter a whole number.")
        else:
            if plays >= 0:
                return plays
            print("Plays cannot be negative value!")

def ask_rating(current_rating):
    """Ask for rating until a whole number from 1 to 5 is entered"""

    while True:
        try:
            ask_rating = input("New rating (1-5, or 'n' to keep old rating): ").strip()
            if ask_rating.lower() == 'n':
                return current_rating
            final_rating = int(ask_rating)
        except ValueError:
            print("Invalid input. Please enter a whole number for rating from 1 to 5, or 'n'.")
        else:
            if 1 <= final_rating <= 5:
                return final_rating
            print("Rating must be between 1 and 5.")

def save_listening(lines):
    """Write all lines back to listening.txt. Return True if saved."""

    try:
        file = open(listening_file, "w")        # "w" -> overwrite the file to update the data

        for line in lines:
            if not line.endswith("\n"):
                line = line + "\n"              # Making sure every line ends

            file.write(line)
        file.close()
        return True

    except PermissionError:
        print(f"Could not save. Close {listening_file} and try again.")
        return False

def log_listening():
    """Add new plays and a new rating for one song and then save back."""

    print("\n~~~~~   Log Listening Activity    ~~~~~")

    lines = read_listening()
    if len(lines) == 0:
        print("No listening records to update.")
        return

    song_id = input("Song ID: ").strip().upper()
    if song_id == "":
        print("Song ID cannot be empty.")
        return

    index = find_song_index(lines, song_id)
    if index == -1:
        print(f"Song ID {song_id} was not found.")
        return

    parts = lines[index].split("|")
    try:
        current_plays = int(parts[1].strip())                           # Shows current play count
        current_rating = int(parts[2].strip())                          # Shows current rating
    except(ValueError, IndexError):
        print(f"Record for {song_id} is damaged. Check the file")       # Damaged line in the file
        return
    print("Current play count:", current_plays)
    print("Current rating:", current_rating)

    new_plays = current_plays + ask_plays()                             # Add current_plays with ask_plays for new_plays
    new_rating = ask_rating(current_rating)                                           # Update the rating as new_line

    new_line = song_id + "|" + str(new_plays) + "|" + str(new_rating)
    lines[index] = new_line + "\n"                                      # Update the line with index

    if save_listening(lines):
        print("\nListening activity saved!")
        print("Updated play count:", new_plays)
        print("Updated rating:", new_rating)

# ===============================================================
# 5. main_menu.py
# ===============================================================

# Main Menu

def show_menu():
    """Print the main menu options."""
    print("=" * 41)
    print("    ♪ SUNWAY MUSIC PLAYLIST MANAGER ♪    ")
    print("=" * 41)
    print(
        "   1. Add new song\n"
        "   2. Update song details\n"
        "   3. Delete a song\n"
        "   4. Log listening activity\n"
        "   5. Display playlist\n"
        "   6. Generate listening summary\n"
        "   7. Export summary to file\n"
        "   8. Exit"
    )
    print("~" * 41)

def get_choice():
    """Ask until the user enters a valid number from 1 to 8."""
    while True:
        try:
            menu_num = int(input("Please choose the menu number (1-8): "))
        except ValueError:
            print("Invalid input. Please enter the menu number from 1-8.")
        else:
            if 1 <= menu_num <= 8:
                return menu_num
            print("Invalid choice. Please enter a number from 1 to 8.")

def main():
    """Run the program until the user choice 8.Exit"""
    running = True

    while running:
        show_menu()
        menu_num = get_choice()

        if menu_num == 1:
            add_song()
        elif menu_num == 2:
            update_song()
        elif menu_num == 3:
            delete_song()
        elif menu_num == 4:
            log_listening()
        elif menu_num == 5:
            display_playlist()
        elif menu_num == 6:
            generate_summary()
        elif menu_num == 7:
            export_summary()
        elif menu_num == 8:
            print("8. Exit")
            print("Thank you so much for using ♪ SUNWAY MUSIC PLAYLIST MANAGER ♪.\nCome back for more incredible experience!")
            running = False

if __name__ == "__main__":
    main()
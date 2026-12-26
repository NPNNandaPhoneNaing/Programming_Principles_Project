### SUNWAY PYTHON MUSIC PLAYLIST MANAGER PROGRAM

# Setting Variables for the Text files

SONGS_FILE = "songs.txt"
PLAYLISTS_FILE = "playlists.txt"
LISTENING_FILE = "listening.txt"
SUMMARY_FILE = "summary.txt"

# We will use those unicode symbols to design our program to looks asthetic.

# @@1. Add New Song     # @@   - used to easily find all the menu numbers
# print("\u266A")       # ♪    - used in the main title of the program 
# print("\u266B")       # ♫    - used at the end of the program in the goodbye line
# print("\u25BA")       # ►    - used at the end of the line for input asking
# print("\u26A0")       # ⚠    - used at every error line
# print("\u2190")       # ←    - used at every cancel line
# print("\u2713")       # ✓    - used at every success line
# print("\u2605")       # ★    - used to display most played song & top genre for summary

# ===============================================================
# @@1. Add New Song
# ===============================================================

def read_lines(filename):
    """it reads every line in a text file so the rest of the module doesn't repeat open/close code.
    if the file isn't there yet (fresh install or no songs saved), returning [] avoids a crash."""
    try:
        file=open(filename,"r")
        lines=file.readlines()
        file.close()
        return lines
    except FileNotFoundError:
        return []

def clean_spaces(text):
    """Remove extra spaces between words to turn to single space."""

    text = text.strip()
    while "  " in text:                     # checking whether have double space "  "
        text = text.replace("  ", " ")      # replace double space "  " with single splace " "
    return text

def get_playlists():
    """builds a dictionary of {PLAYLIST_ID: PLAYLIST_NAME} from the pipe delimited playlists file.
    uppercasing the ID makes lookup case insensitive and keeping the name helps print confirmations."""
    playlists = {}
    for line in read_lines(PLAYLISTS_FILE):
        parts=line.strip().split("|")
        if len(parts)>=2:
            playlists[parts[0].strip().upper()]=parts[1].strip()
    return playlists

def check_duplicate_song(title, artist):
    """this prevents adding the same song twice even if the user types different casing or extra spaces.
    expects at least 5 pipe-separated columns: ID | Title | Artist | Genre | Playlist ID.
    .casefold() is used instead of .lower() so case matching works more reliably across characters."""
    for line in read_lines(SONGS_FILE):
        parts=line.strip().split("|")
        if len(parts)>=5:
            existing_title=clean_spaces(parts[1]).casefold()
            existing_artist=clean_spaces(parts[2]).casefold()

            if existing_title==clean_spaces(title).casefold() and existing_artist==clean_spaces(artist).casefold():
                return True
    return False

def check_song_id_exists(song_id):
    """Checks both the songs file and the listening stats file for ID collisions.
    that way, even if data got out of sync earlier, we won't reuse an ID that already has stats."""
    target_id = song_id.strip().upper()
    for filename in (SONGS_FILE, LISTENING_FILE):
        for line in read_lines(filename):
            if not line.strip():
                continue
            parts = line.strip().split("|")
            if parts[0].strip().upper() == target_id:
                return True
    return False

def check_valid_id_format(song_id):
    """enforces the ID convention: starts with 'S' and has at least 3 digits after it (e.g., S001).
    rejects empty/short strings, wrong prefixes, or non-numeric suffixes."""
    if len(song_id)<4 or song_id[0]!="S":
        return False
    return song_id[1:].isdigit()

def get_song_id():
    """with an interactive validation loop for Song IDs.
    order of checks matters: 'CANCEL' exits early, empty or format errors give clear feedback,
    and duplicate checks only run after we know the format is valid."""
    while True:
        song_id = input("Song ID ► ").strip().upper()
        if song_id == "CANCEL":
            return None
        elif song_id == "":
            print("⚠ Song ID cannot be empty.")
        elif not check_valid_id_format(song_id):
            print("⚠ Song ID is not in the correct format, please enter a valid ID.")
        elif check_song_id_exists(song_id):
            print("⚠ Song ID already exists, please enter a different ID!")
        else:
            return song_id
            
def get_text(prompt):
    """reusable input validator for text fields (title, artist, genre).
    normalizes whitespace before checking CANCEL/empty/length so spacing doesn't fool the cap.
    blocks the '|' because it's the file delimiter and would corrupt the saved rows."""
    while True:
        text = clean_spaces(input(prompt))
        if text.upper()=="CANCEL":
            return None
        elif text=="":
            print("⚠ Please enter a value!")
        elif "|" in text:
            print("⚠ This '|' character is not allowed!")
        elif len(text)>50:
            print("⚠ Maximum of 50 characters allowed only!")
        else:
            return text

def display_song_library(show_suggestion):
    """Print the song playlist table. If show_suggestion is True, also print the suggested next Song ID."""

    songs = []
    for line in read_lines(SONGS_FILE):
        parts = line.strip().split("|")
        if len(parts) >= 5:
            songs.append([parts[0].strip().upper(), parts[1].strip(), parts[2].strip(), parts[3].strip(), parts[4].strip().upper()])
    songs.sort()        #sorts back the songs by the ID before displaying

    print("Total songs in player: " + str(len(songs)))

    if len(songs) == 0:
        print("⚠ No songs have been added yet.")
    else:
        print("-" * 65)
        print(f"{'SONG ID':<10}{'TITLE':<20}{'ARTIST':<16}{'GENRE':<11}{'PLAYLIST':<8}")
        print("-" * 65)
        for song in songs:
            print(f"{song[0]:<10}{song[1][:19]:<20}{song[2][:15]:<16}{song[3][:10]:<11}{song[4]:<8}")
        print("-" * 65)

    if show_suggestion:
        used_numbers = []           #stored used ID number, so we can recommend the smallest available number.
        for song in songs:
            song_id = song[0]

            if song_id.startswith("S") and song_id[1:].isdigit():
                used_numbers.append(int(song_id[1:]))

        number = 1
        while number in used_numbers:
            number += 1

        next_song_id = "S" + str(number).zfill(3) #pads with leading zeros, exp. 4 would be "S004".
        print("\nType 'CANCEL' at any prompt to go back to the Main Menu.")
        print("Suggested next Song ID: " + next_song_id)

    return songs

def add_song():
    #the main flow for adding a song: show context to validate ID and metadata, then check playlist, then save.
    print("\n========================= Add New Songs =========================")
    display_song_library(True)

    song_id=get_song_id()
    if song_id is None:
        print("← Cancelled adding a new song.")
        return
    #used to prompt title and artist together in a loop so duplicates can be re-entered as a pair
    while True:
        title=get_text("Song Title ► ")
        if title is None:
            print("← Cancelled adding a new song.")
            return

        artist=get_text("Artist ► ")
        if artist is None:
            print("← Cancelled adding a new song.")
            return

        if check_duplicate_song(title, artist):
            print("⚠ This song already exists in the player!")
            print("Please enter a different song.")
        else:
            break
    genre=get_text("Genre ► ")

    if genre is None:
        print("← Cancelled adding a new song.")
        return
    #prevent orphaned songs (a song must belong to an existing playlist)
    playlists = get_playlists()

    if len(playlists) == 0:
        print("⚠ No playlist found, please create a playlist first.")
        return

    display_playlist_library()

    playlist_id = get_playlist_id(playlists, "Playlist ID ► ")
    if playlist_id is None:
        print("← Cancelled adding a new song.")
        return
    """append to both files so the song record and its initial stats (0 plays, 0 rating) stay paired.
    OSError catches permission issues beforehand during writes."""
    try:
        file=open(SONGS_FILE,"a")
        file.write(f"{song_id}|{title}|{artist}|{genre}|{playlist_id}\n")
        file.close()

        file=open(LISTENING_FILE,"a")
        file.write(f"{song_id}|0|0\n")
        file.close()
    except OSError:
        print("⚠ Could not write to file, please check if the file is open in another program or if you have permission to write to the file!")
        return

    print(f"\n✓ Song {song_id} - {title} by {artist} added to Playlist {playlist_id} - {playlists[playlist_id]}.")
    print("Initial play count set to: 0")
    print("Initial rating set to: 0")

# ===============================================================
# @@2. Update Song Details
# ===============================================================

def find_song(song_id):
    """Return the song as a list [id, title, artist, genre, playlist_id], or None."""
    for line in read_lines(SONGS_FILE):
        parts = []
        for p in line.strip().split("|"):
            parts.append(p.strip())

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
        parts = []
        for p in line.strip().split("|"):
            parts.append(p.strip())

        if len(parts) >= 5 and parts[0].upper() == song[0].upper():
            new_lines.append(f"{song[0]}|{song[1]}|{song[2]}|{song[3]}|{song[4]}\n")
        else:
            if line.endswith("\n"):
                new_lines.append(line)
            else:
                new_lines.append(line + "\n")

    write_lines_safely(SONGS_FILE, new_lines)

def remove_song_from_files(song_id):
    """Remove the song from songs.txt AND its record from listening.txt.
    Returns True if a listening record was removed."""
    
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
    write_lines_safely(LISTENING_FILE, listening_lines)
    return record_removed

# ---------------------------------------------------------------
# Input / validation helpers
# ---------------------------------------------------------------

def ask_existing_song_id(prompt):
    """Keep asking until the user enters an existing Song ID.
    Returns (song_id, song) or (None, None) if the user cancels."""

    while True:
        song_id = input(prompt).strip().upper()
        if song_id == "CANCEL":
            return None, None
        elif song_id == "":
            print("⚠ Song ID cannot be empty.")
        elif not check_valid_id_format(song_id):
            print("⚠ Song ID is not in the correct format (example: S001).")
        else:
            song = find_song(song_id)
            if song is None:
                print(f"⚠ Song ID {song_id} was not found, please try again.")
            else:
                return song_id, song

def get_playlist_id(playlists, prompt):
    """Ask until the user enters an existing playlist ID."""

    while True:
        playlist_id = input(prompt).strip().upper()

        if playlist_id == "CANCEL":
            return None
        elif playlist_id == "":
            print(f"⚠ Playlist ID cannot be empty.")
        elif playlist_id in playlists:
            return playlist_id
        else:
            print("⚠ Playlist ID does not exist, please enter a valid ID.")
            print("Available playlists: " + ", " .join(sorted(playlists)) + ".")

# ---------------------------------------------------------------
# Update song details
# ---------------------------------------------------------------

def update_song():
    print("\n====================== Update Song Details ======================")

    songs = display_song_library(False)
    if len(songs) == 0:
        return
    print("\nType 'CANCEL' at any prompt to go back to the Main Menu.")

    playlists = get_playlists()
    song_id, song = ask_existing_song_id("Song ID to update ► ")
    if song_id is None:
        print("← Cancelled updating a song.")
        return

    original = list(song)          # keep a copy so we can detect changes
    changed = False

    while True:
        print("\nCurrent Details of " + song[0] + ":")
        print("    1. Title    : " + song[1])
        print("    2. Artist   : " + song[2])
        print("    3. Genre    : " + song[3])
        print("    4. Playlist : " + song[4])
        print("    5. Save and Finish")
        print("    6. Cancel (discard changes)")
        choice = input("Which part do you want to update? (1-6) ► ").strip()

        if choice in ("1", "2", "3"):
            names = {"1": "title", "2": "artist", "3": "genre"}
            new_value = get_text("New " + names[choice] + " ► ")
            if new_value is not None:
                song[int(choice)] = new_value
                changed = True
                print("✓ Updated " + names[choice] + ".")

        elif choice == "4":
            if len(playlists) == 0:
                print("⚠ No playlist found, please create a playlist first!")
                continue
            display_playlist_library()
            new_value = get_playlist_id(playlists, "New playlist ID ► ")

            if new_value is not None:
                song[4] = new_value
                changed = True
                print("✓ Updated playlist ID (not saved yet).")

        elif choice == "5":
            break
        
        elif choice == "6":
            print("← Cancelled updating a song. No changes were saved.")
            return
        
        else:
            print("⚠ Invalid choice, please enter a number from 1 to 6.")

    if not changed or song == original:
        print("No changes were made.")
        return

    try:
        save_updated_song(song)
    except OSError:
        print("⚠ Could not write to file, please check if the file is open in another program or if you have permission to write to the file!")
        return
    print(f"\n✓ Song {song_id} updated successfully!")

# ===============================================================
# @@3. Delete a Song
# ===============================================================

def delete_song():
    print("\n========================= Delete a Song =========================")

    songs = display_song_library(False)
    if len(songs) == 0:
        return
    print("\nType 'CANCEL' to go back to the Main Menu.")

    song_id, song = ask_existing_song_id("Song ID to delete ► ")
    if song_id is None:
        print("← Cancelled deleting a song.")
        return

    print(f"✓ Found: {song[1]} - {song[2]}")

    while True:
        confirm = input("Confirm deletion (Y/N) ► ").strip().upper()
        if confirm in ("Y", "N"):
            break
        print("⚠ Please enter Y or N only.")

    if confirm == "N":
        print("← Deletion cancelled. The song was not deleted.")
        return

    try:
        record_removed = remove_song_from_files(song_id)
    except OSError:
        print("⚠ Could not write to file, please check if the file is open in another program or if you have permission to write to the file!")
        return

    print("\n✓ Song deleted successfully.")
    if record_removed:
        print("✓ Related listening record removed successfully.")
    else:
        print("⚠ No related listening record was found.")

# ===============================================================
# @@4. Log listening activity
# ===============================================================

def find_song_index(lines, song_id):
    """Return the position of song_id in lines. It will show '-1' if not found."""

    for i in range(len(lines)):
        line = lines[i]

        if line.startswith('#') or line.strip() == "":
            continue                # skips the header & blank lines
        parts = line.split("|")

        if parts[0].strip().upper() == song_id.strip().upper():
            return i                # If checked exist -> show index number

    return -1                       # Return -1 if not found -> reuse back later in log_listening function

def ask_plays():
    """Ask for additional plays by the user in integer."""

    print("\nType 'CANCEL' to go back.")
    while True:
        additional_plays = input("Additional plays ► ").strip()
        if additional_plays.upper() == "CANCEL":
            print("← Cancelled adding additional plays.")
            return None
        try:
            plays = int(additional_plays)
        except ValueError:
            print("⚠ Invalid input. Please enter a whole number.")
        else:
            if plays >= 0:
                return plays
            print("⚠ Plays cannot be negative value!")

def ask_rating(current_rating):
    """Ask for rating until a whole number from 1 to 5 is entered"""

    while True:
        rating_text = input("New rating (1-5, or 'N' to keep old rating) ► ").strip()
        if rating_text.upper() == "CANCEL":
            print("← Cancelled updating the rating.")
            return None
        if rating_text.upper() == "N":        # return back the current rating if the user enters 'N'
            return current_rating
            
        try:
            final_rating = int(rating_text)
        except ValueError:
            print("⚠ Rating must be a number between 1 and 5.")
        else:
            if 1 <= final_rating <= 5:
                return final_rating
            print("⚠ Rating must be a number between 1 and 5.")

def show_one_log_listening(song, plays, rating):
    """Print only one song's details and listening data in table format."""

    if 1 <= rating <= 5:
        rating_text = str(rating)
    else:
        rating_text = "NA"

    print("-"*65)
    print(f"{'ID':<5}{'TITLE':<19}{'ARTIST':<16}{'GENRE':<11}{'PLAYS':>7}{'RATING':>7}")
    print("-"*65)
    print(f"{song[0]:<5}{song[1][:18]:<19}{song[2][:15]:<16}{song[3][:10]:<11}{plays:>7}{rating_text:>7}")
    print("-"*65)

def log_listening():
    """Add additional plays and new rating for the songs."""

    print("\n===================== Log Listening Activity ====================")
    songs = display_song_library(False)
    if len(songs) == 0:
        return

    while True:
        lines = read_lines(LISTENING_FILE)
        if len(lines) == 0:
            print("⚠ No listening records to update.")
            return

        print("Type 'CANCEL' to go back to the Main Menu.")
        result = ask_existing_song_id("Song ID ► ")
        song_id = result[0]
        song = result[1]
        if song_id is None:
            print("← Cancelled log listening activity.")
            return

        index = find_song_index(lines, song_id)
        if index == -1:        # stores from find_song_index function
            print(f"⚠ Song ID {song_id} has no listening record.")
            continue

        parts = lines[index].split("|")
        try:
            current_plays = int(parts[1].strip())                           # Shows current play count
            current_rating = int(parts[2].strip())                          # Shows current rating
        except(ValueError, IndexError):
            print(f"⚠ Record for {song_id} is damaged. Check the file")    # Damaged line in the file
            continue

        print("\nCurrent listening data:")
        show_one_log_listening(song, current_plays, current_rating)

        added_plays = ask_plays()
        if added_plays is None:
            continue
        new_plays = current_plays + added_plays                             # Add the current plays + added plays
        
        new_rating = ask_rating(current_rating)                             # Update the rating as new_line
        if new_rating is None:
            continue

        new_line = song_id + "|" + str(new_plays) + "|" + str(new_rating)
        lines[index] = new_line + "\n"                                      # Update the line with index

        try:
            write_lines_safely(LISTENING_FILE, lines)
        except OSError:                                 # if the file was locked (no permission)
            print(f"⚠ Could not save the file. Close {LISTENING_FILE} and try again.")
            continue
        print("\n✓ Listening activity saved!")
        print("Updated listening data:")
        show_one_log_listening(song, new_plays, new_rating)
        print()

# ===============================================================
# @@5. Display Playlist
# ===============================================================
    
def get_playlists_with_mood():
    playlists={}
    for line in read_lines(PLAYLISTS_FILE):
        parts=line.strip().split("|")                                              #split With |
        if len(parts)>=3:                                                          #skip incomplete lines
            playlists[parts[0].strip().upper()]=[parts[1].strip(),parts[2].strip()]
    return playlists

def get_listening():
    listening={}
    for line in read_lines(LISTENING_FILE):                                         #read one line at a time
        parts=line.strip().split("|")
        if len(parts)>=3:
            try:
                listening[parts[0].strip().upper()]=[int(parts[1]),int(parts[2])]
            except ValueError:                                                       # not a number, so skip the line
                pass
    return listening

def get_songs_in_playlist(playlist_id):
    songs=[]
    for line in read_lines(SONGS_FILE):
        parts=line.strip().split("|")
        if len(parts)>=5 and parts[4].strip().upper()==playlist_id:
            songs.append([parts[0].strip().upper(),parts[1].strip(),parts[2].strip(),parts[3].strip()])
    return songs

def show_playlist_songs(playlists, playlist_id):
    """Print the songs of one playlist, sorted by title (A-Z)."""
    
    songs=get_songs_in_playlist(playlist_id)            #songs in the chosen playlist
    listening=get_listening()                           #plays and ratings of all songs

    title_first = []                                    # list to sort the songs by the song name
    for song in songs:
        title_first.append([song[1].lower(), song])     # put lowercase title fisrt for sorting
    title_first.sort()                                  # sort A to Z
 
    songs = []                                          # list to take only the song name
    for item in title_first:
        songs.append(item[1])                            #take the song back, now in order

    print(f"\nPlaylist ID: {playlist_id} | Playlist: {playlists[playlist_id][0]} | Mood: {playlists[playlist_id][1]}")
    if len(songs)==0:                                     
        print("⚠ This playlist has no songs yet.")
        return                                             

    print("-"*65)
    print(f"{'NO':<4}{'TITLE':<20}{'ARTIST':<16}{'GENRE':<11}{'PLAYS':>7}{'RATING':>7}")
    print("-"*65)
    number=1

    for song in songs:
        if song[0] in listening:
            plays=listening[song[0]][0]
            rating=listening[song[0]][1]
        else:
            plays=0
            rating=0
        if rating>=1 and rating<=5:                           #valid rating is 1 to 5
            rating_text=str(rating)
        else:
            rating_text="NA"
        print(f"{number:<4}{song[1][:19]:<20}{song[2][:15]:<16}{song[3][:10]:<11}{plays:>7}{rating_text:>7}")
        number+=1

    print("-"*65)
    print("Total songs: "+str(len(songs)))                      #number of songs

def write_lines_safely(filename, lines):
    """Overwrite the file with the given lines."""
    file = open(filename, "w")                                   #replaces everything in the file "w"
    for line in lines:
        file.write(line)
    file.close()

# Playlist management / Add / Edit / Delete (no duplicate IDs or names)
def check_valid_playlist_id_format(playlist_id):
    """Playlist ID must be 'P' followed by digits, e.g. P01, P02."""
    if len(playlist_id) != 3 or playlist_id[0] != "P":                    #must be 3 characters and start with P
        return False                                                      #wrong format
    return playlist_id[1:].isdigit()                                      #True if the last two characters are digits

def playlist_name_exists(name, ignore_id=None):
    """Case-insensitive duplicate check ('Gym' = 'gym').
    ignore_id lets a playlist keep its own name while being edited."""
    playlists = get_playlists_with_mood()                                  #get all playlist from the file

    for pid in playlists:                                                  #pid = one playlist ID at a time
        if pid != ignore_id and playlists[pid][0].lower() == name.lower():
            return True                                                     #name is already used
    return False                                                            #name is free

def display_playlist_library():
    """Print all the playlists from playlists.txt in a table format."""

    playlists = get_playlists_with_mood()
    print("Total playlists: " + str(len(playlists)))                          #number of playlists
    
    if len(playlists) == 0:
        print("⚠ No playlists yet")
    else:
        print("-"*65)
        print(f"{'PLAYLIST ID':<16}{'PLAYLIST NAME':<26}{'MOOD':<23}")
        print("-"*65)
        for pid in sorted(playlists):                                          #go through the IDs in order
            print(f"    {pid:<12}{playlists[pid][0][:25]:<26}{playlists[pid][1][:22]:<23}")
        print("-"*65)
    return playlists                                                           #Edit and Delete use this too

def create_new_playlist_id():
    while True:                                                                 #repeat until the ID is valid
        #remove space, p06 -> p06
        playlist_id = input("Enter new Playlist ID ► ").strip().upper()
        if playlist_id == "CANCEL":                                              
            return None
        elif playlist_id == "":                                                  #nothing typed
            print("⚠ Playlist ID cannot be empty.")
        elif not check_valid_playlist_id_format(playlist_id):                     #wrong format 
            print("⚠ Playlist ID is not in the correct format (example: P01).")
        elif playlist_id in get_playlists_with_mood():
            print("⚠ Playlist ID already exists, please enter a different ID!")
        else:
            return playlist_id

def get_new_playlist_name():
    while True:                                                          #repeat untill the name is valid
        name = get_text("Playlist name ► ")
        if name is None:
            return None
        if playlist_name_exists(name):
            print(f"⚠ Playlist name: {name} already exists, please enter a different name!")
        else:
            return name

def ask_keep_or_new_playlist_value(prompt, current_value, check_name=False, own_id=None):
    """Enter keeps the current value. Returns None if the user types CANCEL."""
    while True:
        text = input(prompt).strip()
        if text == "":
            return current_value
        elif text.upper() == "CANCEL":
            return None
        elif "|" in text:
            print("⚠ This '|' character is not allowed!")
        elif len(text) > 50:
            print("⚠ Maximum of 50 characters allowed only!")
        elif check_name and playlist_name_exists(text, own_id):
            print(f"⚠ Playlist name: {text} already exists, please enter a different name!")
        else:
            return text

def add_playlist():
    print("\n1. Add New Playlist")
    display_playlist_library()                                                  #show the current playlists 
    print("Please enter the valid playlist ID. (Type 'CANCEL' to go back.)")

    playlist_id = create_new_playlist_id()                                       #step 1: ask for a new ID
    if playlist_id is None:                                
        print("← Cancelled adding a new playlist.")
        return                                                                   #stop nothing is saved
    name = get_new_playlist_name()                                               #step 2: ask for the name
    if name is None:                                                             #user typed CANCEL
        print("← Cancelled adding a new playlist.")
        return 
    mood = get_text("Mood (e.g. Study, Workout, Chill, Road Trip) ► ")            #step 3: ask for the mood
    if mood is None:
        print("← Cancelled adding a new playlist.")
        return

    try:
        file = open(PLAYLISTS_FILE, "a")                                            # "a" adds to the end of the file
        file.write(f"{playlist_id}|{name}|{mood}\n")                                # save
        file.close()
    except OSError:
        print("⚠ Could not write to file, please check if the file is open in another program or if you have permission to write to the file!")
        return
    print(f"✓ Playlist {playlist_id} - {name} ({mood}) added successfully.")

def edit_playlist():
    print("\n2. Edit Playlist")

    playlists = display_playlist_library()                                     # show the table and keep the playlists
    print("Please enter the valid playlist ID. (Type 'CANCEL' to go back.)")
    if len(playlists) == 0:                                                    # nothing to edit
        return
    # ask which playlist to edit
    playlist_id = get_playlist_id(playlists, "Playlist ID to edit ► ")
    if playlist_id is None:                                                     # user typed cancel
        print("← Cancelled editing playlist.")
        return

    old_name, old_mood = playlists[playlist_id]                                 # get the current name and mood
    print(f"Current name: {old_name}")
    #true = also check for a duplicate name
    new_name = ask_keep_or_new_playlist_value("New name (Enter to keep) ► ", old_name, True, playlist_id)
    if new_name is None:
        print("← Cancelled editing playlist.")
        return
    print(f"Current mood: {old_mood}")
    # ask for the new mood
    new_mood = ask_keep_or_new_playlist_value("New mood (Enter to keep) ► ", old_mood)
    if new_mood is None:
        print("← Cancelled editing playlist.")
        return

    if new_name == old_name and new_mood == old_mood:                        #nothing was changed
        print("No changes were made since the edited names were the same.")
        return

    new_lines = []                                                             #new content for the file
    for line in read_lines(PLAYLISTS_FILE):                                     #read one line at a time
        parts = line.strip().split("|")
        # this is the playlist being edited
        if len(parts) >= 3 and parts[0].strip().upper() == playlist_id:
            # put the new details
            new_lines.append(f"{playlist_id}|{new_name}|{new_mood}\n")
        else:                                                                 #other playlists stay the same
            new_lines.append(line if line.endswith("\n") else line + "\n")     #kepp the line, add a line brake if missing
    try:
        write_lines_safely(PLAYLISTS_FILE, new_lines)
    except OSError:
        print("⚠ Could not write to file, please check if the file is open in another program or if you have permission to write to the file!")
        return
    print(f"✓ Playlist {playlist_id} updated successfully!")

def delete_playlist():
    print("\n4. Delete Playlist")
    print("Please enter the valid playlist ID. (Type 'CANCEL' to go back.)\n")
    playlists = display_playlist_library()

    if len(playlists) == 0:
        return
   # ask which playlist to delete
    playlist_id = get_playlist_id(playlists, "Playlist ID to delete ► ")
    if playlist_id is None:
        print("← Cancelled deleting playlist.")
        return
    #songs inside this playlist
    songs = get_songs_in_playlist(playlist_id)
    song_ids = []                               #lsit of their song IDs
    for song in songs:
        song_ids.append(song[0])                # keep only the ID

    print(f"✓ Found: {playlists[playlist_id][0]} ({playlists[playlist_id][1]})")
    if len(songs) > 0:                       # warn the user that songs will be deleted too
        print(f"⚠ Warning: this playlist has {len(songs)} song(s). They will be deleted too, together with their listening records.")

    while True:    # for repeat until the user types Y or N
        confirm = input("Confirm deletion (Y/N) ► ").strip().upper()
        if confirm in ("Y", "N"):         # Valid answer
            break
        print("⚠ Please enter Y or N only.")
        
    if confirm == "N":
        print("← Deletion cancelled. The playlist was not deleted.")
        return

    # Prepare all three files first, then write, so they stay in sync
    playlist_lines = []
    for line in read_lines(PLAYLISTS_FILE):
        # not the deleted playlist, so keep it
        if line.strip().split("|")[0].strip().upper() != playlist_id:
            playlist_lines.append(line if line.endswith("\n") else line + "\n")

    song_lines = []
    for line in read_lines(SONGS_FILE):
        parts = line.strip().split("|")
        if not (len(parts) >= 5 and parts[4].strip().upper() == playlist_id):
            song_lines.append(line if line.endswith("\n") else line + "\n")

    listening_lines = []
    for line in read_lines(LISTENING_FILE):
        if line.strip().split("|")[0].strip().upper() not in song_ids:
            listening_lines.append(line if line.endswith("\n") else line + "\n")

    try:
        write_lines_safely(PLAYLISTS_FILE, playlist_lines)
        if len(songs) > 0:   # only if the playlist had songs
            write_lines_safely(SONGS_FILE, song_lines)
            write_lines_safely(LISTENING_FILE, listening_lines)
    except OSError:
        print("⚠ Could not write to file, please check if the file is open in another program or if you have permission to write to the file!")
        return
    print("✓ Playlist deleted successfully.")
    if len(songs) > 0:
        print(f"✓ {len(songs)} song(s) and their listening records were removed successfully.")

def manage_playlists():
    """Option 5: playlist list (pick one to display) with Add / Edit / Delete under it."""

    while True:               # for keep showing the menu until 5 no 5
        playlists = get_playlists_with_mood()
        print("\n======================== Display Playlist =======================")

        display_playlist_library()        
        print(f"\nControl Functions (Type the control number)")
        print("    1. Add")
        print("    2. Edit")
        print("    3. Display")
        print("    4. Delete")
        print("    5. Back")

        while True:         # repeat until the choice 1-5
            choice = input("Please enter the control number (1-5) ► ").strip().upper()

            if choice == "":
                print("⚠ The control number cannot be empty. Please enter the control number.")
                continue
            elif choice == "CANCEL":
                print("← Control number choosing cancelled.")
                return

            try:
                choice = int(choice)        # converting the string input value of choice to integer value
            except ValueError:              # user typed text, not a number
                print("⚠ Invalid input. Please enter the number not text.")
            else:                           #runs only if int() worked
                if 1 <= choice <= 5:
                    break
                print("⚠ Invalid choice. Please enter the number between 1-5.")

        if choice == 1:
            add_playlist()
        elif choice == 2:
            edit_playlist()
        elif choice == 3:
            while True:
                print("Choose the valid ID or type 'CANCEL' to go back.")
                # ask with playlist to show
                playlist_id = get_playlist_id(playlists, "Playlist ID to display ► ")
                if playlist_id is None:
                    print("← Back to the Playlist Menu.")
                    break                                      # back to playlist Menu
                else:
                    #print its songs
                    show_playlist_songs(playlists, playlist_id)
        elif choice == 4:
            delete_playlist()
        elif choice == 5:
            print("← Back to the Main Menu.")
            return

# ===============================================================
# @@6. Generate Listening Summary
# ===============================================================

def get_songs():
    songs = {}
    for line in read_lines(SONGS_FILE):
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

"""To process the data for summary generation"""
def create_summary_data():
    playlists = get_playlists()
    songs = get_songs()
    listening = get_listening()

    playlist_counts = {}
    for pid in playlists:
        playlist_counts[pid] = 0 # O makes empty playlist appear in final

    max_song_plays = 0
    top_songs = []
    genre_plays = {}
    max_song_rating = 0
    top_rated_songs = []
    genre_rating_total = {}
    genre_rating_count = {}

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
        if song_id in listening:
            plays = listening[song_id][0]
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

        # Rating for each song (0 = unrated)
        if song_id in listening:
            rating = listening[song_id][1]
        else:
            rating = 0

        # Top-rated songs
        if rating > max_song_rating:
            max_song_rating = rating
            top_rated_songs = [title]
        elif rating == max_song_rating and rating > 0:
            top_rated_songs.append(title)

        # Ratings per genre (only rated songs count)
        if rating > 0:
            if genre in genre_rating_total:
                genre_rating_total[genre] = genre_rating_total[genre] + rating
                genre_rating_count[genre] = genre_rating_count[genre] + 1
            else:
                genre_rating_total[genre] = rating
                genre_rating_count[genre] = 1
                
    """ Find winning genre """
    top_genres = []
    max_genre_plays = 0

    for genre in genre_plays:
        total = genre_plays[genre]
        if total > max_genre_plays:
            max_genre_plays = total
            top_genres = [genre] # To ensure multiple genres can win the top spot
        elif total == max_genre_plays and total > 0:
            top_genres.append(genre)

    top_rated_genres = []
    max_genre_rating = 0

    for genre in genre_rating_total:
        average = round(genre_rating_total[genre] / genre_rating_count[genre], 2)

        if average > max_genre_rating:
            max_genre_rating = average
            top_rated_genres = [genre]
        elif average == max_genre_rating:
            top_rated_genres.append(genre)

    return playlists, playlist_counts, top_songs, max_song_plays, top_genres, max_genre_plays, top_rated_songs, max_song_rating, top_rated_genres, max_genre_rating

def generate_summary():
    playlists, playlist_counts, top_songs, max_song_plays, top_genres, max_genre_plays, top_rated_songs, max_song_rating, top_rated_genres, max_genre_rating = create_summary_data() # Assign each value back to use

    print("\n======================= Listening Summary =======================")

    if len(playlist_counts) == 0:
        print("⚠ No playlists or songs found.")
    else:
        """Warn if point to missing playlist"""
        for pid in sorted(playlist_counts):
            if pid in playlists:
                name = playlists[pid]
            else:
                name = "⚠ Unknown playlist"
            print(f"Songs in {name} ({pid}): {playlist_counts[pid]}")

    """ Display the highlights """

    if len(top_songs) > 0:
        print(f"\n★ Most-Played Song: {', '.join(top_songs)} ({max_song_plays} plays)")
    else:
        print("Most-Played Song: None")

    if len(top_genres) > 0:
        print(f"★ Genre with Most Plays: {', '.join(top_genres)} ({max_genre_plays} plays)")
    else:
        print("Genre with Most Plays: None")

    if len(top_rated_songs) > 0:
        print(f"★ Top-Rated Song: {', '.join(top_rated_songs)} ({max_song_rating}/5)")
    else:
        print("Top-Rated Song: None")

    if len(top_rated_genres) > 0:
        print(f"★ Genre with Highest Rating: {', '.join(top_rated_genres)} (average {max_genre_rating}/5)")
    else:
        print("Genre with Highest Rating: None")

# ===============================================================
# @@7. Export Summary to File
# ===============================================================

def export_summary():
    print("\nGenerating listening summary ...")
    playlists, playlist_counts, top_songs, max_song_plays, top_genres, max_genre_plays, top_rated_songs, max_song_rating, top_rated_genres, max_genre_rating = create_summary_data() # Assign each value back to use

    """ Playlist counts """
    output_lines = []
    if len(playlist_counts) == 0:
        output_lines.append("⚠ No playlists or songs are found.")
    else:
        for pid in sorted(playlist_counts):
            output_lines.append(f"Songs in {pid}: {playlist_counts[pid]}")
    output_lines.append("")         # adding blank line before the main highlights

    """ Validation """
    if len(top_songs) > 0:
        output_lines.append(f"★ Most-Played Song: {', '.join(top_songs)} ({max_song_plays})")
    else:
        output_lines.append("Most-Played song: None")
    
    if len(top_genres) > 0:
        output_lines.append(f"★ Genre with Most Plays: {', '.join(top_genres)} ({max_genre_plays})")
    else:
        output_lines.append("Genre with Most Plays: None")

    if len(top_rated_songs) > 0:
        output_lines.append(f"★ Top-Rated Song: {', '.join(top_rated_songs)} ({max_song_rating}/5)")
    else:
        output_lines.append("Top-Rated Song: None")

    if len(top_rated_genres) > 0:
        output_lines.append(f"★ Genre with Highest Rating: {', '.join(top_rated_genres)} (average {max_genre_rating}/5)")
    else:
        output_lines.append("Genre with Highest Rating: None")

    """ Writing lines into summary.txt """
    print("Writing file: summary.txt")
    try:
        file = open(SUMMARY_FILE, "w", encoding="utf-8")    # allows to use unicode symbols in writing file
        for line in output_lines:
            file.write(line + "\n")
        file.close()
    except OSError:
        print("⚠ Could not write to summary.txt, please check if the file is open in another program!")
        return
    
    print("✓ Summary exported successfully!\n")
    print("File contents:")
    for line in output_lines:
        print(line)

# ===============================================================
# @@0. Main Menu & @@8. Exit
# ===============================================================

def show_menu():
    """Print the main menu options."""

    print()
    print("=" * 65)
    print("                ♪ SUNWAY MUSIC PLAYLIST MANAGER ♪                ")
    print("=" * 65)
    print(
        "                  1. Add New Song\n"
        "                  2. Update Song Details\n"
        "                  3. Delete a Song\n"
        "                  4. Log Listening Activity\n"
        "                  5. Display Playlist\n"
        "                  6. Generate Listening Summary\n"
        "                  7. Export Summary to File\n"
        "                  8. Exit"
    )
    print("~" * 65)

def get_choice():
    """Ask until the user enters a valid number from 1 to 8."""

    while True:
        menu_num = input("Please choose the menu number (1-8) ► ").strip()

        if menu_num == "":
            print("⚠ The menu number cannot be empty. Please enter something.")
            continue

        try:
            menu_num = int(menu_num)            # converting string data type menu_num input to integer
        except ValueError:
            print("⚠ Invalid input. Please enter the menu number (1-8).")
        else:
            if 1 <= menu_num <= 8:
                print("~" * 65)
                return menu_num
            print("⚠ Invalid choice. Please enter the menu number (1-8).")

def main():
    """Run the program until the user enter the choice number 8 to Exit"""
    running = True

    while running:            # While running is True -> keeps running the program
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
            manage_playlists()
        elif menu_num == 6:
            generate_summary()
        elif menu_num == 7:
            export_summary()
        elif menu_num == 8:    # Display the exit display, show good back text and end the program
            print("\n============================== Exit =============================")
            print("♫ Thank you so much for using ♪ SUNWAY MUSIC PLAYLIST MANAGER ♪.\n♫ Come back for more incredible experience!")
            print("~"*65 + "\n")
            running = False    # Turns running to False and ends the program

if __name__ == "__main__":
    main()

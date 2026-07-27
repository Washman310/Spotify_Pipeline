import pandas as pd

null = '-'

# Load the dataset
billboard = pd.read_csv('/home/project/running_files/raw_data/billboard_top_50_streaming_songs.csv')

# Drop the 'Image URL' column
billboard = billboard.drop('Image URL', axis=1)

# Convert 'Date' to datetime
billboard['Date'] = pd.to_datetime(billboard['Date'])

# Define the true artist names that happen to include characters used as delimiters elsewhere
exceptions = {
    'Dan + Shay', 'Charlie XCX', 'DMX', 'Lil Nas X', 'Lil Xan',
    'PARTYNEXTDOOR', 'THE ANXIETY', 'Xavi', 'XXXTENTACION', 'Gera MX', 'John & Yoko/The Plastic Ono Band',
    'The Orchestra & Chorus Of Gordon Jenkins', 'Martin Garrix', '6ix9ine', 'Bebe Rexha',
    'DJ Suede The Remix God', 'Foxes', 'Blxst', 'Skrillex', 'Sexyy Red', 'Pentatonix',
    'Famous Dex', 'DannyLux', 'Fleet Foxes', 'Sophie Ellis-Bextor', 'Ari Lennox', 'Ava Max',
    'Alex Clare', 'Tyler, The Creator', 'Macklemore & Ryan Lewis'
}

# Define delimiters in order of priority
delimiters = [' + ', ' Featuring ', ' Feat. ', ' With ', ' And ', 'Duet With', '|', ':', ' & ', ' X ', ' x ']

# Function to handle artist name extraction
def extract_artists(artist):
    # Handle exceptions
    if any(exc in artist for exc in exceptions):
        main_artist = [exc for exc in exceptions if exc in artist][0]
        remaining = artist.replace(main_artist, "").strip()
        featured_artist = remaining if remaining else None
        return [main_artist] + ([featured_artist] if featured_artist else [])

    # Parse the artist string using delimiters
    for delimiter in delimiters:
        if delimiter in artist:
            parts = artist.split(delimiter, -1)
            break
    else:
        return [artist]

    # Clean parts and handle extra elements
    parts = [part.strip() for part in parts]
    if len(parts) > 2:
        parts = parts[:2]

    # Further split the second part to ensure no additional delimiters
    if len(parts) > 1:
        remaining_part = parts[1]
        for delimiter in delimiters:
            if delimiter in remaining_part:
                secondary_parts = remaining_part.split(delimiter, -1)
                remaining_part = secondary_parts[0].strip()
                break
        parts[1] = remaining_part

    return parts

# Apply the function to the 'Artist' column and create a list of parsed artists
billboard['Parsed Artists'] = billboard['Artist'].apply(extract_artists)

# Extract main artist and featured artist
billboard['Artist'] = billboard['Parsed Artists'].apply(lambda x: x[0] if len(x) > 0 else None)
billboard['Featured Artist'] = billboard['Parsed Artists'].apply(lambda x: x[1] if len(x) > 1 else None)

# Drop the temporary 'Parsed Artists' column
billboard = billboard.drop('Parsed Artists', axis=1)

# Ensure 'Weeks in Charts' is a string (for the '-' value)
billboard['Weeks in Charts'] = billboard['Weeks in Charts'].astype(str)

# Sort the DataFrame by Song, Artist, and Date
billboard = billboard.sort_values(by=['Song', 'Artist', 'Date'])

# Initialize a new column for the correct peak position
billboard['Correct Peak Position'] = billboard['Rank']

# Iterate and update the peak position
for song, group in billboard.groupby(['Song', 'Artist']):
    min_peak = float('inf')
    for idx in group.index:
        # If it's the first appearance of the song, set the peak position to the rank of that week
        if billboard.at[idx, 'Weeks in Charts'] == null:
            billboard.at[idx, 'Correct Peak Position'] = billboard.at[idx, 'Rank']
        else:
            min_peak = min(min_peak, billboard.at[idx, 'Rank'])
            billboard.at[idx, 'Correct Peak Position'] = min_peak

# Replace the existing 'Peak position' column with the correct values
billboard['Peak Position'] = billboard['Correct Peak Position']

# Drop duplicate column
billboard = billboard.drop('Correct Peak Position', axis=1)

# Change order of columns so that Artist is first
billboard = billboard[['Artist', 'Date', 'Song', 'Rank', 'Last Week', 'Peak Position', 'Weeks in Charts', 'Featured Artist']]

# Change all '-' to 1 in 'Weeks in Charts'
billboard['Weeks in Charts'] = billboard['Weeks in Charts'].replace('-', '1')

# Save the cleaned DataFrame
billboard.to_csv('/home/project/running_files/scripts/spotify/billboard.csv', index = False)
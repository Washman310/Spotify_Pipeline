import requests
import json
import pandas as pd
import numpy as np

# get access token from spotify
client_id = 'd7357ef3c95241bf94deae6da8e727aa'
client_secret = '4c58c020520749e5bd17ab936604ab9b'

auth_url = 'https://accounts.spotify.com/api/token'

auth_response = requests.post(auth_url,
                              {'grant_type': 'client_credentials',
                               'client_id': client_id,
                               'client_secret': client_secret})

auth_response_data = auth_response.json()
access_token = auth_response_data['access_token']

# formatting for call to api endpoints
headers = {'Authorization': 'Bearer ' + access_token}

# playlist id
playlist_id = '2YRe7HRKNRvXdJBp9nXFza'

playlist = []

# call playlist api 5 times (100 songs each)
for i in range(0, 5):
    # first call has no offset
    if i == 0:
        playlist_data = requests.get('https://api.spotify.com/v1/playlists/' + playlist_id + '/tracks', headers=headers)
        playlist_data = playlist_data.json()
        playlist.extend(playlist_data['items'])
    # subsequent calls offset by 100 each time
    else:
        offset = i*100
        playlist_data = requests.get('https://api.spotify.com/v1/playlists/' + playlist_id + '/tracks?offset=' + str(offset), headers=headers)
        playlist_data = playlist_data.json()
        playlist.extend(playlist_data['items'])

# get song ids, album ids, and artist ids
song_ids = []
album_ids = []
artist_ids = []

for track in playlist:
    song_ids.append(track['track']['id'])
    album_ids.append(track['track']['album']['id'])
    
    for artist in track['track']['artists']:
        artist_ids.append(artist['id'])
        
# convert each id list into a list of lists
# (because spotify can only handle a certain number of ids in one call)
split_song_ids = [song_ids[i: i+50] for i in range(0, len(song_ids), 50)]
split_album_ids = [album_ids[i: i+20] for i in range(0, len(album_ids), 20)]
split_artist_ids = [artist_ids[i: i+50] for i in range(0, len(artist_ids), 50)]


# call song api
songs = []
for song_list in split_song_ids:
    ids = ','.join(song_list)
    
    song_data = requests.get('https://api.spotify.com/v1/tracks?ids=' + ids, headers=headers)
    song_data = song_data.json()
    
    songs.append(pd.DataFrame(song_data['tracks']))

# call album api
albums = []
for album_list in split_album_ids:
    ids = ','.join(album_list)
    
    album_data = requests.get('https://api.spotify.com/v1/albums?ids=' + ids, headers=headers)
    album_data = album_data.json()
    
    albums.append(pd.DataFrame(album_data['albums']))


# call artist api
artists = []
for artist_list in split_artist_ids:
    ids = ','.join(artist_list)
    
    artist_data = requests.get('https://api.spotify.com/v1/artists?ids=' + ids, headers=headers)
    artist_data = artist_data.json()
    
    artists.append(pd.DataFrame(artist_data['artists']))


# concat song api data into one dataframe
songs_df = pd.concat(songs)

# extract artist names and ids
songs_df['artist_names'] = songs_df['artists'].apply(lambda x: [artist['name'] for artist in x])
songs_df['artist_ids'] = songs_df['artists'].apply(lambda x: [artist['id'] for artist in x])

# extract album name and id
songs_df['album_name']= songs_df['album'].apply(lambda x: x['name'])
songs_df['album_id']= songs_df['album'].apply(lambda x: x['id'])

# select columns and reset index
songs_df = songs_df[['id', 'name', 'artist_names', 'artist_ids', 'album_name', 'album_id', 'duration_ms', 'explicit', 'popularity']]
songs_df.reset_index(inplace = True, drop = True)

# concat album api data into one dataframe
albums_df = pd.concat(albums)

# extract artist names and ids
albums_df['artist_names'] = albums_df['artists'].apply(lambda x: [artist['name'] for artist in x])
albums_df['artist_ids'] = albums_df['artists'].apply(lambda x: [artist['id'] for artist in x])

# select columns and reset index
albums_df = albums_df[['id', 'name', 'artist_names', 'artist_ids', 'total_tracks', 'release_date', 'album_type', 'label', 'popularity']]
albums_df.reset_index(inplace = True, drop = True)

# concat artist api data into one dataframe
artist_df = pd.concat(artists)

# extract followers
artist_df['followers']= artist_df['followers'].apply(lambda x: x['total'])

# select columns and reset index
artist_df = artist_df[['id', 'name', 'followers', 'popularity']]
artist_df.reset_index(inplace = True, drop = True)


# Data cleaning for artists.csv and albums.csv


# drop duplicate entries of artists
artist_df = artist_df.drop_duplicates(subset='name')

# drop duplicate entries of albums
albums_df = albums_df.drop_duplicates(subset='name')


# fix release_date so that if only contain year, convert to 1/1/YYYY
def standardize_release_date(date):
    if pd.isna(date):
        return date
    try:
        # Try to parse the date as a full date
        parsed_date = pd.to_datetime(date, errors='coerce')
        if parsed_date:
            return parsed_date
    except:
        pass
    
    try:
        # Try to parse the date as a year
        parsed_year = pd.to_datetime(date, format='%Y', errors='coerce')
        if parsed_year:
            return pd.to_datetime(f'1/1/{parsed_year.year}')
    except:
        pass
    
    return date

albums_df['release_date'] = albums_df['release_date'].apply(standardize_release_date)


# create featuring artist columns for album table
albums_df['artist_id'] = albums_df['artist_ids'].apply(lambda x: x[0])
albums_df['artist_name'] = albums_df['artist_names'].apply(lambda x: x[0])
albums_df['ft_artist_id'] = albums_df['artist_ids'].apply(lambda x: x[1] if len(x) > 1 else np.nan)
albums_df['ft_artist_name'] = albums_df['artist_names'].apply(lambda x: x[1] if len(x) > 1 else np.nan)
albums_df['num_ft_artists'] = albums_df['artist_ids'].apply(lambda x: len(x) - 1)

# create featuring artist columns for songs table
songs_df['artist_id'] = songs_df['artist_ids'].apply(lambda x: x[0])
songs_df['artist_name'] = songs_df['artist_names'].apply(lambda x: x[0])
songs_df['ft_artist_id'] = songs_df['artist_ids'].apply(lambda x: x[1] if len(x) > 1 else np.nan)
songs_df['ft_artist_name'] = songs_df['artist_names'].apply(lambda x: x[1] if len(x) > 1 else np.nan)
songs_df['num_ft_artists'] = songs_df['artist_ids'].apply(lambda x: len(x) - 1)

# drop artist_ids and artist_names columns
albums_df.drop(['artist_ids', 'artist_names'], axis = 1, inplace = True)
songs_df.drop(['artist_ids', 'artist_names'], axis = 1, inplace = True)

# reorder columns
songs_df = songs_df[['id',
                     'name',
                     'artist_name',
                     'artist_id',
                     'ft_artist_name',
                     'ft_artist_id',
                     'album_name',
                     'album_id',
                     'num_ft_artists',
                     'duration_ms',
                     'explicit',
                     'popularity']]
albums_df = albums_df[['id',
                       'name',
                       'artist_name',
                       'artist_id',
                       'ft_artist_name',
                       'ft_artist_id',
                       'num_ft_artists',
                       'total_tracks',
                       'release_date',
                       'album_type',
                       'label',
                       'popularity']]

# save files to csv
songs_df.to_csv('/home/project/running_files/scripts/spotify/songs.csv', index = False)
albums_df.to_csv('/home/project/running_files/scripts/spotify/albums.csv', index = False)
artist_df.to_csv('/home/project/running_files/scripts/spotify/artists.csv', index = False)

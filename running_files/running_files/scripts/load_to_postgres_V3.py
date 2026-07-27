# This script creates a spotify database with our 5 datasets as tables. It assumes there exist .csv files in the 'spotify' folder that have columns corresponding to the columns created in postgres.


import psycopg2
import pandas as pd


conn = psycopg2.connect(
    host="172.18.0.1", 
    port=5432,
    database="postgres",
    user="jhu",
    password="jhu123")
conn.autocommit = True
cur = conn.cursor()

# Check if the spotify database exists
cur.execute("SELECT 1 FROM pg_database WHERE datname = 'spotify'")
exists = cur.fetchone()

# If not create new table with proper attributes in the "jhu" database and close cursor to "jhu"
if not exists:
    cur.execute('''CREATE DATABASE spotify''')

conn.commit()
conn.close()


#  connect to newly created "spotify" database
conn = psycopg2.connect(
    host="172.18.0.1",
    port=5432,
    database="spotify", 
    user="jhu",
    password="jhu123")
cur = conn.cursor()

# drop all tables if they exist to reset for ingestion
cur.execute('''DROP TABLE IF EXISTS songs CASCADE;
DROP TABLE IF EXISTS artists CASCADE;
DROP TABLE IF EXISTS albums CASCADE;
DROP TABLE IF EXISTS billboard CASCADE;
DROP TABLE IF EXISTS TopAlbums CASCADE''')
conn.commit()

# create songs table in postgres
cur.execute('''CREATE TABLE songs (
    id TEXT PRIMARY KEY,
    name VARCHAR(255),
    artist_name TEXT,
    artist_id TEXT,
    ft_artist_name TEXT,
    ft_artist_id TEXT,
    album_name VARCHAR(255),
    album_id VARCHAR(255),
    num_ft_artists INT,
    duration_ms INT,
    explicit BOOLEAN,
    popularity INT);''')
conn.commit

# create artists table in postgres
cur.execute('''CREATE TABLE artists (
    id TEXT PRIMARY KEY,
    name VARCHAR(255),
    followers INT,
    popularity INT);''')
conn.commit

# create albums table in postgres
cur.execute('''CREATE TABLE albums (
    id TEXT PRIMARY KEY,
    name VARCHAR(255),
    artist_name TEXT,
    artist_id TEXT,
    ft_artist_name TEXT,
    ft_artist_id TEXT,
    num_ft_artists INT,
    total_tracks INT,
    release_date DATE,
    album_type VARCHAR(50),
    label VARCHAR(255),
    popularity INT);''')
conn.commit

# create billboard table in postgres
cur.execute('''CREATE TABLE billboard (
    artist VARCHAR(255),
    date DATE,
    song VARCHAR(255),
    rank INT,
    last_week INT,
    peak_position INT,
    weeks_in_charts INT,
    featured_artist VARCHAR(255)) ;''')
conn.commit

# create topalbums table in postgres
cur.execute('''CREATE TABLE TopAlbums (
    album VARCHAR(255),
    year INT,
    ranking INT,
    artist VARCHAR(255),
    worldwide_sales_estimate INT, 
    cds INT,
    tracks INT,
    length INT,
    genre VARCHAR(255));''')
conn.commit

# copy each of the csv files into their respective table in postgres
def load_csv(table_name, file_path):
    with open(file_path, 'r') as f:
        cur.copy_expert(f"COPY {table_name} FROM STDIN WITH CSV HEADER DELIMITER ','", f)
    conn.commit()

# load csv files into tables
load_csv('songs', '/home/project/running_files/scripts/spotify/songs.csv')
load_csv('artists', '/home/project/running_files/scripts/spotify/artists.csv')
load_csv('albums', '/home/project/running_files/scripts/spotify/albums.csv')
load_csv('billboard', '/home/project/running_files/scripts/spotify/billboard.csv')
load_csv('TopAlbums', '/home/project/running_files/scripts/spotify/TopAlbums.csv')

# close the cursor and connection
cur.close()
conn.close()




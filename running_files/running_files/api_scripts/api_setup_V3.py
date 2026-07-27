from flask import Flask, request, jsonify
import pandas as pd
import requests
import json
import psycopg2

app = Flask(__name__)


# Define GET endpoint to return all the data in PostgresSQL table
@app.route('/api/get_albums', methods=['GET'])
def get_albums():
    # Retrieve data from the database

    # Create connection to database
    conn = psycopg2.connect(
        database="spotify",
        user='jhu',
        password='jhu123',
        host='172.18.0.1',
        port='5432'
    )

    #
    cursor = conn.cursor()

    #Select all from the table and fetch it
    cursor.execute("\
WITH top20albums AS ( \
	SELECT album, year, ranking, artist, worldwide_sales_estimate, cds, tracks, length, genre \
	FROM TopAlbums \
	WHERE year BETWEEN 2015 AND 2020 \
	ORDER BY worldwide_sales_estimate DESC \
	LIMIT 20 \
) \
SELECT t20.album AS album, \
	t20.artist AS artist, \
	t20.worldwide_sales_estimate AS worldwide_sales_estimate, \
	t20.tracks AS tracks, \
	t20.length AS length, \
	t20.genre AS genre, \
	COALESCE(talbums.popularity, 0) AS spotify_album_popularity, \
	tartists.followers AS spotify_artist_followers, \
	tartists.popularity AS spotify_artist_popularity, \
	tsongs.name AS spotify_charting_song \
FROM top20albums AS t20 \
LEFT JOIN albums AS talbums \
	ON t20.album = talbums.name AND LOWER(t20.artist) = LOWER(talbums.artist_name) \
LEFT JOIN artists AS tartists \
	ON LOWER(t20.artist) = LOWER(tartists.name) \
LEFT JOIN songs AS tsongs \
	ON talbums.id = tsongs.album_id\
 LIMIT 10;\
 ")
    rows = cursor.fetchall() 

    #choose rows to return in organized fashion
    data = [{'albums': row[0], 'artist': row[1], 'sales': row[2]} for row in rows]
    return jsonify(data)





@app.route('/api/get_songs', methods=['GET'])
def get_songs():
    # Retrieve data from the database

    # Create connection to database
    conn = psycopg2.connect(
        database="spotify",
        user='jhu',
        password='jhu123',
        host='172.18.0.1',
        port='5432'
    )

    #
    cursor = conn.cursor()

    #Select all from the table and fetch it
    cursor.execute("\
    WITH bb2015 AS ( \
	SELECT artist, song, featured_artist,\
		MAX(weeks_in_charts) AS total_weeks_charting, \
		MIN(rank) AS highest_rank, \
		ROUND(AVG(rank), 2) AS average_rank, \
		MIN(date) AS first_charting_week, \
		MAX(date) AS last_charting_week \
	FROM billboard \
	WHERE date BETWEEN '2015-01-01' AND '2015-12-31' \
	GROUP BY artist, song, featured_artist \
) \
 \
SELECT bb2015.artist as artist, \
	bb2015.song as song, \
	bb2015.featured_artist AS featured_artist, \
	bb2015.total_weeks_charting AS bb_total_weeks_charting, \
	bb2015.highest_rank AS bb_highest_rank, \
	bb2015.average_rank AS bb_average_rank, \
	bb2015.first_charting_week AS bb_first_charting_week, \
	bb2015.last_charting_week AS bb_last_charting_week, \
	tsongs.popularity AS spotify_popularity, \
	tsongs.album_name AS album, \
	topalbums.worldwide_sales_estimate AS album_sales, \
	topalbums.genre AS album_genre \
FROM bb2015 \
LEFT JOIN songs AS tsongs \
	ON bb2015.song = tsongs.name AND LOWER(bb2015.artist) = LOWER(tsongs.artist_name) \
LEFT JOIN topalbums \
	ON LOWER(tsongs.album_name) LIKE CONCAT(LOWER(topalbums.album), '%') AND LOWER(tsongs.artist_name) = LOWER(topalbums.artist) \
ORDER BY bb_total_weeks_charting DESC, bb_highest_rank DESC\
    ")
    rows = cursor.fetchall()

    #choose rows to return in organized fashion
    data = [{'song': row[0], 'name': row[1]} for row in rows]
    return jsonify(data)





# show information about all the songs by the specified artist
@app.route('/api/get_songs_by_artist', methods=['GET'])
def get_songs_by_artist():
    artist_name_api = request.args.get('artist_name')
    conn = psycopg2.connect(
        database="spotify",
        user='jhu',
        password='jhu123',
        host='172.18.0.1',
        port='5432'
    )
    cursor = conn.cursor()
    cursor.execute("""
    SELECT name, popularity, album_name
    FROM songs
    WHERE LOWER(artist_name) = LOWER(%s)
    """, (artist_name_api,))
    rows = cursor.fetchall()
    data = [{'song': row[0], 'popularity': row[1], 'album': row[2]} for row in rows]
    return jsonify(data)





# app to supply most pertinent information about the given artist in the database
@app.route('/api/get_artist_info', methods=['GET'])
def get_artist_info():
    artist_name_api = request.args.get('artist_name')
    conn = psycopg2.connect(
        database="spotify",
        user='jhu',
        password='jhu123',
        host='172.18.0.1',
        port='5432'
    )
    cursor = conn.cursor()
    cursor.execute("""
    SELECT name, followers, popularity
    FROM artists
    WHERE LOWER(name) = LOWER(%s)
    """, (artist_name_api,))
    artist_info = cursor.fetchone()
    
    cursor.execute("""
    SELECT name, popularity, album_name
    FROM songs
    WHERE LOWER(artist_name) = LOWER(%s)
    """, (artist_name_api,))
    songs = cursor.fetchall()

    cursor.execute("""
    SELECT album, worldwide_sales_estimate, genre
    FROM topalbums
    WHERE LOWER(artist) = LOWER(%s)
    """, (artist_name_api,))
    albums = cursor.fetchall()

    data = {
        'artist': {'name': artist_info[0], 'followers': artist_info[1], 'popularity': artist_info[2]},
        'songs': [{'song': row[0], 'popularity': row[1], 'album': row[2]} for row in songs],
        'albums': [{'album': row[0], 'sales': row[1], 'genre': row[2]} for row in albums]
    }
    return jsonify(data)




# top 10 artists by estimated worldwide sales
@app.route('/api/top_artists_by_sales', methods=['GET'])
def top_artists_by_sales():
    # Connect to the database
    conn = psycopg2.connect(
        database="spotify",
        user='jhu',
        password='jhu123',
        host='172.18.0.1',
        port='5432'
    )
    cursor = conn.cursor()

    # Execute the query
    cursor.execute("""
    SELECT artist, SUM(worldwide_sales_estimate) AS total_sales
    FROM topalbums
    GROUP BY artist
    ORDER BY total_sales DESC
    LIMIT 10
    """)
    
    # Fetch the results
    rows = cursor.fetchall()
    data = [{'artist': row[0], 'total_sales': row[1]} for row in rows]
    
    # Close the database connection
    cursor.close()
    conn.close()
    
    return jsonify(data)



# top 10 artists by popularity
@app.route('/api/top_artists_by_avg_popularity', methods=['GET'])
def top_artists_by_avg_popularity():
    # Connect to the database
    conn = psycopg2.connect(
        database="spotify",
        user='jhu',
        password='jhu123',
        host='172.18.0.1',
        port='5432'
    )
    cursor = conn.cursor()

    # Execute the query
    cursor.execute("""
    SELECT artist_name, ROUND(AVG(popularity)) as avgpop
    FROM songs
    GROUP BY artist_name
    ORDER BY avgpop DESC
    LIMIT 10
    """)
    
    # Fetch the results
    rows = cursor.fetchall()
    data = [{'artist_name': row[0], 'avgpop': row[1]} for row in rows]
    
    # Close the database connection
    cursor.close()
    conn.close()
    
    return jsonify(data)



# app that determines the most common collaborations among artists and fearued artists in songs
@app.route('/api/top_collaborations', methods=['GET'])
def top_collaborations():
    # Connect to the database
    conn = psycopg2.connect(
        database="spotify",
        user='jhu',
        password='jhu123',
        host='172.18.0.1',
        port='5432'
    )
    cursor = conn.cursor()

    # Execute the query
    cursor.execute("""
    SELECT artist_name, ft_artist_name, COUNT(*) AS collaboration_count
    FROM songs
    WHERE ft_artist_name IS NOT NULL
    GROUP BY artist_name, ft_artist_name
    ORDER BY collaboration_count DESC
    LIMIT 10
    """)
    
    # Fetch the results
    rows = cursor.fetchall()
    data = [{'artist_name': row[0], 'ft_artist_name': row[1], 'collaboration_count': row[2]} for row in rows]
    
    # Close the database connection
    cursor.close()
    conn.close()
    
    return jsonify(data)





if __name__ == '__main__':
    port = 8001
    app.run(debug=True, port=port)
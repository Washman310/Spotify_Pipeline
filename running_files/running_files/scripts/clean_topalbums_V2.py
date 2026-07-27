import pandas as pd

topalbums = pd.read_csv('/home/project/running_files/raw_data/Top10AlbumsbyYear.csv')

# Drop columns with transitive dependencies
topalbums = topalbums.drop(['Album Length', 'Hours', 'Minutes'], axis = 1)

# rename seconds column to length
topalbums = topalbums.rename(columns = {'Seconds' : 'Length (s)'})

# ensure all values of worldwide_sales_estimate is integers
topalbums['Worldwide Sales (Est.)'] = topalbums['Worldwide Sales (Est.)'].str.replace(',', '').astype(int)

# reorder to prepare for loading to postgres
topalbums = topalbums[['Album', 'Year', 'Ranking', 'Artist', 'Worldwide Sales (Est.)', 'CDs', 'Tracks', 'Length (s)', 'Genre']]

topalbums.to_csv('/home/project/running_files/scripts/spotify/TopAlbums.csv', index = False)
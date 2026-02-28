import pandas as pd
import geopandas as gpd
from shapely.geometry import Point

# Load data koordinat
df = pd.read_excel('data.xlsx')
df['latitude'] = df['latitude'].astype(str).str.replace(',', '.').astype(float)
df['longitude'] = df['longitude'].astype(str).str.replace(',', '.').astype(float)

# Cari bounding box dari data koordinat kita
min_lat, max_lat = df['latitude'].min(), df['latitude'].max()
min_lon, max_lon = df['longitude'].min(), df['longitude'].max()
print(f"Bounding box: lat {min_lat} ~ {max_lat} | lon {min_lon} ~ {max_lon}")

# Load GDB dengan filter bbox agar tidak load seluruh Indonesia
gdb_path = r"C:\Python\BPS\file\RBI10K_ADMINISTRASI_DESA_20230928.gdb"  # ganti path Anda
print("Loading GDB dengan filter bbox...")
gdf_desa = gpd.read_file(
    gdb_path, 
    layer="ADMINISTRASI_AR_DESAKEL",
    bbox=(min_lon, min_lat, max_lon, max_lat)  # filter wilayah relevan saja
)

print(f"Jumlah desa dimuat: {len(gdf_desa)}")
print(f"CRS GDB: {gdf_desa.crs}")

# Buat GeoDataFrame dari koordinat
geometry = [Point(lon, lat) for lat, lon in zip(df['latitude'], df['longitude'])]
gdf_points = gpd.GeoDataFrame(df, geometry=geometry, crs=gdf_desa.crs)

# Spatial join langsung tanpa konversi CRS
print("Spatial join...")
hasil = gpd.sjoin_nearest(
    gdf_points, 
    gdf_desa[['WADMKD', 'WADMKC', 'WADMKK', 'WADMPR', 'geometry']], 
    how='left'
)

hasil = hasil.rename(columns={
    'WADMKD': 'desa',
    'WADMKC': 'kecamatan',
    'WADMKK': 'kabupaten',
    'WADMPR': 'provinsi'
}).drop(columns=['geometry', 'index_right'])

# Tampilkan hasil
print("\nHasil:")
print(hasil[['latitude', 'longitude', 'desa', 'kecamatan', 'kabupaten', 'provinsi']].head(10))
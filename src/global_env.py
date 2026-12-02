import os
import pyproj

# Get the correct PROJ database directory
proj_dir = pyproj.datadir.get_data_dir()

# Override PostgreSQL's PROJ configuration
os.environ["PROJ_DATA"] = proj_dir
os.environ["PROJ_LIB"] = proj_dir

# Remove conflicting GDAL configuration
os.environ.pop("GDAL_DATA", None)

print("PROJ_DATA:", os.environ["PROJ_DATA"])
print("PROJ_LIB:", os.environ["PROJ_LIB"])

import rasterio
from rasterio.crs import CRS

# check if CRS in resterio works well
print(CRS.from_epsg(7850))

# Set AWS sign mode to not vaidate
os.environ["AWS_NO_SIGN_REQUEST"] = "YES"

print('Set "AWS_NO_SIGN_REQUEST" to "YES"')
"""Spatial weights for 514 kab/kota in an archipelago.

Queen contiguity leaves island districts without neighbours, so the analysis uses
k-nearest neighbours on representative points in an equal-area projection.
"""
import geopandas as gpd
from libpysal.weights import KNN

K_DEFAULT = 8


def knn_weights(frame: gpd.GeoDataFrame, k: int = K_DEFAULT, transform: str = "r"):
    points = frame.to_crs(6933).representative_point()
    w = KNN.from_dataframe(gpd.GeoDataFrame(geometry=points), k=k, use_index=False)
    w.transform = transform
    return w

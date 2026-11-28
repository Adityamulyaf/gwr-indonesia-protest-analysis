"""Independent Gaussian GWR using an SVD least-squares solver."""
import numpy as np


def haversine(target, train):
    lon, lat = np.radians(train).T
    x, y = np.radians(target)
    a = np.sin((lat-y)/2)**2 + np.cos(y)*np.cos(lat)*np.sin((lon-x)/2)**2
    return 12742 * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def bisquare(distance, k):
    if not 1 <= k <= len(distance):
        raise ValueError("Invalid neighbour count")
    radius = np.partition(distance, k-1)[k-1] * 1.0000001
    if radius <= 0:
        raise ValueError("Zero kernel radius")
    return np.maximum(1-(distance/radius)**2, 0)**2


def weighted(x, y, point, weights):
    root = np.sqrt(weights)
    design = x * root[:, None]
    beta, _, rank, sv = np.linalg.lstsq(design, y*root, rcond=None)
    if rank != x.shape[1]:
        raise ValueError("Rank-deficient weighted design")
    # Row mapping training responses to the predicted response at point.
    influence = np.linalg.lstsq(design.T, point, rcond=None)[0] * root
    return beta, point @ beta, influence, sv[0]/sv[-1]


def aicc(rss, n, trace):
    if rss <= 0 or n <= trace + 2:
        raise ValueError("Undefined Gaussian AICc")
    return n*(np.log(2*np.pi*rss/n)+(n+trace)/(n-trace-2))


def ordered(frame):
    codes = frame.bps_kabkota
    if not codes.is_unique or not codes.str.fullmatch(r"\d{4}").all():
        raise ValueError("Invalid region identifiers")
    return frame.sort_values("bps_kabkota").reset_index(drop=True)

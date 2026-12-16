from collections.abc import Sequence

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]

def minkowski_sum_polyline_disk(points: FloatArray, radius: float, tolerance: float) -> list[FloatArray]: ...
def minkowski_sum_polygon_disk(rings: Sequence[FloatArray], radius: float, tolerance: float) -> list[FloatArray]: ...

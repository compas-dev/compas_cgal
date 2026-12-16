from collections.abc import Sequence

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]

def polygon_union(polygons: Sequence[Sequence[FloatArray]]) -> list[list[FloatArray]]: ...
def polygon_intersection(a: Sequence[Sequence[FloatArray]], b: Sequence[Sequence[FloatArray]]) -> list[list[FloatArray]]: ...
def polygon_difference(a: Sequence[Sequence[FloatArray]], b: Sequence[Sequence[FloatArray]]) -> list[list[FloatArray]]: ...

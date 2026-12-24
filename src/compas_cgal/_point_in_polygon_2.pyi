from collections.abc import Sequence

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]
IntArray = NDArray[np.int32]

def bounded_side(points: FloatArray, rings: Sequence[FloatArray]) -> IntArray: ...

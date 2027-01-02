class Interpolation:
    """
    This is a class that implements the Linear interpolation operation of one-dimensional and two-dimensional data
    """

    def __init__(self):
        pass

    @staticmethod
    def _find_segment(xs, x):
        n = len(xs)
        if x <= xs[0]:
            return 0
        if x >= xs[-1]:
            return n - 2
        for i in range(n - 1):
            if xs[i] <= x <= xs[i + 1]:
                return i
        return n - 2

    @staticmethod
    def interpolate_1d(x, y, x_interp):
        """
        Linear interpolation of one-dimensional data.
        """
        result = []
        for xi in x_interp:
            i = Interpolation._find_segment(x, xi)
            x0, x1 = x[i], x[i + 1]
            y0, y1 = y[i], y[i + 1]
            if x1 == x0:
                result.append(y0)
            else:
                t = (xi - x0) / (x1 - x0)
                result.append(y0 + t * (y1 - y0))
        return result

    @staticmethod
    def interpolate_2d(x, y, z, x_interp, y_interp):
        """
        Bilinear interpolation of two-dimensional data.
        """
        result = []
        for xi, yi in zip(x_interp, y_interp):
            i = Interpolation._find_segment(x, xi)
            j = Interpolation._find_segment(y, yi)
            x0, x1 = x[i], x[i + 1]
            y0, y1 = y[j], y[j + 1]
            tx = 0.0 if x1 == x0 else (xi - x0) / (x1 - x0)
            ty = 0.0 if y1 == y0 else (yi - y0) / (y1 - y0)
            z00 = z[i][j]
            z01 = z[i][j + 1]
            z10 = z[i + 1][j]
            z11 = z[i + 1][j + 1]
            top = z00 + (z01 - z00) * ty
            bottom = z10 + (z11 - z10) * ty
            result.append(top + (bottom - top) * tx)
        return result
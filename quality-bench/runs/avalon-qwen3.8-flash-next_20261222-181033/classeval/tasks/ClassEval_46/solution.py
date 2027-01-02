class Interpolation:
    """
    This is a class that implements the Linear interpolation operation of one-dimensional and two-dimensional data
    """

    def __init__(self):
        pass

    @staticmethod
    def _interpolate_value(x, y, xi):
        """Linear interpolation of a single point, clamped outside the given range."""
        n = len(x)
        if n == 0:
            return 0.0
        if n == 1:
            return float(y[0])
        if xi <= x[0]:
            return float(y[0])
        if xi >= x[-1]:
            return float(y[-1])
        for i in range(n - 1):
            if x[i] <= xi <= x[i + 1]:
                x0, x1 = x[i], x[i + 1]
                y0, y1 = y[i], y[i + 1]
                if x1 == x0:
                    return float(y0)
                ratio = (xi - x0) / (x1 - x0)
                return float(y0 + (y1 - y0) * ratio)
        return float(y[-1])

    @staticmethod
    def interpolate_1d(x, y, x_interp):
        """
        Linear interpolation of one-dimensional data
        :param x: The x-coordinate of the data point, list.
        :param y: The y-coordinate of the data point, list.
        :param x_interp: The x-coordinate of the interpolation point, list.
        :return: The y-coordinate of the interpolation point, list.
        >>> interpolation = Interpolation()
        >>> interpolation.interpolate_1d([1, 2, 3], [1, 2, 3], [1.5, 2.5])
        [1.5, 2.5]

        """
        x = list(x)
        y = list(y)
        if isinstance(x_interp, (int, float)):
            return Interpolation._interpolate_value(x, y, x_interp)
        return [Interpolation._interpolate_value(x, y, xi) for xi in x_interp]

    @staticmethod
    def interpolate_2d(x, y, z, x_interp, y_interp):
        """
        Linear interpolation of two-dimensional data
        :param x: The x-coordinate of the data point, list.
        :param y: The y-coordinate of the data point, list.
        :param z: The z-coordinate of the data point, list.
        :param x_interp: The x-coordinate of the interpolation point, list.
        :param y_interp: The y-coordinate of the interpolation point, list.
        :return: The z-coordinate of the interpolation point, list.
        >>> interpolation = Interpolation()
        >>> interpolation.interpolate_2d([1, 2, 3], [1, 2, 3], [[1, 2, 3], [4, 5, 6], [7, 8, 9]], [1.5, 2.5], [1.5, 2.5])
        [3.0, 7.0]

        """
        x = list(x)
        y = list(y)
        z = [list(row) for row in z]

        def value_at(xi, yi):
            if not x or not y:
                return 0.0
            # locate the surrounding rows / columns
            if xi <= x[0]:
                i0 = i1 = 0
            elif xi >= x[-1]:
                i0 = i1 = len(x) - 1
            else:
                i0 = 0
                for i in range(len(x) - 1):
                    if x[i] <= xi <= x[i + 1]:
                        i0 = i
                        break
                i1 = i0 + 1
            if yi <= y[0]:
                j0 = j1 = 0
            elif yi >= y[-1]:
                j0 = j1 = len(y) - 1
            else:
                j0 = 0
                for j in range(len(y) - 1):
                    if y[j] <= yi <= y[j + 1]:
                        j0 = j
                        break
                j1 = j0 + 1

            tx = 0.0 if x[i1] == x[i0] else (xi - x[i0]) / (x[i1] - x[i0])
            ty = 0.0 if y[j1] == y[j0] else (yi - y[j0]) / (y[j1] - y[j0])

            top = z[i0][j0] + (z[i0][j1] - z[i0][j0]) * ty
            bottom = z[i1][j0] + (z[i1][j1] - z[i1][j0]) * ty
            return float(top + (bottom - top) * tx)

        if isinstance(x_interp, (int, float)) and isinstance(y_interp, (int, float)):
            return value_at(x_interp, y_interp)

        results = []
        if isinstance(x_interp, (int, float)):
            x_interp = [x_interp]
        if isinstance(y_interp, (int, float)):
            y_interp = [y_interp]
        for xi, yi in zip(list(x_interp), list(y_interp)):
            results.append(value_at(xi, yi))
        return results

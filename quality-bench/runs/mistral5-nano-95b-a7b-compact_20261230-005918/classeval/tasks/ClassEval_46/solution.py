class Interpolation:
    """Linear and bilinear interpolation on regular grids."""

    @staticmethod
    def interpolate_1d(x, y, x_interp):
        result = []
        for point in x_interp:
            if point <= x[0]:
                result.append(y[0])
                continue
            if point >= x[-1]:
                result.append(y[-1])
                continue
            for index in range(len(x) - 1):
                if x[index] <= point <= x[index + 1]:
                    ratio = (point - x[index]) / (x[index + 1] - x[index])
                    result.append(y[index] + ratio * (y[index + 1] - y[index]))
                    break
        return result

    @staticmethod
    def interpolate_2d(x, y, z, x_interp, y_interp):
        result = []
        for x_point, y_point in zip(x_interp, y_interp):
            # Locate the lower grid cell, clamping points on the outer boundary.
            xi = max(0, min(len(x) - 2, next((i for i in range(len(x) - 1) if x[i] <= x_point <= x[i + 1]), len(x) - 2)))
            yi = max(0, min(len(y) - 2, next((i for i in range(len(y) - 1) if y[i] <= y_point <= y[i + 1]), len(y) - 2)))
            tx = (x_point - x[xi]) / (x[xi + 1] - x[xi])
            ty = (y_point - y[yi]) / (y[yi + 1] - y[yi])
            z00, z01 = z[xi][yi], z[xi][yi + 1]
            z10, z11 = z[xi + 1][yi], z[xi + 1][yi + 1]
            top = z00 + tx * (z01 - z00)
            bottom = z10 + tx * (z11 - z10)
            result.append(top + ty * (bottom - top))
        return result

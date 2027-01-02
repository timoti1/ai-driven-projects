class Interpolation:
    @staticmethod
    def interpolate_1d(x, y, x_interp):
        result = []
        for value in x_interp:
            if value in x:
                result.append(float(y[x.index(value)]))
                continue
            right = next((i for i, point in enumerate(x) if point > value), None)
            if right is None or right == 0:
                result.append(None)
                continue
            left = right - 1
            ratio = (value - x[left]) / (x[right] - x[left])
            result.append(y[left] + ratio * (y[right] - y[left]))
        return result

    @staticmethod
    def interpolate_2d(x, y, z, x_interp, y_interp):
        result = []
        for x_value, y_value in zip(x_interp, y_interp):
            x_right = next((i for i, point in enumerate(x) if point >= x_value), None)
            y_right = next((i for i, point in enumerate(y) if point >= y_value), None)
            if x_right is None or y_right is None or x_right == 0 or y_right == 0:
                result.append(None)
                continue
            x_left, y_left = x_right - 1, y_right - 1
            if x[x_right] == x_value:
                x_left = x_right
            if y[y_right] == y_value:
                y_left = y_right
            x_ratio = 0 if x_left == x_right else (x_value - x[x_left]) / (x[x_right] - x[x_left])
            y_ratio = 0 if y_left == y_right else (y_value - y[y_left]) / (y[y_right] - y[y_left])
            z00, z01 = z[x_left][y_left], z[x_left][y_right]
            z10, z11 = z[x_right][y_left], z[x_right][y_right]
            low = z00 + x_ratio * (z10 - z00)
            high = z01 + x_ratio * (z11 - z01)
            result.append(low + y_ratio * (high - low))
        return result

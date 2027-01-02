
class Interpolation:
    def __init__(self): pass
    @staticmethod
    def interpolate_1d(x, y, x_interp):
        res=[]
        for xi in x_interp:
            if xi<=x[0]: res.append(float(y[0])); continue
            if xi>=x[-1]: res.append(float(y[-1])); continue
            for i in range(len(x)-1):
                if x[i]<=xi<=x[i+1]:
                    res.append(y[i]+(y[i+1]-y[i])*(xi-x[i])/(x[i+1]-x[i])); break
        return res
    @staticmethod
    def interpolate_2d(x, y, z, x_interp, y_interp):
        # bilinear: for each pair (x_interp[i], y_interp[i])? Example inputs [1.5,2.5],[1.5,2.5] -> [3.0,7.0] : first pair (1.5,1.5) bilinear of [[1,2,3],[4,5,6],[7,8,9]] = (1+2+4+5)/4=3 ; second (2.5,2.5) = (5+6+8+9)/4=7
        out=[]
        for xi, yi in zip(x_interp, y_interp):
            # find cell
            i=min(max(next((k for k in range(len(x)-1) if x[k]<=xi<=x[k+1]), len(x)-2),0),len(x)-2)
            j=min(max(next((k for k in range(len(y)-1) if y[k]<=yi<=y[k+1]), len(y)-2),0),len(y)-2)
            fx=(xi-x[i])/(x[i+1]-x[i]); fy=(yi-y[j])/(y[j+1]-y[j])
            val=z[i][j]*(1-fx)*(1-fy)+z[i][j+1]*fx*(1-fy)+z[i+1][j]*(1-fx)*fy+z[i+1][j+1]*fx*fy
            out.append(float(val))
        return out

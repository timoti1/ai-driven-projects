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
        # bilinear / linear: example x=y=[1,2,3], z rows, x_interp=[1.5,2.5], y_interp=[1.5,2.5] -> [3.0,7.0] suggests first uses x_interp[0],y_interp[0] and second uses x_interp[1],y_interp[1] paired, with z as function: value = ? z[i][j]=3*i+j+1? At (1.5,1.5) bilinear of grid corners (1,1)=1,(1,2)=2,(2,1)=4,(2,2)=5 => 3.0 yes. At (2.5,2.5): corners 5,6,8,9 => 7.0
        res=[]
        for xi, yi in zip(x_interp, y_interp):
            # find indices
            i=min(max(0, next((k for k in range(len(x)-1) if x[k]<=xi<=x[k+1]), len(x)-2)), len(x)-2)
            j=min(max(0, next((k for k in range(len(y)-1) if y[k]<=yi<=y[k+1]), len(y)-2)), len(y)-2)
            tx=(xi-x[i])/(x[i+1]-x[i]) if x[i+1]!=x[i] else 0; ty=(yi-y[j])/(y[j+1]-y[j]) if y[j+1]!=y[j] else 0
            res.append(z[i][j]*(1-tx)*(1-ty)+z[i][j+1]*(1-tx)*ty+z[i+1][j]*tx*(1-ty)+z[i+1][j+1]*tx*ty)
        return res

"""Numerical checks on public Redwood data."""
from pathlib import Path
import sys
from io import BytesIO
from zipfile import ZipFile
import numpy as np
from PIL import Image

def read_points(path):
    with ZipFile(path) as z:
        d = np.array(Image.open(BytesIO(z.read("depth/00000.png")))) * 0.001
    v, u = np.indices(d.shape)
    valid = (d > 0) & (d < 4)
    q = np.stack(((u-319.5)/525, (v-239.5)/525, np.ones_like(d)), axis=-1)
    return d, q, valid, u, v

def plane_spectrum(P):
    # Recenter and nondimensionalize with a fixed reference length of one metre.
    X = P - P.mean(0)
    vals, R = np.linalg.eigh(X.T @ X / len(X))
    n = R[:,0]
    J = np.column_stack((np.broadcast_to(n, X.shape), np.cross(X, n)))
    s = np.linalg.eigvalsh(J.T @ J / len(X))
    return vals, s

def proxy_depth(d, q, valid, u, v):
    # Deliberately assign opacity, never use these simulated opacities as measurements.
    m = valid & (u>=280) & (u<520) & (v>=32) & (v<100)
    z = d[m]
    O = 0.2 + 0.6 * (u[m]-280)/239
    for label, z2, share in [('single', z, 0.), ('back', z+0.6, 0.1)]:
        D = O * ((1-share)*z + share*z2)
        print(label, 'MAE mm, raw and normalized', np.round(
              [np.abs(D-z).mean()*1000, np.abs(D/O-z).mean()*1000], 5))
        assert np.allclose(D/O-z, share*0.6, atol=1e-12)
    for end in (100, 200):
        roi = valid & (u>=280) & (u<520) & (v>=32) & (v<end)
        vals,s = plane_spectrum(q[roi]*d[roi,None])
        print('v_end', end, 'points', roi.sum(), 'covariance eigenvalues', vals,
              'point-plane eigenvalues', s, 'numerical rank', int((s>1e-9).sum()))
        assert (s>1e-9).sum() == 3
    # Local tangent-plane curvature probe. Ray r=o+t*d, o=0, d_z=1.
    W = np.array([[8.,0.,-2.],[0.,3.,0.],[-2.,0.,2.]])
    mu = np.array([0.1, -0.2, 2.])
    rays = q[m][::17]
    den = np.einsum('ij,jk,ik->i',rays,W,rays)
    t = (rays @ W @ mu) / den
    stat = np.einsum('ij,jk,ik->i',rays,W,t[:,None]*rays-mu)
    print('ray peak stationarity error', np.max(np.abs(stat)))
    assert np.max(np.abs(stat)) < 1e-10

def gradient_checks():
    def central(f,x):
        return (f(x+1e-6)-f(x-1e-6))/2e-6
    w1, w2 = 0.15, 0.05
    f = lambda w: (2*w1+8*w)/(w1+w)
    tests = [('conditional depth',central(f,w2),(8-f(w2))/(w1+w2))]
    def coordinate(a):
        return a/(a-(-0.3))
    tests.append(('zero crossing',central(coordinate,0.1),0.3/0.4**2))
    h = lambda a: 1/(1+np.exp(-10*(0.5-a)))
    tests.append(('texture gate',central(h,0.4),-10*h(0.4)*(1-h(0.4))))
    for label, numeric, expected in tests:
        print(label, numeric, expected, 'error', abs(numeric-expected))
        assert np.isclose(numeric, expected, atol=1e-7, rtol=0.)

if __name__ == '__main__':
    file = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('SampleRedwoodRGBDImages.zip')
    np.set_printoptions(precision=7, suppress=True)
    proxy_depth(*read_points(file))
    gradient_checks()

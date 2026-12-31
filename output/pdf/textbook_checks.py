"""Recompute small examples from the 14 chapters. No downloads or GPU required."""
from math import exp, log, sqrt
import numpy as np


def check(label, actual, expected, tol=1e-8):
    np.testing.assert_allclose(actual, expected, rtol=0, atol=tol, err_msg=label)
    print(f"{label:27s}", np.round(actual, 8))


def sgm(prev):
    cost = [4, 3, 1, 0]
    return np.array([cost[d] + min(v + (0 if i == d else 2 if abs(i-d) == 1 else 6)
                     for i, v in enumerate(prev)) - min(prev) for d in range(4)])


def dissimilarity(x, y):
    mx, my = x.mean(), y.mean()
    xy = ((x - mx) * (y - my)).mean()
    brightness = (2*mx*my + .0001) / (mx**2 + my**2 + .0001)
    structure = (2*xy + .0009) / (x.var() + y.var() + .0009)
    return 1 - brightness * structure


def run():
    # 1. Pixel centers with aligned image boundaries, then a 20-pixel crop.
    u, cx = (np.array([520., 319.5])+.5)/2 - .5 - 20
    check("01 normalized x", (u-cx)/262.5, (520-319.5)/525)
    # 2. Directional costs before subpixel refinement.
    scores = sgm([8, 2, 5, 11]) + sgm([1, 2, 0, 2])
    check("02 path sum", scores, [11, 8, 4, 7])
    d = scores.argmin()
    l, c, r = scores[d-1:d+2]
    shift = (l-r)/(2*(l-2*c+r))
    check("02 disparity px, depth m", [d+shift, 40/(d+shift)], [29/14, 560/29])
    # 3. Zeros of two different estimating equations.
    a, b = np.array([10., 10.]), np.array([1., .5])
    roots = [a.sum()/b.sum(), np.linalg.lstsq(b[:, None], a, rcond=None)[0][0]]
    check("03 roots mm", roots, [40/3, 12])
    # 4. Eigenvector perturbation at a simple smallest eigenvalue.
    step = 1.e-5
    def normal(t):
        mat = np.diag([200., 101., 1.])
        mat[1,2] = mat[2,1] = t
        v = np.linalg.eigh(mat)[1][:,0]
        return v * np.sign(v[2])
    check("04 normal derivative", (normal(step)-normal(-step))/(2*step), [0, -.01, 0])
    # 5. Difference operators cannot detect a global additive offset.
    D = np.array([[-1,1,0],[0,-1,1],[1,0,-1]])
    x = np.linalg.lstsq(D[:,1:], [1,1,-1], rcond=None)[0]
    check("05 loop solution", x, [2/3, 4/3])
    check("05 constant nullspace", D @ np.ones(3), np.zeros(3))
    # 6. One bilinear update, and the affine color gauge.
    w = np.array([.28,.12,.42,.18])
    t = np.array([207.,208.,208.,210.])
    err = w @ t - 205
    check("06 loss ratio", ((w @ (t-err*w) - 205)/err)**2, .48776256)
    check("06 exposure", .8*.6+.02, .8*.5+.1)
    # 7. Front segment replaces an equal amount of background.
    def color(density):
        return .25 + .6*(.25 + .5*exp(-.2*density))
    s = log(2)/.2
    check("07 density derivative", (color(s+step)-color(s-step))/(2*step), -.03)
    # 8. Compare analytic derivative with finite differences of both pixels.
    y, x = np.array([.2,.8]), np.array([.3,.7])
    check("08 D-SSIM", [dissimilarity(y+.1,y), dissimilarity(x,y)],
          [1-.6001/.6101, 1-.1209/.1309])
    grad = [(dissimilarity(x+e,y)-dissimilarity(x-e,y))/(2*step) for e in step*np.eye(2)]
    g = (.3*.1309-.2*.1209)/.1309**2
    check("08 gradient", grad, [g,-g])
    # 9. Count unordered pairs once and keep the original ray weights.
    w, m = np.array([.3,.5]), np.array([.2,.8])
    val = w.sum()*(w @ (m*m))-(w@m)**2
    check("09 pair and normalized", [val,val/w.sum()**2], [.054,.084375])
    # 10. A non-orthogonal basis tests the inverse vs transpose distinction.
    B = np.array([[2.,.4,0],[0,1,0],[0,0,1]])
    A = np.linalg.inv(B)
    check("10 world covariance", B @ (A @ A.T) @ B.T, np.eye(3))
    # 11. Project away a shared texel.
    texture = np.ones((2,1))
    P = texture @ np.linalg.pinv(texture)
    J = np.array([[1.,1.],[1.,-1.],[1.,0.]])
    check("11 reduced curvature", np.diag(J @ (np.eye(2)-P) @ J.T), [0,2,.5])
    # 12. Shared noise and speed diversity.
    a = np.array([.5,.5])
    check("12 mean variance", a @ (25 + np.eye(2)) @ a, 25.5)
    check("12 timing std ms", sqrt(2)/np.array([.1,4]), [14.14213562,.35355339])
    # 13. The two candidate global scales and a known baseline.
    scores = [np.abs(s*np.array([1.,2.])-2).sum()/2 for s in (1,2)]
    check("13 scale costs", scores, [.5,1.])
    check("13 disparity change px", 525*.1/2*(1-1/1.1), 2.386363636)
    # 14. Marginal vs conditional precision, then the five-camera graph.
    cov = np.array([[4.,2.],[2.,4.]])
    check("14 information ratios", cov.sum()/np.array([cov[1,1],1/np.linalg.inv(cov)[1,1]]), [3,4])
    graph = np.vstack([np.diff(np.eye(5),axis=0), [-1,0,0,0,1]])[:,1:]
    check("14 chain response mm", np.linalg.lstsq(graph,[0,0,0,0,50],rcond=None)[0],
          [10,20,30,40])


if __name__ == "__main__":
    run()

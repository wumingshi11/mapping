"""Small RGB-D experiments from the Chinese reconstruction course. No downloads.

Use Python 3.10+, numpy, Pillow. The zip is read-only. --json creates a new
file. All transforms follow the camera-to-world convention of odometry.log.
"""
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
import argparse
import json
import numpy as np
from PIL import Image

F = 525.0
C = np.array([319.5, 239.5])
v, u = np.indices((480, 640))
q = np.stack(((u-C[0])/F, (v-C[1])/F, np.ones_like(u)), axis=-1)
TRAIN = (0, 1, 3, 4)
TEST = 2


def read(path):
    with ZipFile(path) as z:
        def images(key, ext):
            return np.stack([np.asarray(Image.open(BytesIO(z.read(f"{key}/{i:05}.{ext}"))))
                             for i in range(5)])
        D = images("depth", "png") * .001
        I = images("color", "jpg") @ np.array([.299, .587, .114]) / 255
        T = np.loadtxt([l for i, l in enumerate(z.read("odometry.log").decode().splitlines())
                        if i % 5]).reshape(5, 4, 4)
    assert D.shape == I.shape == (5, 480, 640)
    valid = (D > 0) & (D < 4)
    return np.where(valid, D, np.nan), I, T


def move(P, M):
    return P @ M[:3, :3].T + M[:3, 3]


def project(P):
    xy = F * P[..., :2] / np.maximum(P[..., 2:], 1e-8) + C
    x, y = np.rint(xy).astype(int).T
    good = (P[:, 2] > 0) & (x >= 0) & (x < 640) & (y >= 0) & (y < 480)
    return x.clip(0, 639), y.clip(0, 479), good


def fuse(D, T, error):
    """Surface warping, not a TSDF. All visibility decisions use training views."""
    layers = []
    for i in TRAIN:
        M = np.linalg.inv(T[TEST]) @ T[i]
        if i == 3:
            M[0, 3] += error
        mask = np.isfinite(D[i])
        P = move(q[mask] * D[i, mask, None], M)
        x, y, ok = project(P)
        z = np.full_like(D[TEST], np.inf)
        np.minimum.at(z, (y[ok], x[ok]), P[ok, 2])
        layers.append(z)
    layers = np.array(layers)
    first = layers.min(axis=0)
    out = {"nearest": first}
    for k in (.01, .04, .15, np.inf):
        use = np.isfinite(layers) & (layers <= first + k)
        n = use.sum(axis=0)
        mean = np.where(use, layers, 0.).sum(axis=0) / n.clip(min=1)
        out[str(k)] = np.where(n >= 2, mean, np.nan)
    return out


def scores(pred, gt):
    def row(a, mask):
        ok = mask & np.isfinite(a)
        e = np.abs(a[ok]-gt[ok])*1000
        return [int(len(e)), float(100*len(e)/mask.sum()), *map(float, np.percentile(e, [50, 95])),
                float(e.mean()), float(100*np.mean(e > 30))]
    m = np.isfinite(gt)
    common = m & np.logical_and.reduce([np.isfinite(a) for a in pred.values()])
    return {label: {k: row(a, mask) for k, a in pred.items()}
            for label, mask in (("own", m), ("common", common))}


def rotate(w):
    x, y, z = w
    A = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    a = np.linalg.norm(w)
    return np.eye(3) + np.sinc(a/np.pi)*A + .5*np.sinc(.5*a/np.pi)**2*(A@A)


def icp(D, T, huber, initial, region=False):
    """Separate tracking task. Frame 2 here is the observed target."""
    ref = np.linalg.inv(T[TEST]) @ T[0]
    # The supplied text log rounds rotation entries. Use a proper rotation for angles.
    U, _, Vt = np.linalg.svd(ref[:3, :3])
    ref[:3, :3] = U @ Vt
    assert np.linalg.det(ref[:3, :3]) > 0
    M = ref.copy()
    M[:3, 3] += [initial, -.01, .012]
    X = D[TEST, ..., None]*q
    N = np.full_like(X, np.nan)
    a = X[1:-1, 2:]-X[1:-1, :-2]
    b = X[2:, 1:-1]-X[:-2, 1:-1]
    n = np.cross(a, b)
    good = (np.linalg.norm(a, axis=-1) < .055) & (np.linalg.norm(b, axis=-1) < .055)
    N[1:-1, 1:-1][good] = n[good] / np.linalg.norm(n[good], axis=-1, keepdims=True)
    mask = np.isfinite(D[0]) & (u % 3 == 0) & (v % 3 == 0)
    if region:
        mask &= (u >= 280) & (u < 520) & (v >= 32) & (v < 100)
    P = q[mask]*D[0, mask, None]
    log = []
    for it in range(13):
        Y = move(P, M)
        x, y, ok = project(Y)
        ok &= np.isfinite(N[y, x, 0]) & (np.abs(D[TEST, y, x]-Y[:, 2]) < .12)
        y, x, Y = y[ok], x[ok], Y[ok]
        normal = N[y, x]
        err = np.sum((Y-X[y, x])*normal, axis=1)
        J = np.hstack([normal, np.cross(Y, normal)])
        assert len(J) >= 6, "Too few correspondences"
        w = np.minimum(1., huber/np.maximum(1e-12, np.abs(err)))
        H = J.T @ (w[:, None]*J)
        lam = np.linalg.eigvalsh(H)
        R = M[:3, :3] @ ref[:3, :3].T
        angle = np.degrees(np.arccos(np.clip((R.trace()-1)/2, -1, 1)))
        log.append([it, len(J), float(1000*np.median(abs(err))),
                    float(1000*np.linalg.norm(M[:3, 3]-ref[:3, 3])),
                    float(angle), float(lam[0]/lam[-1])])
        if it == 12:
            break
        step = np.linalg.solve(H+1.e-6*np.trace(H)*np.eye(6), -J.T@(w*err))
        A = rotate(step[3:])
        M[:3, :3] = A @ M[:3, :3]
        M[:3, 3] = A @ M[:3, 3] + step[:3]
    return log


def profile(D, I, T):
    """Fit a constant grey texture per selected reference point for each shift."""
    mask = np.isfinite(D[0]) & (u >= 280) & (u < 520) & (v >= 32) & (v < 100)
    P = q[mask]*D[0, mask, None]
    coords = []
    keep = np.ones(len(P), bool)
    for i in range(5):
        Y = move(P, np.linalg.inv(T[i]) @ T[0])
        a = F*Y[:, :2]/Y[:, 2:] + C
        x, y, ok = project(Y)
        # Only bounds in the held-out view. No depth, no colour for selection.
        keep &= ok & (a[:, 0] >= 5) & (a[:, 0] < 634) & (a[:, 1] < 479) & (a[:, 1] >= 0)
        if i in TRAIN:
            keep &= abs(D[i, y, x] - Y[:, 2]) < .03
        coords.append(a)
    def sample(i, shift):
        x, y = coords[i][keep].T
        x = x + shift
        a, b = np.floor(x).astype(int), np.floor(y).astype(int)
        s, t = x-a, y-b
        return ((1-t)*((1-s)*I[i,b,a]+s*I[i,b,a+1])
                + t*((1-s)*I[i,b+1,a]+s*I[i,b+1,a+1]))
    test = sample(TEST, 0)
    def rms(e):
        return float(255*np.sqrt(np.mean(e**2)))
    out = []
    for shift in np.arange(-4, 4.01, .5):
        obs = np.stack([sample(i, shift if i in (3, 4) else 0.) for i in TRAIN])
        tex = obs.mean(0)
        out.append([float(shift), rms(obs-tex), rms(tex-test), rms(obs-obs[0])])
    return dict(points=int(keep.sum()), rows=out)

def checks():
    # Exact anisotropic splat, pinhole camera, differentiating both branches.
    X = np.array([.35, -.21, 2.0])
    cov = np.diag([.01, .004, .003])
    pixel = np.array([102., -43.])
    def opacity(x):
        J = F/x[2]*np.column_stack([np.eye(2), -x[:2]/x[2]])
        S = J@cov@J.T + .3*np.eye(2)
        e = pixel-F*x[:2]/x[2]
        h = np.linalg.solve(S, e)
        a = .7*np.exp(-.5*e@h)
        return a, a*J.T@h, a*np.outer(h, h)@J@cov, J
    a, direct, back, J = opacity(X)
    chain = direct.copy()
    for i, direction in enumerate(np.eye(3)):
        dJ = -direction[2]*J/X[2]
        dJ[:, 2] -= J@direction/X[2]
        chain[i] += np.sum(back*dJ)
    fd = np.array([(opacity(X+1e-6*d)[0]-opacity(X-1e-6*d)[0])/2e-6 for d in np.eye(3)])
    assert np.max(abs(fd-chain)) < 1.e-7
    # Compare direct pair sum with the prefix moments for 32 ordered samples.
    rng = np.random.default_rng(17)
    z = np.sort(rng.uniform(.5, 6, 32))
    m = (1-.2/z)/(1-.2/20)
    alpha = rng.uniform(.01, .15, len(z))
    weights = alpha*np.cumprod(np.r_[1., 1.-alpha[:-1]])
    pairs = sum(weights[i]*weights[j]*(m[i]-m[j])**2 for i in range(len(m)) for j in range(i))
    A = M1 = M2 = fast = 0.
    for w, r in zip(weights, m):
        fast += w*(A*r*r-2*r*M1+M2)
        A += w
        M1 += w*r
        M2 += w*r*r
    assert abs(fast-pairs) < 1.e-12
    return {"opacity": float(a), "direct": direct.tolist(), "full": chain.tolist(),
            "numeric": fd.tolist(), "moments": [float(pairs), float(fast)]}


def run(path):
    D, I, T = read(path)
    result = {"checks": checks(), "profile": profile(D, I, T)}
    for err in [0., .025]:
        result[f"fuse_{err}"] = scores(fuse(D, T, err), D[TEST])
    for label, huber, offset, patch in [
        ("ls", np.inf, .025, False), ("robust", .01, .025, False),
        ("large", .01, .08, False), ("wall", .01, .025, True)]:
        result[label] = icp(D, T, huber, offset, patch)
    assert result["robust"][-1][3] < 5 and result["wall"][-1][3] > 10
    case = result["fuse_0.025"]
    assert case["own"]["0.01"][4] < case["own"]["0.04"][4]
    assert case["common"]["0.01"][4] > case["common"]["0.04"][4]
    return result


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--zip", type=Path, default=Path(__file__).with_name("SampleRedwoodRGBDImages.zip"))
    ap.add_argument("--json", type=Path, help="new output path, refuses to overwrite")
    args = ap.parse_args()
    report = run(args.zip)
    text = json.dumps(report, allow_nan=False)
    if args.json:
        with args.json.open("x", encoding="utf-8") as f:
            f.write(text + "\n")
    for k, rows in report.items():
        print(k)
        if k == "profile":
            print("N, [shift, fitted train RMSE, heldout RMSE, frozen train RMSE] (grey levels)")
            print(rows["points"], np.round(rows["rows"], 4))
        elif k.startswith("fuse"):
            print("N, coverage %, p50, p95, mean (mm), over 30 mm %")
            for metric, cases in rows.items():
                for case, row in cases.items():
                    print(metric, case, np.round(row, 4))
        elif k == "checks":
            for key, val in rows.items():
                print(key, np.round(val, 10))
        else:
            print("iteration, N, median point-plane mm, log translation gap mm, rotation deg, spectrum ratio")
            print(np.array(rows)[[0, 1, 3, 6, 12]])

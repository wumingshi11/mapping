"""Redwood textbook labs for chapters 13 and 14. Run directly with NumPy and Pillow."""
from pathlib import Path
import numpy as np
from advanced_lab import C, F, move, project, q, read


def rays(depth, poses):
    # Synthetic prediction errors on measured geometry. The mask is frozen.
    mask = np.isfinite(depth[0])
    x = (q * depth[0, ..., None])[::4, ::4][mask[::4, ::4]]
    m = np.linalg.inv(poses[4]) @ poses[0]
    u, v, ok = project(move(x, m))
    vis = ok & (np.abs(depth[4, v, u] - move(x, m)[:, 2]) < .03)
    x = x[vis]

    def uv(y):
        return F * y[:, :2] / y[:, 2:] + C

    for name, y, t in [('scale_both', 1.1*x, 1.1*m[:3, 3]),
                       ('scale_points', 1.1*x, m[:3, 3]),
                       ('lateral', x + [.04, 0, 0], m[:3, 3])]:
        z = y @ m[:3, :3].T + t
        values = [np.linalg.norm(y-x, axis=1)*1000, np.linalg.norm(uv(y)-uv(x), axis=1),
                  np.linalg.norm(uv(z)-uv(move(x,m)), axis=1)]
        print('13', name, len(x), 'median_mm_srcpx_dstpx', np.round(np.median(values, axis=1), 6))
        if name == 'scale_both':
            assert max(values[2]) < 1e-8


def skew(v):
    x,y,z = v
    return np.array([[0,-z,y],[z,0,-x],[-y,x,0.]])


def align(source, target, step):
    # Iterated projective point-to-plane ICP. No log pose used for initialization.
    src = (q*source[..., None])[::step, ::step]
    src = src[np.isfinite(src[..., 2])]
    dst = q*target[..., None]
    normal = np.full_like(dst, np.nan)
    dx = dst[1:-1, 2:] - dst[1:-1, :-2]
    dy = dst[2:, 1:-1] - dst[:-2, 1:-1]
    n = np.cross(dx, dy)
    n[(np.abs(dx[..., 2]) > .04) | (np.abs(dy[..., 2]) > .04)] = np.nan
    normal[1:-1, 1:-1] = n / np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-12)
    m = np.eye(4)
    for _ in range(15):
        p = move(src, m)
        u,v,ok = project(p)
        good = ok & np.isfinite(normal[v,u,0]) & (np.abs(p[:,2]-target[v,u]) < .06)
        if good.sum() < 30:
            raise ValueError('insufficient overlap')
        a, b, n = p[good], dst[v[good],u[good]], normal[v[good],u[good]]
        r = ((a-b)*n).sum(1)
        J = np.column_stack((n, np.cross(a,n)))
        weight = np.minimum(1., .01/np.maximum(np.abs(r),1e-12))
        A = np.sqrt(weight[:,None])*J
        delta, _, rank, _ = np.linalg.lstsq(A, -np.sqrt(weight)*r, rcond=1e-8)
        if rank < 6:
            raise ValueError('degenerate geometry')
        theta = np.linalg.norm(delta[3:])
        W = skew(delta[3:])
        update = np.eye(4)
        update[:3,:3] += np.sinc(theta/np.pi)*W + .5*np.sinc(theta/(2*np.pi))**2*(W@W)
        update[:3,3] = delta[:3]
        m = update @ m
    return m


def graph(depth, poses, step=4):
    edges = [(i,i+1) for i in range(4)] + [(0,4)]
    ms = [align(depth[j], depth[i], step) for i,j in edges]
    chain = [np.eye(4)]
    for m in ms[:4]:
        chain.append(chain[-1] @ m)
    # Freeze chain rotations. Optimize the three translation coordinates only.
    R = np.array(chain)[:,:3,:3]
    A = np.array([np.eye(5)[j]-np.eye(5)[i] for i,j in edges])[:,1:]
    d = np.array([R[i] @ m[:3,3] for (i,j),m in zip(edges,ms)])
    ref = (np.linalg.inv(poses[0]) @ poses)[:,:3,3]
    for label, weight, bias in [('chain',0,0),('overlap',1,0),('false',1,.05),('weak',.01,.05)]:
        z = d.copy()
        z[-1,0] += bias
        w = np.sqrt([1.,1.,1.,1.,weight])[:,None]
        centers = np.vstack((np.zeros(3),np.linalg.lstsq(w*A, w*z, rcond=None)[0]))
        errors = np.linalg.norm(centers-ref, axis=1)*1000
        residual = np.linalg.norm(A @ centers[1:] - z, axis=1)*1000
        print('14',label,'rmse_mm end_mm extra_edge_mm', np.round(
            [np.sqrt(np.mean(errors**2)),errors[-1],residual[-1]],4))
        if label=='overlap':
            before = centers[-1].copy()
        if label=='false':
            effect = centers[-1] - before
            print('14 injected displacement_mm',np.round(effect*1000,6))
            assert np.allclose(effect,[.04,0,0],atol=1e-9)


if __name__ == '__main__':
    depth, _, poses = read(Path(__file__).with_name('SampleRedwoodRGBDImages.zip'))
    rays(depth,poses)
    graph(depth,poses)

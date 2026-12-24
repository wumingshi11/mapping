"""Compare camera predictions after switching the first frame of a fixed image set.

Run --self-test on CPU with NumPy. For real inference install ONE official project
in its own environment (links in the textbook) and run with --model and --images.
Image directory must contain only the selected RGB views in sorted order.
No images are uploaded. Some models fetch weights on first use.
"""
import argparse
from pathlib import Path
import json
import numpy as np


def relative(poses):
    poses = np.asarray(poses, dtype=np.float64)
    n = len(poses)
    if n < 3 or poses.shape != (n, 4, 4) or not np.all(np.isfinite(poses)):
        raise ValueError('Expected at least three finite camera-to-world poses')
    i, j = np.triu_indices(n, 1)
    rel = np.linalg.inv(poses[i]) @ poses[j]
    t = rel[:, :3, 3]
    scale = np.median(np.linalg.norm(t, axis=1))
    if scale <= 1e-10:
        raise ValueError('Cannot normalize a trajectory with zero median baseline')
    return rel[:, :3, :3], t / scale, scale


def compare(ref, poses):
    r0, t0, s0 = relative(ref)
    r, t, s = relative(poses)
    # Project to SO(3) to tolerate small numerical deviations in predicted rotations.
    def project(m):
        u, _, vh = np.linalg.svd(m)
        if np.any(np.linalg.det(u @ vh) < 0):
            raise ValueError('Reflected coordinate system')
        return u @ vh
    dot = np.sum(project(r0) * project(r), axis=(1, 2))
    angles = np.degrees(np.arccos(np.clip((dot-1)/2, -1, 1)))
    delta = np.linalg.norm(t - t0, axis=1)
    return dict(rot50_deg=float(np.median(angles)), rot95_deg=float(np.percentile(angles, 95)),
                trans50=float(np.median(delta)), trans95=float(np.percentile(delta, 95)),
                baseline_ratio=float(s/s0), pairs=len(t))


def self_test():
    rng = np.random.default_rng(23)
    p = np.tile(np.eye(4), (10, 1, 1))
    p[:, :3, 3] = rng.normal(size=(10, 3))
    angle = np.linspace(0, 1.5, 10)
    p[:, 0, 0] = p[:, 1, 1] = np.cos(angle)
    p[:, 1, 0] = np.sin(angle)
    p[:, 0, 1] = -np.sin(angle)
    S = np.eye(4)
    S[:3, :3] = np.array([[0,-1,0],[1,0,0],[0,0,1]])
    S[:3, 3] = [3, 7, 1]
    for k in range(len(p)):
        ids = np.roll(np.arange(len(p)), -k)
        q = p[ids].copy()
        q[:, :3, 3] *= 2
        q = (S @ q)[np.argsort(ids)]
        out = compare(p, q)
        assert out['trans95'] < 1e-10 and out['rot95_deg'] < 1e-4
        assert abs(out['baseline_ratio']-2) < 1e-10 and out['pairs'] == 45
    q[0, 0, 3] += 1
    assert compare(p, q)['trans95'] > 0.01
    print('PASS 10 orderings, 45 pairs, Sim(3) invariance and local drift detection')


def run(args):
    import torch
    if not torch.cuda.is_available():
        raise RuntimeError('CUDA is required for model inference')
    torch.manual_seed(23)
    dev = 'cuda'
    names = sorted(p for p in args.images.iterdir() if p.suffix.lower() in {'.jpg','.jpeg','.png'})
    if len(names) < 3:
        raise ValueError('Select at least three images')
    paths = list(map(str, names))
    if args.model == 'pi3':
        from pi3.models.pi3 import Pi3
        from pi3.utils.basic import load_images_as_tensor
        net = Pi3.from_pretrained("yyfz233/Pi3")
        images = load_images_as_tensor(str(args.images), interval=1)
    elif args.model == 'omega':
        from vggt_omega.models import VGGTOmega
        from vggt_omega.utils.load_fn import load_and_preprocess_images
        from vggt_omega.utils.pose_enc import encoding_to_camera as decode
        net = VGGTOmega()
        net.load_state_dict(torch.load(args.checkpoint, map_location="cpu", weights_only=True))
        images = load_and_preprocess_images(paths, image_resolution=416)
    else:
        from vggt.models.vggt import VGGT
        from vggt.utils.load_fn import load_and_preprocess_images
        from vggt.utils.pose_enc import pose_encoding_to_extri_intri as decode
        net = VGGT.from_pretrained("facebook/VGGT-1B")
        images = load_and_preprocess_images(paths)
    net = net.to(dev).eval()
    if images.ndim == 5 and images.shape[0] == 1:
        images = images[0]
    if images.ndim != 4 or len(images) != len(paths):
        raise ValueError('Unexpected image batch or unsupported file suffix')
    images = images.to(dev)
    dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
    def predict(frames):
        with torch.inference_mode(), torch.autocast('cuda', dtype=dtype):
            out = net(frames[None] if args.model == 'pi3' else frames)
        if args.model == 'pi3':
            return out['camera_poses'][0].double().cpu().numpy()
        ext, _ = decode(out['pose_enc'].float(), frames.shape[-2:])
        ext = ext.reshape(len(paths), 3, 4).double().cpu().numpy()
        block = np.tile(np.eye(4), (len(paths), 1, 1))
        block[:, :3, :] = ext
        return np.linalg.inv(block)
    allposes, rows = [], []
    for k in range(len(paths)):
        ids = np.roll(np.arange(len(paths)), -k)
        raw = predict(images[ids.tolist()])
        poses = raw[np.argsort(ids)]
        allposes.append(poses)
        row = dict(first=names[k].name, **compare(allposes[0], poses))
        print(json.dumps(row, ensure_ascii=False))
        rows.append(row)
    np.savez_compressed(args.output, poses=np.array(allposes), views=[p.name for p in names],
                        model=args.model, rotations=[r['rot95_deg'] for r in rows],
                        translations=[r['trans95'] for r in rows])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--self-test', action='store_true')
    parser.add_argument('--model', choices=['vggt','pi3','omega'])
    parser.add_argument('--images', type=Path)
    parser.add_argument('--checkpoint', type=Path)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if args.self_test:
        self_test()
    else:
        if not args.model or not args.images or not args.output:
            parser.error('--model, --images and --output are required')
        if args.model == 'omega' and not args.checkpoint:
            parser.error('Supply the approved Omega 1B 416 reproduction weights via --checkpoint')
        if args.output.suffix != '.npz' or args.output.exists():
            parser.error('Use an unused .npz output path')
        run(args)

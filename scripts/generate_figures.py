"""Regenerate the website's synthetic illustrations with NumPy, SciPy and Pillow."""

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, maximum_filter


OUTPUT = Path(__file__).resolve().parents[1] / "public" / "imagery"


def smooth_noise(x, y, frequency, seed):
    """Bilinear value noise with a smooth cubic interpolation."""
    grid = np.random.default_rng(seed).uniform(-1, 1, (128, 128))
    gx, gy = x * frequency + 54.1, y * frequency + 41.3
    ix, iy = np.floor(gx).astype(int), np.floor(gy).astype(int)
    tx, ty = gx - ix, gy - iy
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    ix, iy = ix % 127, iy % 127
    upper = (1 - tx) * grid[iy, ix] + tx * grid[iy, ix + 1]
    lower = (1 - tx) * grid[iy + 1, ix] + tx * grid[iy + 1, ix + 1]
    return upper * (1 - ty) + lower * ty


def mountains(x, y):
    """A fractured ridge, built from intersecting warped conical peaks."""
    wx = x + .13 * smooth_noise(x, y, 3.3, 61)
    wy = y + .12 * smooth_noise(x, y, 3.1, 52)
    peaks = [
        (-.92, -.24, .52, .46, .32, -.9),
        (-.55, -.31, .73, .47, .63, .55),
        (-.29, -.11, .76, .39, .46, -.53),
        (.02, -.26, 1.10, .65, .39, -.55),
        (.22, -.34, .98, .49, .32, -.72),
        (.61, -.06, .77, .50, .29, -.18),
        (.82, -.21, .59, .30, .53, .73),
        (.38, .36, .53, .32, .54, -.85),
        (-.54, .38, .40, .53, .30, .35),
    ]
    heights = []
    for px, py, h, rx, ry, angle in peaks:
        u, v = wx - px, wy - py
        a = (u * np.cos(angle) + v * np.sin(angle)) / rx
        b = (-u * np.sin(angle) + v * np.cos(angle)) / ry
        distance = (abs(a) ** 1.35 + abs(b) ** 1.35) ** (1 / 1.35)
        angle = np.arctan2(b, a)
        ridge = 1 + .14*np.cos(angle*3 + .8*distance + 2*px)
        heights.append(h * np.exp(-1.37 * (distance * ridge) ** 1.24))
    base = np.maximum.reduce(heights)
    detail = np.zeros_like(x)
    for frequency, amplitude, seed in [(5., .087, 2), (10., .044, 8), (22., .022, 34), (49., .008, 58)]:
        detail += amplitude * smooth_noise(wx, wy, frequency, seed)
    return base + detail * np.minimum(base * 3.4, 1)


def project(x, y, z, width, height):
    perspective = 1 + .17 * y
    return (width * (.5 + .325 * x * perspective),
            height * (.70 + .205 * y - .58 * z * perspective))


def deposit(canvas, x, y, colors):
    """Subpixel point splats retain the gaps between individual scan returns."""
    h, w = canvas.shape[:2]
    mask = (x >= 0) & (x < w - 1) & (y >= 0) & (y < h - 1)
    x, y, colors = x[mask], y[mask], colors[mask]
    ix, iy = x.astype(int), y.astype(int)
    tx, ty = x - ix, y - iy
    for dx, dy, weights in [(0, 0, (1-tx)*(1-ty)), (1, 0, tx*(1-ty)),
                            (0, 1, (1-tx)*ty), (1, 1, tx*ty)]:
        np.add.at(canvas, (iy + dy, ix + dx), colors * weights[:, None])


def toned(canvas, background, glow=1.6):
    bloom = gaussian_filter(canvas, (glow, glow, 0))
    mixed = 1 - np.exp(-canvas - .40 * bloom)
    return Image.fromarray(np.uint8(np.clip(background + (255-background)*mixed, 0, 255)))


def terrain():
    w, h = 1200, 820
    rng = np.random.default_rng(683)
    q, p = np.meshgrid(np.linspace(-2.1, 2.1, 825), np.linspace(-1.85, 1.85, 274))
    angle = -.43
    x = q * np.cos(angle) - p * np.sin(angle)
    y = q * np.sin(angle) + p * np.cos(angle)
    x += rng.normal(0, .00075, x.shape)
    y += rng.normal(0, .00075, y.shape)
    z = mountains(x, y)
    sx, sy = project(x, y, z, w, h)

    # Dense independent surface samples form a depth buffer for hidden returns.
    xx, yy = np.meshgrid(np.linspace(-2.3, 2.3, 1620), np.linspace(-2.2, 2.2, 850))
    px, py = project(xx, yy, mountains(xx, yy), w, h)
    depth = np.full((h, w), -10.)
    np.maximum.at(depth, (np.clip(py.astype(int), 0, h-1),
                          np.clip(px.astype(int), 0, w-1)), yy)
    depth = maximum_filter(depth, size=3)
    nearest = depth[np.clip(sy.astype(int), 0, h-1), np.clip(sx.astype(int), 0, w-1)]
    visible = np.clip(1 - (nearest - y - .019) / .09, .035, 1)

    eps = .004
    nx = -(mountains(x+eps, y) - mountains(x-eps, y)) / (2*eps)
    ny = -(mountains(x, y+eps) - mountains(x, y-eps)) / (2*eps)
    light = (.52*nx + .59*ny + .39) / np.sqrt(1 + nx*nx + ny*ny)
    light = np.clip((light + .38) / 1.21, .035, 1)
    prominence = np.clip((z-.035)*2.3, 0, 1)
    margin = np.exp(-((x/1.7)**6 + ((y-.02)/1.16)**6))
    ripple = .88 + .12 * np.cos(2*np.pi*np.indices(z.shape)[0]/6)
    reflectance = (.085 + .43*prominence + 2.20*light**1.8) * (.32 + 1.27*prominence)
    reflectance *= visible * margin * ripple * rng.lognormal(0, .38, x.shape)
    ice = np.clip(.01 + prominence*.21 + light**2*.44, 0, 1)[..., None]
    tint = np.array([.13, .93, .69])*(1-ice) + np.array([1.12, 1.03, .86])*ice
    canvas = np.zeros((h, w, 3), dtype=np.float32)
    deposit(canvas, sx.ravel(), sy.ravel(), (tint*reflectance[..., None]).reshape(-1, 3))
    return toned(canvas, np.array([8., 22., 23.]))


def perception():
    """A fluted toroidal surface sampled in parallel angular scan lines."""
    w, h = 800, 490
    rng = np.random.default_rng(881)
    u, v = np.meshgrid(np.linspace(0, 2*np.pi, 154, endpoint=False),
                       np.linspace(0, 2*np.pi, 355, endpoint=False))
    u = u + rng.normal(0, .0012, u.shape)
    v = v + rng.normal(0, .0015, v.shape)
    r = .37 + .039*np.cos(17*u + 1.65*v)
    x, y = (1 + r*np.cos(v))*np.cos(u), (1 + r*np.cos(v))*np.sin(u)
    z = r*np.sin(v) + .12*np.cos(3*u)
    a, b = .99, -.47
    yy, zz = y*np.cos(a)-z*np.sin(a), y*np.sin(a)+z*np.cos(a)
    sx = w*.5 + 219*(x*np.cos(b)-yy*np.sin(b))
    sy = h*.5 - 219*(x*np.sin(b)+yy*np.cos(b))
    facing = np.clip(.50 + .62*zz, .15, 1.)
    light = np.clip(.45 + .40*np.cos(u+.55) + .25*np.sin(v+.3), .12, 1)
    power = (facing**1.65)*(light+.27)*2.75*rng.lognormal(0,.27, u.shape)
    colors = power[...,None] * (np.array([.26, .90, .67])+
                                 np.clip(zz+.2,0,1)[...,None]*[.61,.07,.10])
    canvas = np.zeros((h,w,3), dtype=np.float32)
    deposit(canvas, sx.ravel(), sy.ravel(), colors.reshape(-1,3))
    return toned(canvas, np.array([13., 33., 31.]))


def learning():
    """Trajectories across a folded two-dimensional parameter manifold."""
    w, h = 800, 490
    rng = np.random.default_rng(355)
    canvas = np.zeros((h,w,3), dtype=np.float32)
    for cohort, color in enumerate([[.54,.75,1.03],[.93,.86,.72],[.31,.48,1.0]]):
        v, u = np.meshgrid(np.linspace(-1,1,75), np.linspace(-1.28,1.28,550))
        u = u + rng.normal(0,.00045,u.shape)
        v = v + rng.normal(0,.0011,v.shape)
        phase = 3.5*u + cohort*2.09
        amplitude = .31 + .69*np.cos(1.32*u-.34)**2
        radius = (51 + 18*v) * amplitude
        sx = w/2 + 298*u + (23+8*v)*np.cos(phase) + 19*v
        sy = h*.51 - 53*u + 44*np.sin(2.65*u) + radius*np.sin(phase)
        sy += 24*v*np.sin(1.2*u + cohort*.72) + 16*u*u*v
        luminance = .10 + .65*(.5 + .5*np.cos(phase))**1.7
        striped = .30 + .72*(.5+.5*np.cos(v*43.0))**4
        fade = np.clip((1.29-abs(u))/.17,.06,1)
        power = striped*luminance*fade*rng.lognormal(0,.28,u.shape)
        deposit(canvas, sx.ravel(), sy.ravel(), (power[...,None]*color).reshape(-1,3))
    return toned(canvas, np.array([17., 27., 53.]))


def systems():
    """A multilayer lattice with sparse directed inter-layer connections."""
    w, h, scale = 800, 490, 2
    rng = np.random.default_rng(713)
    img = Image.new("RGB", (w*scale, h*scale), (32, 36, 23))
    draw = ImageDraw.Draw(img)
    ix, iy = np.meshgrid(np.arange(13), np.arange(10))
    layers = []
    for layer in range(3):
        x = 380 + (ix-6)*35 + (iy-4.5)*29
        y = 317 + (iy-4.5)*13 - (ix-6)*8 - layer*71
        y = y + (9 + layer*3)*np.sin(ix*.39+iy*.48+layer*.8)
        xy = np.stack([x, y], axis=-1)*scale
        layers.append(xy)
        if layer:
            for j, i in zip(*np.where(rng.random(ix.shape)<.135)):
                draw.line([tuple(layers[layer-1][j,i]), tuple(xy[j,i])], fill=(108,113,65), width=2)
        for j, i in np.ndindex(ix.shape):
            node = tuple(xy[j,i])
            for dj, di in [(1,0),(0,1)]:
                if j+dj<xy.shape[0] and i+di<xy.shape[1]:
                    luminosity = (1 - .32*j/9 + .23*layer) * rng.uniform(.67,1.12)
                    shade = tuple(np.minimum(255,np.array([99,109,64])*luminosity).astype(int))
                    draw.line([node,tuple(xy[j+dj,i+di])], fill=shade, width=2)
            if (i+j+layer)%4 == 0 or rng.random()<.12:
                radius = scale * rng.uniform(1.5, 2.45)
                a, b = node
                draw.ellipse((a-radius,b-radius,a+radius,b+radius), fill=(212,205,136))
    return img.resize((w,h), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for name, render in [("hero", terrain), ("perception", perception),
                         ("learning", learning), ("systems", systems)]:
        render().save(OUTPUT / f"{name}.webp", quality=91, method=6)

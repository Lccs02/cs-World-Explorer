"""Render the atlas frontispiece from Natural Earth public-domain data.

Requires Python, NumPy, SciPy and Pillow. RUN: python scripts/build-globe.py
Downloaded intermediates are cached in the system temporary directory. The
published image is self-contained and does not request maps in the browser.
"""
import hashlib
import io
import json
import math
import tempfile
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage

RAW = 'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_'
SOURCES = {
    'land': (RAW + 'land.geojson', 'e874b27a51d146452be360cafb3cc50c86001074a67d534113e6534682f9826b'),
    'lakes': (RAW + 'lakes.geojson', 'd350b75978b26fe839b797c2c529b2fb8f47fb3983c03f4964e36d5df9378a52'),
    'rivers': (RAW + 'rivers_lake_centerlines.geojson', 'f286e0ce978fde999ca2d7a78c764be08542e19b63cded52b05c12d5173ccc51'),
    'ne_shade': ('https://naturalearth.s3.amazonaws.com/50m_raster/GRAY_50M_SR_W.zip',
                 '25230eaa5c82c9e913b9acede197e29e575817e36df9925231c1a1b92a101d8c'),
}
ROOT = Path(__file__).resolve().parents[1]
W, H, SCALE = 650, 430, 2
C = np.array([329.0, 215.0])
R = 175.0
LON, LAT, TILT = np.radians([56.0, 18.5, -10.0])
COS, SIN = math.cos, math.sin
rng = np.random.default_rng(1729)


def source(name):
    url, digest = SOURCES[name]
    cached = Path(tempfile.gettempdir()) / ('globe-' + name)
    content = cached.read_bytes() if cached.exists() else b''
    if hashlib.sha256(content).hexdigest() != digest:
        with urllib.request.urlopen(url, timeout=120) as response:
            content = response.read()
        if hashlib.sha256(content).hexdigest() != digest:
            raise ValueError(f'Upstream file changed: {name}. Verify the source before rebuilding.')
        cached.write_bytes(content)
    return content


def world_layer():
    size = (7200, 3600)
    mask = Image.new('L', size)
    draw = ImageDraw.Draw(mask)
    for dataset, color in [('land', 255), ('lakes', 0)]:
        for feature in json.loads(source(dataset))['features']:
            geom = feature['geometry']
            polys = geom['coordinates'] if geom['type'] == 'MultiPolygon' else [geom['coordinates']]
            for polygon in polys:
                for i, ring in enumerate(polygon):
                    pts = [((x + 180) * 20, (90 - y) * 20) for x, y in ring]
                    draw.polygon(pts, color if i == 0 else 255 - color)
    rivers = Image.new('L', size)
    lines = ImageDraw.Draw(rivers)
    for feature in json.loads(source('rivers'))['features']:
        geom = feature['geometry']
        paths = geom['coordinates'] if geom['type'] == 'MultiLineString' else [geom['coordinates']]
        rank = feature['properties'].get('scalerank', 6)
        if rank <= 5:
            for p in paths:
                lines.line([((x + 180) * 20, (90 - y) * 20) for x, y in p],
                           fill=int(240 - rank * 20), width=5 if rank <= 3 else 3)
    return np.asarray(mask), np.asarray(rivers)


def photograph():
    # Inverse orthographic projection evaluated at each output pixel.
    yy, xx = np.mgrid[:H*SCALE, :W*SCALE]
    x = (xx / SCALE - C[0]) / R
    y = (C[1] - yy / SCALE) / R
    u = x*COS(TILT) + y*SIN(TILT)
    v = -x*SIN(TILT) + y*COS(TILT)
    radius = np.hypot(u, v)
    z = np.sqrt(np.maximum(0, 1-radius**2))
    lat = np.degrees(np.arcsin(np.clip(v*COS(LAT) + z*SIN(LAT), -1, 1)))
    lon = (np.degrees(LON+np.arctan2(u, z*COS(LAT)-v*SIN(LAT)))+180) % 360-180

    def sample(texture):
        h, w = texture.shape
        coords = [(90-lat)/180*h-0.5, (180+lon)/360*w-0.5]
        return ndimage.map_coordinates(texture.astype(np.float32), coords, order=1, mode='nearest')

    land_world, river_world = world_layer()
    land = sample(land_world) / 255
    rivers = sample(river_world) / 255
    with zipfile.ZipFile(io.BytesIO(source('ne_shade'))) as archive:
        hillshade = np.asarray(Image.open(io.BytesIO(archive.read('GRAY_50M_SR_W.tif'))))
    relief = sample(hillshade)
    # Micro-engraving follows real relief. Its ink and paper density are artistic.
    fine = relief - ndimage.gaussian_filter(relief, 3.0)
    mountains = np.clip((relief-146)/75, 0, 1)
    plate = yy/SCALE*1.43 + xx/SCALE*0.47 + 0.055*relief
    stipple = (np.cos(plate*2.28)+1)/2
    hatch = np.clip((stipple-0.46)/0.54, 0, 1) * (7 + mountains*28)
    engrave = 1.08*fine + 0.48*(relief-163) - hatch
    paper_noise = rng.normal(0, 3.7, radius.shape)
    earth_light = np.clip(0.58*z-0.54*x+0.42*y, -0.75, 1)
    land_rgb = np.array([207,184,133]) + (
        44*earth_light + engrave + paper_noise - 76*rivers
    )[:,:,None] * [1.04,0.96,0.76]

    # A narrow coastal echo recalls the waterlining of engraved atlases.
    water = ndimage.distance_transform_edt(land < 0.52)/SCALE
    coast_echo = sum(np.exp(-((water-d)/0.38)**2)*strength
                     for d,strength in [(1.2,23),(2.8,17),(4.6,10),(7,5)])
    sea_lines = (np.cos(yy/SCALE*3.15 + x*2.3 + y*y*1.35)+1)*1.15
    sea_rgb = np.array([44,75,63]) + (
        26*earth_light + paper_noise*0.46 + coast_echo - sea_lines
    )[:,:,None] * [0.90,0.95,0.76]

    rgb = sea_rgb*(1-land[:,:,None]) + land_rgb*land[:,:,None]
    # Estimate geodesic grid line widths in image space; unwrap at the antimeridian.
    def grid(angle, spacing, unwrap=False):
        if unwrap:
            angle = np.degrees(np.unwrap(np.radians(angle),axis=1))
        distance = np.abs((angle + spacing/2) % spacing - spacing/2)
        dy, dx = np.gradient(angle)
        return distance / np.maximum(0.004,np.hypot(dy,dx)) / SCALE
    grid_distance = np.minimum(grid(lat, 15), grid(lon, 15, True))
    major_distance = np.minimum(grid(lat, 30), grid(lon, 30, True))
    ink = 0.37*np.exp(-(grid_distance/0.34)**2) + 0.13*np.exp(-(major_distance/0.40)**2)
    grid_color = land[:,:,None]*[85,77,54]+(1-land[:,:,None])*[176,168,121]
    rgb = rgb*(1-ink[:,:,None]) + grid_color*ink[:,:,None]
    rim_shadow = np.maximum(0, (radius-0.79)/0.21)**1.5
    rgb *= (1-0.38*np.clip(rim_shadow,0,1))[:,:,None]
    alpha = np.clip((1-radius)*R*SCALE+0.5,0,1)*255
    return Image.fromarray(np.uint8(np.clip(np.dstack([rgb, alpha]),0,255)))


def point(x, y):
    return (round(x*SCALE), round(y*SCALE))


def orbit(a,b,tilt):
    t = np.radians(np.linspace(0,360,801))
    angle = math.radians(tilt)
    x,y=a*np.cos(t),b*np.sin(t)
    return [point(C[0]+xp*COS(angle)-yp*SIN(angle), C[1]+xp*SIN(angle)+yp*COS(angle))
            for xp,yp in zip(x,y)]


def projection(lon,lat):
    lam, phi = np.radians([lon,lat])
    u = COS(phi)*SIN(lam-LON)
    v = COS(LAT)*SIN(phi)-SIN(LAT)*COS(phi)*COS(lam-LON)
    return C + R*np.array([u*COS(TILT)-v*SIN(TILT), -u*SIN(TILT)-v*COS(TILT)])


def label(draw, content, center, size, spacing, color, italic=False):
    face = 'LiberationSerif-Italic.ttf' if italic else 'LiberationSerif-Regular.ttf'
    try:
        font = ImageFont.truetype(face, size*SCALE)
    except OSError:
        font = ImageFont.load_default(size=size*SCALE)
    advance = [draw.textlength(char, font=font) for char in content]
    x = center[0]*SCALE - (sum(advance)+spacing*SCALE*(len(content)-1))/2
    for char,width in zip(content,advance):
        draw.text((x,center[1]*SCALE),char,font=font,fill=color,anchor='lm')
        x += width+spacing*SCALE


def render():
    layer = Image.new('RGBA',(W*SCALE,H*SCALE))
    draw = ImageDraw.Draw(layer)
    gold = (202,178,118)
    pale = (229,208,154)
    for a,b,angle,opacity in [(249,105,-23,86),(216,129,32,45),(283,55,-9,42)]:
        draw.line(orbit(a,b,angle),fill=gold+(opacity,),width=1)
    # Meridian for a navigational sight, broken at the cardinal marks.
    for radius, opacity in [(R+7,115),(R+11,42),(R+23,47)]:
        draw.ellipse([point(*(C-radius)),point(*(C+radius))],outline=gold+(opacity,),width=1)
    for degree in range(360):
        theta=math.radians(degree)
        direction=np.array([COS(theta),SIN(theta)])
        length = 6 if degree%10==0 else (3.8 if degree%5==0 else 1.6)
        draw.line([point(*(C+direction*(R+7))),point(*(C+direction*(R+7+length)))],
                  fill=gold+((170 if degree%10==0 else 71),),width=1)
    # Sparse observational stars, fixed at reproducible positions.
    for i in range(77):
        px,py=rng.uniform(20,W-20),rng.uniform(10,H-10)
        if np.hypot(px-C[0],py-C[1]) < R+20: continue
        rad = rng.uniform(0.4,1.05)
        draw.ellipse([point(px-rad,py-rad),point(px+rad,py+rad)],fill=pale+(int(rng.uniform(55,160)),))
    for px,py,rad in [(74,141,5),(105,307,3.5),(561,64,4.5),(561,293,6),(142,63,3)]:
        draw.line([point(px-rad,py),point(px+rad,py)],fill=pale+(148,),width=1)
        draw.line([point(px,py-rad),point(px,py+rad)],fill=pale+(148,),width=1)
        draw.ellipse([point(px-1,py-1),point(px+1,py+1)],fill=pale+(120,))
    layer.alpha_composite(photograph())
    overlay = Image.new('RGBA',layer.size)
    draw=ImageDraw.Draw(overlay)
    draw.ellipse([point(*(C-R)),point(*(C+R))],outline=(237,213,155,195),width=2)
    draw.ellipse([point(*(C-R+1.3)),point(*(C+R-1.3))],outline=(60,68,48,135),width=1)
    for name, lon, lat, size, spacing in [('AFRICA',20,9,8,1.8),('ASIA',79,48,8,2.1),
                                          ('INDIAN OCEAN',78,-24,7,1.2)]:
        color=(42,51,37,196) if name!='INDIAN OCEAN' else (224,209,160,171)
        label(draw,name,projection(lon,lat),size,spacing,color,italic=True)
    layer.alpha_composite(overlay)
    # Use normal RGBA instead of palette conversion to avoid haloes on dark themes.
    target = ROOT / 'public/art/globe.png'
    target.parent.mkdir(parents=True, exist_ok=True)
    layer.save(target, 'PNG', optimize=True)
    print(f'{target.name} {layer.width}×{layer.height}, {target.stat().st_size:,} bytes')


if __name__ == '__main__':
    render()

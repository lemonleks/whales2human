"""Refresh the viewer's NOAA DEM snapshots. Pixel centres on a local metre grid."""
import io, json, math, urllib.parse, urllib.request
from pathlib import Path
import numpy as np
from PIL import Image

SERVICE='https://gis.ngdc.noaa.gov/arcgis/rest/services/DEM_mosaics/DEM_all/ImageServer/exportImage'
ARCHIVE='https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/rockhopper/'
import sys


def grid(name):
    meta={}
    if name.startswith('dep'):
        url=f'{ARCHIVE}{name}/metadata/NGoMexPAM_Rockhopper_{name.upper()}.json'
        d=json.load(urllib.request.urlopen(url,timeout=30))['DEPLOYMENT']
        lat,lon=float(d['DEPLOY_LAT']),float(d['DEPLOY_LON'])
        meta=dict(url=url,bottom=-float(d['DEPLOY_BOTTOM_DEPTH']),receiver=-float(d['DEPLOY_INSTRUMENT_DEPTH']))
        step=100
    else:
        lat,lon,step={'Dominica':(15.42,-61.5,800),'Pearl and Hermes Reef':(27.8,-175.8,800),
                      'Saipan':(15.2,145.75,800),'Gulf of Mexico':(27,-90,5000)}[name]
    n=101
    dy=step*n/2/111000
    dx=step*n/2/(111320*math.cos(math.radians(lat)))
    params=dict(bbox=f'{lon-dx},{lat-dy},{lon+dx},{lat+dy}',bboxSR=4326,size=f'{n},{n}',
                format='tiff',pixelType='F32',interpolation='RSP_BilinearInterpolation',
                imageSR=4326,adjustAspectRatio='false',f='image')
    src=SERVICE+'?'+urllib.parse.urlencode(params)
    raw=urllib.request.urlopen(src,timeout=90).read()
    z=-np.asarray(Image.open(io.BytesIO(raw)),dtype=float)
    assert z.shape==(n,n) and np.isfinite(z).all() and abs(z).max()<12000 and np.ptp(z)>0
    print(name,lat,lon,meta.get('bottom'),z[50,50],z.min(),z.max(),flush=True)
    return dict(meta,lat=lat,lon=lon,step=step,source=src,z=np.round(z,1).tolist())


if __name__=='__main__':
    out = Path(sys.argv[1])
    names = sys.argv[2:] or ['Dominica']
    allowed = {'dep03_s3','dep03_s6','Dominica','Pearl and Hermes Reef','Saipan','Gulf of Mexico'}
    if not set(names) <= allowed:
        raise ValueError('Unknown region')
    data = {name:grid(name) for name in names}
    with out.open('x') as stream:
        json.dump(data,stream)

import glob,os
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
def f(p):
    o=p[:-4]+('.png' if 'opacity' in p else '.jpg')
    if os.path.exists(o): return 0
    i=Image.open(p); 
    if 'opacity' in p: i.convert('RGBA').save(o)
    else: i.convert('RGB').save(o,quality=93)
    return 1
if __name__=='__main__':
    with ProcessPoolExecutor(6) as ex: print(sum(ex.map(f,[p for p in glob.glob('dl/rb/Avatars/*/*/Textures/*.tga') if 'normal' in p or 'color' in p])))

from PIL import Image
import glob, os
Image.MAX_IMAGE_PIXELS = None
d = r'c:\Proyecto Antigravity Edmon\_ground\V109\croquis_digitalizados\png_300dpi'
o = r'c:\Proyecto Antigravity Edmon\_ground\V135_croquis_preview'
AX, AY = 20.065, 8.979
s = 96.78
R = {'PB': ('2-NIVEL*', (1601.0, 2307.5)), 'EP': ('3-NIVEL*', (1604.5, 2306.5)), 'SS': ('1-NIVEL*', (1564.0, 2178.5))}
for k, (pat, c) in R.items():
    f = glob.glob(os.path.join(d, pat))[0]
    im = Image.open(f).convert('RGB')
    x0 = int(c[0] - (16 - AY) * s); x1 = int(c[0] + (AY - 4) * s)
    y0 = int(c[1] - (26 - AX) * s); y1 = int(c[1] + (AX - 4) * s)
    cr = im.crop((x0, y0, x1, y1)).rotate(-90, expand=True)
    print(k, cr.size)
    cr.save(os.path.join(o, 'crop_%s_asc.png' % k))

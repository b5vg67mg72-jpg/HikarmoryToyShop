"""Rectify visible box artwork using reviewed corner coordinates; retain originals."""
import json
from pathlib import Path
from PIL import Image

def solve(matrix, values):
    rows = [list(map(float, row)) + [float(value)] for row, value in zip(matrix, values)]
    for col in range(len(values)):
        pivot = max(range(col, len(values)), key=lambda row: abs(rows[row][col]))
        rows[col], rows[pivot] = rows[pivot], rows[col]
        scale = rows[col][col]
        rows[col] = [value / scale for value in rows[col]]
        for row in range(len(values)):
            if row != col:
                scale = rows[row][col]
                rows[row] = [a - scale*b for a,b in zip(rows[row],rows[col])]
    return [row[-1] for row in rows]

configs = json.loads(Path('scripts/flat-photo-corners.json').read_text())
for config in configs:
    w,h = config['size']
    matrix, values = [], []
    for (x,y),(u,v) in zip([(0,0),(w,0),(w,h),(0,h)],config['quad']):
        matrix += [[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]]
        values += [u,v]
    with Image.open(config['source']) as original:
        corrected = original.convert('RGB').transform((w,h), Image.Transform.PERSPECTIVE, solve(matrix,values), Image.Resampling.BICUBIC)
        if config['rotate']:
            corrected = corrected.rotate(config['rotate'],expand=True)
        target = Path(config['target'])
        target.parent.mkdir(parents=True,exist_ok=True)
        corrected.save(target,'WEBP',quality=92)

replacements = {config['source']:config['target'] for config in configs}
for catalog in Path('.').glob('*-products.json'):
    products = json.loads(catalog.read_text())
    changed = False
    for product in products:
        if product['image'] in replacements:
            product['image'] = replacements[product['image']]
            changed = True
    if changed:
        catalog.write_text(json.dumps(products,ensure_ascii=False,indent=2)+'\n')
print('Straightened',len(configs),'box photographs.')

import json
from pathlib import Path
from PIL import Image, ImageOps

# Originals stay untouched; only the catalog thumbnails are trimmed and cropped.
root = Path('.')
count = 0
for catalog in root.glob('*-products.json'):
    products = json.loads(catalog.read_text())
    for product in products:
        source = Path(product['image'])
        if not source.is_file():
            continue
        with Image.open(source) as original:
            image = original.convert('RGB')
            # Existing catalog canvases use a near-white background. Trim only
            # empty outside margins, keeping the original photo's content bounds.
            mask = image.point(lambda value: 255 if value < 225 else 0).convert('L').point(lambda value: 255 if value else 0)
            bounds = mask.getbbox()
            if bounds:
                image = image.crop(bounds)
            thumbnail = ImageOps.fit(image, (600, 600), method=Image.Resampling.LANCZOS)
            target = Path('assets/thumbnails') / source.relative_to('assets')
            target.parent.mkdir(parents=True, exist_ok=True)
            thumbnail.save(target, 'WEBP', quality=88)
            product['thumbnail'] = target.as_posix()
            count += 1
    catalog.write_text(json.dumps(products, ensure_ascii=False, indent=2) + '\n')
print(f'Normalized {count} catalog thumbnails; all are 600 by 600.')

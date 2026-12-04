#!/usr/bin/env python3
"""Prepare Cloudflare static files and the Node API's image index."""
import argparse
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import shutil
import struct
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def png_provenance(path):
    data = path.read_bytes()
    if not data.startswith(b'\x89PNG\r\n\x1a\n'):
        raise ValueError(f'Invalid PNG: {path}')
    offset = 8
    while offset < len(data):
        length, kind = struct.unpack_from('>I4s', data, offset)
        chunk = data[offset + 8:offset + 8 + length]
        if kind == b'iTXt' and chunk.startswith(b'OWSPACE provenance\0\0\0\0\0'):
            return json.loads(chunk.split(b'\0', 5)[5])
        offset += length + 12
    raise ValueError(f'No embedded provenance: {path}')


def choose_assets(originals, generated):
    social_file = originals / 'supplemental-sources.json'
    social = json.loads(social_file.read_text()) if social_file.is_file() else {}
    choices = {}
    for path in sorted(originals.glob('20[12][0-9]/*')):
        if path.suffix not in {'.jpg', '.png'}:
            continue
        day = date.fromisoformat(path.stem)
        if day.year < 2015 or day == date(2024, 3, 14):
            continue  # Early entries were not date-verified; March 14 points to January 14 upstream.
        key = day.isoformat()
        if key in choices:
            raise ValueError(f'Two source files for {key}')
        metadata = {'kind': 'original'}
        if key in social:
            record = social[key]
            if sha256(path.read_bytes()).hexdigest() != record['sha256']:
                raise ValueError(f'Archive source hash no longer matches: {key}')
            metadata = {'kind': 'original', 'sourceUrl': record['sourcePost']}
        choices[key] = (path, metadata)

    for path in sorted(generated.glob('*.png')):
        key, _, variant = path.stem.rpartition('-')
        if variant not in {'recreated', 'restored'}:
            continue
        date.fromisoformat(key)
        if variant == 'recreated' and key in choices:
            continue
        provenance = png_provenance(path)
        expected_type = 'ai_restoration' if variant == 'restored' else 'generated_recreation'
        if provenance.get('date') != key or provenance.get('assetType') != expected_type or provenance.get('isOriginal') is not False:
            raise ValueError(f'Unexpected provenance for {path}')
        metadata = {
            'kind': variant,
            'sourceUrl': provenance.get('sourcePost') or provenance['quoteSourceUrl'],
            'referenceDate': provenance['referenceDate'],
            'text': {
                'motto': provenance['motto'],
                'quote': provenance['quote'],
                'author': provenance.get('quoteAuthor') or provenance['credit'].split('，')[-1].split('　')[0],
                'source': provenance.get('quoteWork', provenance.get('work', '')).strip('《》'),
            },
        }
        choices[key] = (path, metadata)
    return choices


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('originals', type=Path, help='Existing data/images directory')
    parser.add_argument('generated', type=Path, help='Directory containing PNG reconstructions with provenance')
    args = parser.parse_args()
    if not args.originals.is_dir() or not args.generated.is_dir():
        parser.error('both input directories must exist')
    assets = choose_assets(args.originals, args.generated)
    if not assets:
        parser.error('no images found')
    output = ROOT / '.archive-public'
    index_path = ROOT / 'data/calendar-images.json'
    index_path.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ROOT, prefix='.archive-build-') as temp:
        staged = Path(temp) / 'public'
        (staged / 'calendar').mkdir(parents=True)
        (staged / '_headers').write_text('/calendar/*\n  Access-Control-Allow-Origin: *\n'
                                         '  Cache-Control: public, max-age=86400\n', encoding='utf-8')
        index = {}
        for day, (source, metadata) in sorted(assets.items()):
            relative = f'calendar/{day}{source.suffix}'
            shutil.copyfile(source, staged / relative)
            index[day] = {'path': relative, **metadata}
        staged_index = Path(temp) / 'index.json'
        staged_index.write_text(json.dumps(index, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
        if output.exists():
            shutil.rmtree(output)
        staged.rename(output)
        staged_index.replace(index_path)
    print(f'Prepared {len(index)} images in {output}')


if __name__ == '__main__':
    main()

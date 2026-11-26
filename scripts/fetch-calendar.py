#!/usr/bin/env python3
"""Download OWSPACE calendar images concurrently and resume from local JPEGs."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, timedelta, datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--from-year', type=int, default=2017, help='First year (default: 2017)')
parser.add_argument('--to-year', type=int, default=2026, help='Last year, inclusive (default: 2026)')
parser.add_argument('--workers', type=int, default=16, help='Concurrent downloads (default: 16)')
args = parser.parse_args()
if args.from_year < 2000 or args.to_year < args.from_year or args.to_year > 2100:
    parser.error('year range must be between 2000 and 2100, and from-year <= to-year')
if not 1 <= args.workers <= 64:
    parser.error('--workers must be between 1 and 64')

root = Path(__file__).resolve().parents[1]

def fetch(day):
    name = day.isoformat()
    out = root / 'data' / 'images' / str(day.year)
    out.mkdir(parents=True, exist_ok=True)
    target = out / f'{name}.jpg'
    url = f'https://img.owspace.com/Public/uploads/Download/{day.year}/{day:%m%d}.jpg'
    record = {'date': name, 'sourceUrl': url}
    payload = target.read_bytes() if target.exists() else b''
    if not payload.startswith(b'\xff\xd8\xff'):
        temp = target.with_suffix('.jpg.part')
        result = subprocess.run([
            'curl', '--silent', '--show-error', '--location', '--retry', '2',
            '--connect-timeout', '15', '--max-time', '45', '--output', str(temp),
            '--write-out', '%{http_code}', url,
        ], capture_output=True, text=True)
        payload = temp.read_bytes() if temp.exists() else b''
        if result.returncode or result.stdout != '200' or not payload.startswith(b'\xff\xd8\xff'):
            temp.unlink(missing_ok=True)
            record.update(status='unavailable', httpStatus=result.stdout,
                          error=result.stderr.strip() or 'Not a successful JPEG response')
            return record
        temp.replace(target)
    record.update(status='downloaded', path=str(target.relative_to(root)),
                  bytes=len(payload), sha256=hashlib.sha256(payload).hexdigest())
    return record

days = [date(year, 1, 1) + timedelta(days=offset)
        for year in range(args.from_year, args.to_year + 1)
        for offset in range((date(year + 1, 1, 1) - date(year, 1, 1)).days)]
records = []
print(f'Downloading {len(days)} dates across {args.from_year}-{args.to_year} with {args.workers} workers.', flush=True)
with ThreadPoolExecutor(max_workers=args.workers) as pool:
    futures = {pool.submit(fetch, day): day for day in days}
    for future in as_completed(futures):
        try:
            record = future.result()
        except Exception as error:
            day = futures[future]
            record = {'date': day.isoformat(), 'status': 'error', 'error': str(error)}
        records.append(record)
        print(f"{record['date']} {record['status']}", flush=True)

fetched_at = datetime.now(timezone.utc).isoformat()
for year in range(args.from_year, args.to_year + 1):
    year_records = sorted((r for r in records if r['date'].startswith(f'{year}-')), key=lambda r: r['date'])
    manifest = {'year': year, 'fetchedAt': fetched_at,
                'downloaded': sum(r['status'] == 'downloaded' for r in year_records),
                'unavailable': sum(r['status'] != 'downloaded' for r in year_records),
                'images': year_records}
    out = root / 'data' / 'images' / str(year)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
total_ok = sum(r['status'] == 'downloaded' for r in records)
print(f'Complete: {total_ok} downloaded, {len(records) - total_ok} unavailable or failed.')

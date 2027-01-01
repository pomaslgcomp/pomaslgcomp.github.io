"""Preserve Search Console ownership when replacing the organization planner."""
from pathlib import Path
import argparse
import re

ROOT = Path(__file__).resolve().parents[1]
TAG = b'<meta name="google-site-verification" content="8jg8no38jDqRfFG9-NnglLYwyr3yJc3c87EHOb01K7Y" />'
pages = [ROOT / name for name in ('index.html', 'planner.html')]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--check', action='store_true', help='Validate without changing files')
args = parser.parse_args()

def prepare(page):
    data = page.read_bytes()
    head = re.split(rb'<(?:script|/head|body)\b', data, maxsplit=1, flags=re.I)[0]
    if data.count(TAG) == 1 and TAG in head:
        return data
    if args.check or TAG in data:
        raise SystemExit(f'{page.name}: missing, misplaced or duplicate verification tag')
    charset = re.search(rb'<meta charset="utf-8">(\r?\n)', head, re.I)
    if not charset:
        raise SystemExit(f'{page.name}: unexpected head markup, review before release')
    pos = charset.end()
    return data[:pos] + TAG + charset[1] + data[pos:]

first, second = map(prepare, pages)
if first != second:
    raise SystemExit('Planner pages differ. Update both from the same build.')
for page in pages:
    if not args.check and page.read_bytes() != first:
        page.write_bytes(first)
print('Organization verification tag present on both matching pages.')

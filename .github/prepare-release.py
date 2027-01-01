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
    # Search Console needs explicit head markup even when browsers infer it.
    original = data
    if b'<head>' not in data:
        data = data.replace(b'<html lang="en"><meta', b'<html lang="en">\n<head>\n<meta', 1)
        data = data.replace(b'</style>\n<header>', b'</style>\n</head>\n<body>\n<header>', 1)
        data = data.replace(b'</script></html>', b'</script>\n</body>\n</html>', 1)
    if TAG not in data:
        data = data.replace(b'<meta charset="utf-8">', b'<meta charset="utf-8">\n' + TAG, 1)

    head = re.match(rb'<!doctype html>\s*<html[^>]*>\s*<head>(.*?)</head>\s*<body\b', data, re.I | re.S)
    if (not head or data.count(TAG) != 1 or
            not head[1].strip().startswith(b'<meta charset="utf-8">\n' + TAG)):
        raise SystemExit(f'{page.name}: unexpected head markup or verification tag')
    if args.check and data != original:
        raise SystemExit(f'{page.name}: run the release helper before publishing')
    return data

first, second = map(prepare, pages)
if first != second:
    raise SystemExit('Planner pages differ. Update both from the same build.')
for page in pages:
    if not args.check and page.read_bytes() != first:
        page.write_bytes(first)
print('Organization verification tag present on both matching pages.')

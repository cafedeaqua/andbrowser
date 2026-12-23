"""Reject damaged text in publishable HTML. Run before publishing."""
import argparse
import re
from html import unescape
from pathlib import Path


def check_site(root):
    errors = []
    files = sorted(root.rglob('*.html'))
    if not files:
        return [f'{root}: no HTML files found']
    for path in files:
        try:
            text = path.read_text(encoding='utf-8', errors='strict')
        except UnicodeDecodeError:
            errors.append(f'{path}: invalid UTF-8')
            continue
        for number, line in enumerate(text.splitlines(), 1):
            # Decode entities too, so &#63; and &#xfffd; cannot hide damage.
            if re.search(r'\?{3,}|\ufffd', unescape(line)):
                errors.append(f'{path}:{number}: repeated question marks or replacement character')
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', nargs='?', type=Path, default=Path('static-site'))
    args = parser.parse_args()
    errors = check_site(args.root)
    if errors:
        print('\n'.join(errors))
        return 1
    print(f'PASS: HTML text encoding check ({args.root})')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

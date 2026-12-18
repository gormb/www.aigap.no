#!/usr/bin/env python3
"""Move downloaded v* media into i/ when its m* redir row exists.

    python vlink_dl_get.py <dest_dir> <pattern>

Looks in ~/Downloads for files matching <pattern> (e.g. /v*.*). A file
v<name>.<ext> is moved to <dest_dir> only if public.redir has the matching
m<name> row. If a v<name> row already exists it is still moved, with a note
that the existing redir row is not updated.
"""
import glob, json, os, re, shutil, sys, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def redir_ids(prefix):
    text = open(os.path.join(ROOT, 'db.js'), encoding='utf8').read()
    url = re.search(r'url\s*:\s*"([^"]+)"', text).group(1)
    key = re.search(r'publishableKey\s*:\s*"([^"]+)"', text).group(1)
    headers = {'apikey': key, 'Authorization': 'Bearer ' + key}
    path = '/rest/v1/redir?select=id&id=like.' + prefix + '*'
    req = urllib.request.Request(url + path, headers=headers, method='GET')
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            rows = json.loads(r.read() or b'[]')
    except urllib.error.HTTPError as e:
        raise SystemExit('vlink_dl_get.py: GET %s -> HTTP %s: %s'
                         % (path, e.code, e.read().decode('utf8', 'replace')[:300]))
    except urllib.error.URLError as e:
        raise SystemExit('vlink_dl_get.py: GET %s -> %s' % (path, e.reason))
    return {str(row.get('id') or '').lower() for row in rows}


def main(argv):
    if len(argv) < 2:
        raise SystemExit('usage: python vlink_dl_get.py <dest_dir> <pattern>')
    dest = argv[0]
    downloads = os.path.join(os.path.expanduser('~'), 'Downloads')
    pattern = os.path.join(downloads, argv[1].lstrip('/\\'))
    files = [p for p in sorted(glob.glob(pattern)) if os.path.isfile(p)]
    if not files:
        print('No downloaded files matching %s' % pattern)
        return 0

    m_ids = redir_ids('m')
    v_ids = redir_ids('v')
    os.makedirs(dest, exist_ok=True)
    moved = skipped = 0
    for src in files:
        name = os.path.basename(src)
        stem = os.path.splitext(name)[0].lower()
        mid = 'm' + stem[1:]
        if not stem.startswith('v') or mid not in m_ids:
            print('skip %-20s no matching redir row %s' % (name, mid))
            skipped += 1
            continue
        dst = os.path.join(dest, name)
        if os.path.exists(dst):
            os.remove(dst)
        shutil.move(src, dst)
        moved += 1
        if stem in v_ids:
            print('moved %-19s -> %s (redir row %s already exists - not updated)'
                  % (name, dst, stem))
        else:
            print('moved %-19s -> %s' % (name, dst))
    print('%d moved, %d skipped' % (moved, skipped))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

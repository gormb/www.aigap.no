#!/usr/bin/env python3
"""v* media files in i/ and their public.redir rows.

    python vlink.py status [path]   read-only report
    python vlink.py update [path]   add missing rows and copy vrtn.png to i/<id>.png

path is a directory or glob (default ../i/v*.*). update only inserts; existing
rows are never changed or deleted.
"""
import csv, glob, json, os, re, shutil, sys, urllib.error, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
IMG = os.path.join(ROOT, 'i')
DEFAULT_PATH = os.path.join(HERE, '..', 'i', 'v*.*')
ART = os.path.join(IMG, 'vrtn.png')
EXTS = ('mp4', 'm4v', 'mov', 'webm', 'mkv', 'avi',
        'm4a', 'mp3', 'aac', 'wav', 'flac', 'ogg', 'oga', 'opus')


def api(method, path, body=None):
    text = open(os.path.join(ROOT, 'db.js'), encoding='utf8').read()
    url = re.search(r'url\s*:\s*"([^"]+)"', text).group(1)
    key = re.search(r'publishableKey\s*:\s*"([^"]+)"', text).group(1)
    headers = {'apikey': key, 'Authorization': 'Bearer ' + key}
    data = None
    if body is not None:
        headers['Content-Type'] = 'application/json'
        headers['Prefer'] = 'return=minimal'
        data = json.dumps(body).encode()
    req = urllib.request.Request(url + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            raw = r.read()
            return json.loads(raw) if raw else None
    except urllib.error.HTTPError as e:
        raise SystemExit('vlink.py: %s %s -> HTTP %s: %s'
                         % (method, path, e.code, e.read().decode('utf8', 'replace')[:300]))
    except urllib.error.URLError as e:
        raise SystemExit('vlink.py: %s %s -> %s' % (method, path, e.reason))


def scan_media(arg=None):
    if not arg:
        patterns = [DEFAULT_PATH]
    elif os.path.isdir(arg):
        patterns = [os.path.join(arg, 'v*.*'), os.path.join(arg, 'i', 'v*.*')]
    else:
        patterns = [arg]
    order = {e: i for i, e in enumerate(EXTS)}
    found = {}
    for pattern in patterns:
        for path in sorted(glob.glob(pattern)):
            name = os.path.basename(path)
            stem, ext = os.path.splitext(name)
            ext = ext.lower().lstrip('.')
            if ext not in EXTS or not re.match(r'^v[A-Za-z0-9]+$', stem):
                continue
            found.setdefault(stem.lower(), []).append((order[ext], name))
    if not found and len(patterns) > 1:
        return scan_media(patterns[1])
    return {k: [n for _, n in sorted(v)] for k, v in found.items()}


def redir_rows():
    return api('GET', '/rest/v1/redir?select=id,url,desc,"group",sort,qr,present&id=like.v*') or []


def subchapter(vid):
    mid = 'm' + vid[1:]
    md = os.path.join(ROOT, 'm.md')
    if os.path.exists(md):
        pat = re.compile(r'aigap\.no/' + re.escape(mid) + r'(?![A-Za-z0-9])', re.I)
        sub = ''
        for line in open(md, encoding='utf8'):
            l = line.strip()
            if l.startswith('### '):
                sub = l[4:].strip()
            elif pat.search(l):
                if sub:
                    return sub
                break
    csvp = os.path.join(ROOT, 'bu', 'music.csv')
    if os.path.exists(csvp):
        with open(csvp, encoding='utf-8-sig', newline='') as f:
            for row in csv.reader(f, delimiter=';'):
                if row and row[0].strip().lower() == mid and len(row) > 3 and row[3].strip():
                    return row[3].strip()
    return None


def art_state(v):
    if os.path.exists(os.path.join(IMG, v + '.png')):
        return 'art i/%s.png' % v
    if os.path.exists(ART):
        return 'art i/%s.png MISSING (would copy i/vrtn.png)' % v
    return 'art i/%s.png MISSING (i/vrtn.png not found)' % v


def cmd_status(arg):
    vids = scan_media(arg)
    rows = {str(r.get('id') or '').lower(): r for r in redir_rows()}
    missing = [v for v in sorted(vids) if v not in rows]
    there = [v for v in sorted(vids) if v in rows]
    extra = sorted(set(rows) - set(vids))

    print('NOT in public.redir: %d' % len(missing))
    for v in missing:
        d = subchapter(v)
        print('  %-8s %-30s %-44s %s'
              % (v, ','.join('i/' + f for f in vids[v]), art_state(v),
                 ('desc "%s"' % d) if d else 'no m* song/subchapter found'))
    print('IN public.redir: %d' % len(there))
    for v in there:
        print('  %-8s %-30s %-44s url %s'
              % (v, ','.join('i/' + f for f in vids[v]), art_state(v),
                 rows[v].get('url') or ''))
    if extra:
        print('IN public.redir, no local media file: %d' % len(extra))
        for v in extra:
            print('  %-8s url %s' % (v, rows[v].get('url') or ''))
    return 0


def cmd_update(arg):
    vids = scan_media(arg)
    rows = {str(r.get('id') or '').lower(): r for r in redir_rows()}
    todo = [v for v in sorted(vids) if v not in rows]
    copied = 0
    added = 0

    for v in sorted(vids):
        dst = os.path.join(IMG, v + '.png')
        if os.path.exists(dst):
            continue
        if not os.path.exists(ART):
            print('WARN %s: no i/%s.png artwork and i/vrtn.png missing' % (v, v))
            continue
        shutil.copyfile(ART, dst)
        print('copied i/%s.png from i/vrtn.png' % v)
        copied += 1

    for v in todo:
        desc = subchapter(v) or v
        row = {'id': v, 'url': 'https://aigap.no/i/' + vids[v][0], 'desc': desc,
               'group': 'Music', 'sort': 5.699, 'qr': '21M5tu', 'present': 'qr'}
        api('POST', '/rest/v1/redir', row)
        print('added %-8s %-34s "%s"' % (v, row['url'], desc))
        added += 1

    if not vids:
        print('No v* media found')
    elif not added and not copied:
        print('Nothing to do: %d v* media already in public.redir, artwork present' % len(vids))
    else:
        print('Done: %d added to public.redir, %d artwork copied' % (added, copied))
    return 0


def main(argv):
    mode = None
    arg = None
    for a in argv:
        if a.lower() in ('status', 'update'):
            mode = a.lower()
        elif arg is None:
            arg = a
    if mode == 'status':
        return cmd_status(arg)
    if mode == 'update':
        return cmd_update(arg)
    raise SystemExit('usage: python vlink.py status|update [../i/v*.*]')


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

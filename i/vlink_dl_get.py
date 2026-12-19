#!/usr/bin/env python3
"""Move downloaded v* media into i/ when its m* redir row exists.

    python vlink_dl_get.py <dest_dir> <pattern>

Looks in ~/Downloads for files matching <pattern> (e.g. /v*.*). A file
v<name>.<ext> is moved to <dest_dir> only if public.redir has the matching
m<name> row. .mov files are converted to .mp4; if a video is wider than tall
a rotated copy v<name>_r.* is saved next to it. If a v<name> row already
exists the file is still moved, with a note that the redir row is not updated.
"""
import glob, json, os, re, shutil, subprocess, sys, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIDEO_EXT = ('.mp4', '.mov', '.m4v')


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


def ffmpeg_exe():
    exe = shutil.which('ffmpeg')
    if exe:
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        raise SystemExit('vlink_dl_get.py: ffmpeg not found '
                         '(install ffmpeg or: python3 -m pip install --user imageio-ffmpeg)')


def run(cmd):
    p = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    return p.returncode == 0, p.stderr


def video_size(ff, path):
    ok, err = run([ff, '-hide_banner', '-i', path])
    m = re.search(r'Video:[^\n]*?(?<![\dA-Za-z])(\d{2,5})x(\d{2,5})(?![\dA-Za-z])', err)
    if not m:
        return None, None
    w, h = int(m.group(1)), int(m.group(2))
    rot = re.search(r'rotation of (-?\d+(?:\.\d+)?) degrees', err)
    if rot and int(round(abs(float(rot.group(1))))) % 180 == 90:
        w, h = h, w
    return w, h


def to_mp4(ff, src, dst):
    ok, err = run([ff, '-hide_banner', '-loglevel', 'error', '-y', '-i', src,
                   '-map', '0:v:0', '-map', '0:a:0?', '-c', 'copy',
                   '-strict', 'unofficial', '-movflags', '+faststart', dst])
    if ok:
        return True, err
    return run([ff, '-hide_banner', '-loglevel', 'error', '-y', '-i', src,
                '-map', '0:v:0', '-map', '0:a:0?', '-c:v', 'libx264',
                '-preset', 'veryfast', '-crf', '23', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-movflags', '+faststart', dst])


def rotate_copy(ff, src):
    base, ext = os.path.splitext(src)
    dst = base + '_r' + ext
    ok, err = run([ff, '-hide_banner', '-loglevel', 'error', '-y', '-i', src,
                   '-vf', 'transpose=1', '-c:v', 'libx264', '-preset', 'veryfast',
                   '-crf', '23', '-pix_fmt', 'yuv420p', '-c:a', 'copy',
                   '-movflags', '+faststart', dst])
    return dst, ok, err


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
    moved = skipped = rotated = 0
    for src in files:
        name = os.path.basename(src)
        stem = os.path.splitext(name)[0]
        key = stem.lower()
        mid = 'm' + key[1:]
        if not key.startswith('v') or mid not in m_ids:
            print('skip %-20s no matching redir row %s' % (name, mid))
            skipped += 1
            continue
        note = (' (redir row %s already exists - not updated)' % key) if key in v_ids else ''
        ext = os.path.splitext(name)[1].lower()
        if ext == '.mov':
            ff = ffmpeg_exe()
            dst = os.path.join(dest, stem + '.mp4')
            ok, err = to_mp4(ff, src, dst)
            if not ok:
                print('skip %-20s mp4 conversion failed: %s' % (name, err.strip()[-200:]))
                skipped += 1
                continue
            os.remove(src)
            print('converted %-17s -> %s%s' % (name, dst, note))
            moved += 1
        else:
            dst = os.path.join(dest, name)
            if os.path.exists(dst):
                os.remove(dst)
            shutil.move(src, dst)
            print('moved %-20s -> %s%s' % (name, dst, note))
            moved += 1
        if os.path.splitext(dst)[1].lower() in VIDEO_EXT:
            ff = ffmpeg_exe()
            w, h = video_size(ff, dst)
            if w and h and w > h:
                rdst, ok, err = rotate_copy(ff, dst)
                if ok:
                    print('rotated %-18s -> %s (%dx%d -> %dx%d)' % (dst, rdst, w, h, h, w))
                    rotated += 1
                else:
                    print('WARN rotate failed for %s: %s' % (dst, err.strip()[-200:]))
    print('%d moved (%d rotated), %d skipped' % (moved, rotated, skipped))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

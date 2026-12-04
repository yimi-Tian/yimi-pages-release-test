#!/usr/bin/env python3
"""產生『合成』測試站台與控制檔（全部為合成資料；不含任何社大真實內容）。
  make_synthetic.py site --label A|B --out <資料夾> [--big-mb 242]
  make_synthetic.py control --zip <zip> --tag <tag> --approvals <csv> --out <control 資料夾> [--append]
"""
import argparse, csv, hashlib, os, random, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pack_release as P

def png(path, rgb):
    raw = b''.join(b'\x00' + bytes(rgb) * 16 for _ in range(16))
    def ch(t, d): c = struct.pack('>I', len(d)) + t + d; return c + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', 16, 16, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw)) + ch(b'IEND', b''))

def site(label, out, big_mb=0):
    os.makedirs(out + '/sub/deep', exist_ok=True); os.makedirs(out + '/img', exist_ok=True)
    col = (200, 60, 60) if label == 'A' else (60, 120, 200)
    open(out + '/index.html', 'w', encoding='utf-8').write(f'<!doctype html><meta charset=utf-8><title>SYNTHETIC-{label}</title><link rel=stylesheet href=style.css><h1>合成測試網站 版本 {label}</h1><p id=ver>SYNTHETIC-{label}</p><img src=img/logo.png alt=""><a href=sub/page.html>子頁</a> <a href=sub/deep/leaf.html>深層頁</a>')
    open(out + '/style.css', 'w').write('h1{color:#%02x%02x%02x}' % col)
    open(out + '/sub/page.html', 'w', encoding='utf-8').write(f'<!doctype html><meta charset=utf-8><title>sub {label}</title><p>SYNTHETIC-{label} sub</p><a href=../index.html>回首頁</a><img src=../img/logo.png alt="">')
    open(out + '/sub/deep/leaf.html', 'w', encoding='utf-8').write(f'<!doctype html><meta charset=utf-8><title>leaf {label}</title><p>SYNTHETIC-{label} leaf</p><a href=../../index.html>回首頁</a><a href=../page.html>上一層</a>')
    png(out + '/img/logo.png', col)
    os.makedirs(out + '/v1', exist_ok=True)
    open(out + '/v1/index.html', 'w', encoding='utf-8').write(f'<!doctype html><meta charset=utf-8><title>v1 {label}</title><p>SYNTHETIC-{label} v1 home</p>')
    open(out + '/platform.html', 'w', encoding='utf-8').write('<!doctype html><meta charset=utf-8><meta http-equiv=refresh content="0; url=v1/index.html"><a href=v1/index.html>前往首頁</a>')
    with open(out + '/activities.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['活動ID', '活動名稱', '是否公開'])
        for i in (1, 2, 3): w.writerow(['TEST-%03d' % i, '合成活動%d' % i, '是'])
    if label == 'B': open(out + '/sub/new-in-b.html', 'w', encoding='utf-8').write('<!doctype html><meta charset=utf-8><p>SYNTHETIC-B new page</p>')
    if big_mb:
        rnd = random.Random(20261204); os.makedirs(out + '/assets', exist_ok=True); n = 0; tot = 0
        while tot < big_mb * 1000 * 1000:
            d = rnd.randbytes(120_000 + (n % 7) * 5000); open(out + '/assets/img-%04d.webp' % n, 'wb').write(d); tot += len(d); n += 1
    manifest(out)

def manifest(out):
    L = []
    for dp, dn, fn in os.walk(out):
        for f in fn:
            if f == 'PUBLISH_MANIFEST.sha256': continue
            p = os.path.join(dp, f); L.append((os.path.relpath(p, out).replace(os.sep, '/'), P.sha256_file(p)))
    L.sort(); open(out + '/PUBLISH_MANIFEST.sha256', 'w', encoding='utf-8', newline='\n').write(''.join('%s  %s\n' % (h, r) for r, h in L))

def control(zp, tag, approvals, out, append):
    os.makedirs(out, exist_ok=True); dst = out + '/public-approvals.csv'
    if not append or not os.path.exists(dst): open(dst, 'wb').write(open(approvals, 'rb').read())
    import zipfile
    z = zipfile.ZipFile(zp); man = z.read('PUBLISH_MANIFEST.sha256'); n = len(z.namelist())
    led = out + '/approved-releases.csv'; new = not os.path.exists(led)
    with open(led, 'a', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        if new: w.writerow(['tag', 'zip_name', 'zip_sha256', 'manifest_sha256', 'approvals_sha256', 'file_count', 'approved_by', 'approved_date', 'status'])
        w.writerow([tag, os.path.basename(zp), P.sha256_file(zp), hashlib.sha256(man).hexdigest(), P.sha256_file(dst), n, 'SYNTHETIC-TEST', '2026-12-04', 'approved'])

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='c', required=True)
    s = sp.add_parser('site'); s.add_argument('--label', required=True); s.add_argument('--out', required=True); s.add_argument('--big-mb', type=int, default=0)
    c = sp.add_parser('control'); c.add_argument('--zip', required=True); c.add_argument('--tag', required=True); c.add_argument('--approvals', required=True); c.add_argument('--out', required=True); c.add_argument('--append', action='store_true')
    x = ap.parse_args()
    if x.c == 'site': site(x.label, x.out, x.big_mb)
    else: control(x.zip, x.tag, x.approvals, x.out, x.append)

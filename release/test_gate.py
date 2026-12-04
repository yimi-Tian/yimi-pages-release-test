#!/usr/bin/env python3
"""合成測試專用「迷你安全閘門」（只用於 yimi-pages-release-test 的合成資料；不是正式閘門 release/gate.py）。
規則（對應正式閘門的同類檢查）：①未核准活動（G01 類）②禁止公開路徑／副檔名（G08/G10 類）③模擬私人資料標記 ④允許清單外檔案。"""
import argparse, csv, fnmatch, os, sys
ap = argparse.ArgumentParser(); ap.add_argument('--candidate', required=True); ap.add_argument('--approvals', required=True); ap.add_argument('--allowlist', default=None)
a = ap.parse_args(); bad = []
appr = {r['key']: r['status'] for r in csv.DictReader(open(a.approvals, encoding='utf-8-sig')) if r['kind'] == 'activity'}
allow = [l.strip() for l in open(a.allowlist, encoding='utf-8') if l.strip() and not l.startswith('#')] if a.allowlist else ['**']
FORBID = ('private/', 'admin/', 'internal/'); FORBID_EXT = ('.secret', '.env', '.docx', '.xlsx', '.bak')
for dp, _, fn in os.walk(a.candidate):
    for f in fn:
        rel = os.path.relpath(os.path.join(dp, f), a.candidate).replace(os.sep, '/')
        if rel.startswith(FORBID) or rel.lower().endswith(FORBID_EXT): bad.append('G08 禁止公開檔案：' + rel)
        if not any(fnmatch.fnmatch(rel, g) for g in allow) and rel != 'PUBLISH_MANIFEST.sha256': bad.append('G15 允許清單外：' + rel)
        if rel.endswith(('.html', '.csv', '.js', '.json', '.txt')):
            t = open(os.path.join(dp, f), encoding='utf-8', errors='ignore').read()
            if 'PRIVATE-DATA' in t: bad.append('G05 疑似私人資料標記：' + rel)
        if rel == 'activities.csv':
            for r in csv.DictReader(open(os.path.join(dp, f), encoding='utf-8-sig')):
                if appr.get(r['活動ID']) not in ('approved', 'existing-public'): bad.append('G01 未核准活動 %s（%s）' % (r['活動ID'], appr.get(r['活動ID'], '無核准紀錄')))
if bad: print('GATE FAIL：' + '；'.join(bad[:5])); sys.exit(1)
print('GATE PASS（合成閘門）')

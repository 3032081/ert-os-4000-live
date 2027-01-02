#!/usr/bin/env python3
"""Item 18: Single-command visual regression comparison across two git refs.
Usage:
  python3 tools/shots_compare/compare.py <ref_before> <ref_after> [--out <dir>] [--width 1366] [--height 768]

Creates temporary detached git worktrees for both refs (always cleaned up), captures core screens
completely offline at 1366x768, computes pixel difference percentages + highlighted diff PNGs using
Python stdlib only (zlib/struct — no Pillow needed), and generates an offline index.html comparison page.
"""
import argparse
import asyncio
import html
import json
import pathlib
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib
from playwright.async_api import async_playwright

MAP_STUB = r"""(()=>{const V={getContainer:()=>document.getElementById('map'),getCanvas:()=>document.createElement('canvas'),getElement:()=>document.createElement('div'),project:()=>({x:100,y:100}),unproject:()=>({lng:31,lat:31}),getZoom:()=>15,getPitch:()=>0,getBearing:()=>0,getLngLat:()=>({lng:31,lat:31}),getCenter:()=>({lng:31,lat:31}),getSource:()=>undefined,getLayer:()=>undefined};
class C{constructor(){return P}} const P=new Proxy({},{get:(t,k)=>k==='then'||typeof k==='symbol'?undefined:(V[k]||(()=>P))});window.maplibregl=new Proxy({},{get:()=>C});})();window.qrcode=()=>({addData(){},make(){},createSvgTag:()=>'',createImgTag:()=>''});"""

SHOTS = [
    ('splash', 'شاشة الفتح (Splash)', None),
    ('map_3d', 'الخريطة — 3D', "LOOK?.set?.('3d'); closeModal?.(true); setScreen?.('map');"),
    ('black_3d', 'المنحنيات — 3D', "LOOK?.set?.('3d'); closeModal?.(true); setScreen?.('black');"),
    ('ground_3d', 'الأرض الواقعية — 3D', "LOOK?.set?.('3d'); closeModal?.(true); setScreen?.('ground');"),
    ('map_2d', 'الخريطة — 2D', "LOOK?.set?.('2d'); closeModal?.(true); setScreen?.('map');"),
    ('settings_home', 'الإعدادات — الرئيسية', "LOOK?.set?.('3d'); if(window.S) S.settingsPage='home'; openModal?.('settings');"),
    ('grid', 'المربعات (Grid)', "LOOK?.set?.('3d'); openModal?.('grid');"),
    ('tomo', 'استوديو التصوير (Tomo)', "LOOK?.set?.('3d'); openModal?.('tomo');"),
]


def _paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    return b if pb <= pc else c


def decode_png_rgb(path: pathlib.Path):
    """Minimal pure-Python 8-bit non-interlaced RGB/RGBA PNG decoder (Playwright always writes 8-bit RGB/RGBA)."""
    data = path.read_bytes()
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError(f'Not a PNG: {path}')
    pos = 8
    w = h = bpp = ctype = 0
    idat = bytearray()
    while pos < len(data):
        ln = struct.unpack('>I', data[pos:pos + 4])[0]
        tag = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + ln]
        pos += 12 + ln
        if tag == b'IHDR':
            w, h, depth, ctype, comp, filt, interlace = struct.unpack('>IIBBBBB', chunk)
            if depth != 8 or interlace != 0 or ctype not in (2, 6):
                raise ValueError(f'Unsupported PNG format depth={depth} ctype={ctype} interlace={interlace}')
            bpp = 3 if ctype == 2 else 4
        elif tag == b'IDAT':
            idat.extend(chunk)
        elif tag == b'IEND':
            break
    raw = zlib.decompress(bytes(idat))
    stride = w * bpp
    out = bytearray(w * h * 3)
    prev = bytearray(stride)
    idx = 0
    for y in range(h):
        ftype = raw[idx]
        idx += 1
        row = bytearray(raw[idx:idx + stride])
        idx += stride
        if ftype == 1:
            for i in range(bpp, stride):
                row[i] = (row[i] + row[i - bpp]) & 0xFF
        elif ftype == 2:
            for i in range(stride):
                row[i] = (row[i] + prev[i]) & 0xFF
        elif ftype == 3:
            for i in range(stride):
                left = row[i - bpp] if i >= bpp else 0
                row[i] = (row[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif ftype == 4:
            for i in range(stride):
                left = row[i - bpp] if i >= bpp else 0
                up = prev[i]
                up_left = prev[i - bpp] if i >= bpp else 0
                row[i] = (row[i] + _paeth(left, up, up_left)) & 0xFF
        prev = row
        base = y * w * 3
        if bpp == 3:
            out[base:base + w * 3] = row
        else:
            for x in range(w):
                si = x * 4
                di = base + x * 3
                out[di] = row[si]
                out[di + 1] = row[si + 1]
                out[di + 2] = row[si + 2]
    return w, h, bytes(out)


def encode_png_rgb(path: pathlib.Path, w: int, h: int, rgb: bytes):
    def chunk(tag, payload):
        return struct.pack('>I', len(payload)) + tag + payload + struct.pack('>I', zlib.crc32(tag + payload) & 0xFFFFFFFF)
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw.extend(rgb[y * stride:(y + 1) * stride])
    ihdr = struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)
    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) + chunk(b'IDAT', zlib.compress(bytes(raw), 6)) + chunk(b'IEND', b'')
    path.write_bytes(png)


def diff_images(p_before: pathlib.Path, p_after: pathlib.Path, p_diff: pathlib.Path, threshold: int = 8):
    w1, h1, b1 = decode_png_rgb(p_before)
    w2, h2, b2 = decode_png_rgb(p_after)
    w, h = min(w1, w2), min(h1, h2)
    diff_rgb = bytearray(w * h * 3)
    changed = 0
    total = w * h
    for y in range(h):
        o1 = y * w1 * 3
        o2 = y * w2 * 3
        od = y * w * 3
        for x in range(w):
            i1, i2, id_ = o1 + x * 3, o2 + x * 3, od + x * 3
            dr = abs(b1[i1] - b2[i2])
            dg = abs(b1[i1 + 1] - b2[i2 + 1])
            db = abs(b1[i1 + 2] - b2[i2 + 2])
            if max(dr, dg, db) > threshold:
                changed += 1
                diff_rgb[id_] = 255
                diff_rgb[id_ + 1] = 48
                diff_rgb[id_ + 2] = 96
            else:
                gray = (b2[i2] + b2[i2 + 1] + b2[i2 + 2]) // 6
                diff_rgb[id_] = gray
                diff_rgb[id_ + 1] = gray
                diff_rgb[id_ + 2] = gray
    encode_png_rgb(p_diff, w, h, bytes(diff_rgb))
    return round((changed * 100.0) / max(1, total), 2), changed, total


def git_run(repo: pathlib.Path, *args):
    res = subprocess.run(['git', *args], cwd=str(repo), capture_output=True, text=True, check=True)
    return res.stdout.strip()


async def capture_worktree(browser, wt_dir: pathlib.Path, out_dir: pathlib.Path, suffix: str, width: int, height: int):
    idx_file = wt_dir / 'index.html'
    if not idx_file.exists():
        raise FileNotFoundError(f'index.html not found in worktree {wt_dir}')
    ctx = await browser.new_context(viewport={'width': width, 'height': height})
    page = await ctx.new_page()
    async def offline_route(r):
        u = r.request.url
        if 'maplibre-gl.js' in u:
            await r.fulfill(body=MAP_STUB, content_type='text/javascript')
        elif u.startswith(('file:', 'data:', 'blob:')):
            await r.continue_()
        else:
            await r.abort()
    await page.route('**/*', offline_route)
    await page.goto(idx_file.resolve().as_uri(), wait_until='domcontentloaded')
    await page.wait_for_function("() => typeof enterApp === 'function'", timeout=25000)
    await page.wait_for_timeout(400)

    # 1. Splash screenshot
    await page.screenshot(path=str(out_dir / f'splash_{suffix}.png'))

    # Enter app once for remaining screens
    await page.evaluate("""() => {
      enterApp('new_gps');
      if (window.S && S.readings && S.readings.length > 10) S.scanIdx = 10;
    }""")
    await page.wait_for_timeout(400)

    for key, _title, js in SHOTS[1:]:
        await page.evaluate(f"() => {{ try {{ {js} }} catch(_) {{}} }}")
        await page.wait_for_timeout(280)
        await page.screenshot(path=str(out_dir / f'{key}_{suffix}.png'))

    await ctx.close()


def render_html(out_dir: pathlib.Path, ref_a: str, sha_a: str, ref_b: str, sha_b: str, results: list):
    rows_html = []
    cards_html = []
    for r in results:
        rows_html.append(
            f"<tr><td>{html.escape(r['title'])}</td><td><code>{r['key']}</code></td>"
            f"<td><b>{r['diff_pct']:.2f}%</b></td><td>{r['changed']:,} / {r['total']:,}</td></tr>"
        )
        cards_html.append(f"""
        <section class="shot" id="shot-{r['key']}">
          <div class="shot-h">
            <h2>{html.escape(r['title'])} <code>({r['key']})</code></h2>
            <span class="badge">نسبة الفرق: {r['diff_pct']:.2f}%</span>
          </div>
          <div class="grid3">
            <figure><figcaption>قبل — {html.escape(ref_a)} ({sha_a})</figcaption><img src="{r['before']}" loading="lazy"></figure>
            <figure><figcaption>بعد — {html.escape(ref_b)} ({sha_b})</figcaption><img src="{r['after']}" loading="lazy"></figure>
            <figure><figcaption>خريطة الفرق (Diff)</figcaption><img src="{r['diff']}" loading="lazy"></figure>
          </div>
        </section>""")

    doc = f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<title>مقارنة صور الشاشات: {html.escape(ref_a)} مقابل {html.escape(ref_b)}</title>
<style>
  :root {{ color-scheme: dark; }}
  body {{ margin: 0; font-family: system-ui, -apple-system, "Segoe UI", sans-serif; background: #0a101b; color: #eef3fb; padding: 20px; }}
  h1 {{ margin: 0 0 8px; font-size: 1.3rem; }}
  .meta {{ color: #9fb2cc; font-size: 0.92rem; margin-bottom: 16px; }}
  table {{ width: 100%; border-collapse: collapse; margin-bottom: 24px; background: #111927; border: 1px solid #26354d; }}
  th, td {{ padding: 9px 12px; border-bottom: 1px solid #223047; text-align: right; }}
  th {{ background: #172235; color: #fde047; }}
  .shot {{ background: #111927; border: 1px solid #26354d; border-radius: 12px; padding: 14px; margin-bottom: 18px; }}
  .shot-h {{ display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; margin-bottom: 10px; }}
  .shot-h h2 {{ margin: 0; font-size: 1.05rem; }}
  .badge {{ background: #1e293b; border: 1px solid #38bdf8; color: #7dd3fc; border-radius: 8px; padding: 4px 10px; font-weight: 700; font-size: 0.88rem; }}
  .grid3 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 12px; }}
  figure {{ margin: 0; background: #070b12; border: 1px solid #24334b; border-radius: 8px; overflow: hidden; }}
  figcaption {{ padding: 6px 10px; font-size: 0.84rem; color: #cbd5e1; border-bottom: 1px solid #1e2a3f; }}
  img {{ width: 100%; height: auto; display: block; }}
</style>
</head>
<body>
  <h1>مقارنة بصرية بين فرعين — ERT OS 4000</h1>
  <div class="meta">قبل: <code>{html.escape(ref_a)}</code> (<code>{sha_a}</code>) ← بعد: <code>{html.escape(ref_b)}</code> (<code>{sha_b}</code>)</div>
  <table>
    <thead><tr><th>الشاشة</th><th>المعرّف</th><th>نسبة الفرق</th><th>البكسلات المتغيرة</th></tr></thead>
    <tbody>{''.join(rows_html)}</tbody>
  </table>
  {''.join(cards_html)}
</body>
</html>"""
    (out_dir / 'index.html').write_text(doc, encoding='utf-8')


async def run_compare(repo: pathlib.Path, ref_a: str, ref_b: str, out_dir: pathlib.Path, width: int, height: int):
    sha_a = git_run(repo, 'rev-parse', '--short', ref_a)
    sha_b = git_run(repo, 'rev-parse', '--short', ref_b)
    out_dir.mkdir(parents=True, exist_ok=True)

    tmp_root = pathlib.Path(tempfile.mkdtemp(prefix='ert-shots-cmp-'))
    wt_a = tmp_root / 'before'
    wt_b = tmp_root / 'after'
    try:
        git_run(repo, 'worktree', 'add', '--detach', str(wt_a), sha_a)
        git_run(repo, 'worktree', 'add', '--detach', str(wt_b), sha_b)

        async with async_playwright() as p:
            browser = await p.chromium.launch()
            await capture_worktree(browser, wt_a, out_dir, 'before', width, height)
            await capture_worktree(browser, wt_b, out_dir, 'after', width, height)
            await browser.close()

        results = []
        for key, title, _ in SHOTS:
            pb = out_dir / f'{key}_before.png'
            pa = out_dir / f'{key}_after.png'
            pd = out_dir / f'{key}_diff.png'
            pct, chg, tot = diff_images(pb, pa, pd)
            results.append({
                'key': key, 'title': title, 'diff_pct': pct, 'changed': chg, 'total': tot,
                'before': pb.name, 'after': pa.name, 'diff': pd.name
            })
        render_html(out_dir, ref_a, sha_a, ref_b, sha_b, results)
        (out_dir / 'summary.json').write_text(
            json.dumps({'before': {'ref': ref_a, 'sha': sha_a}, 'after': {'ref': ref_b, 'sha': sha_b}, 'shots': results}, ensure_ascii=False, indent=2),
            encoding='utf-8'
        )
        print(f'Comparison ready: {out_dir / "index.html"}')
        for r in results:
            print(f'  {r["key"]:14s} | diff={r["diff_pct"]:6.2f}% ({r["changed"]:,}/{r["total"]:,})')
    finally:
        for wt in (wt_a, wt_b):
            if wt.exists():
                subprocess.run(['git', 'worktree', 'remove', '--force', str(wt)], cwd=str(repo), capture_output=True)
        shutil.rmtree(tmp_root, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description='Compare core ERT OS 4000 screens between two git refs.')
    ap.add_argument('ref_before', help='Base git ref (e.g. origin/main)')
    ap.add_argument('ref_after', help='Target git ref (e.g. origin/claude/ci-map-lift)')
    ap.add_argument('--out', default='/tmp/ert-shots-compare', help='Output directory for PNGs and index.html')
    ap.add_argument('--width', type=int, default=1366)
    ap.add_argument('--height', type=int, default=768)
    args = ap.parse_args()
    repo = pathlib.Path(git_run(pathlib.Path.cwd(), 'rev-parse', '--show-toplevel'))
    asyncio.run(run_compare(repo, args.ref_before, args.ref_after, pathlib.Path(args.out), args.width, args.height))


if __name__ == '__main__':
    main()

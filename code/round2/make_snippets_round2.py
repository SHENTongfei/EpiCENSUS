# -*- coding: utf-8 -*-
"""生成第二轮绿色正文摘录截图（整栏宽、完整段落、保留绿色高亮）。"""
import pymupdf, os
from PIL import Image, ImageDraw, ImageFont

BASE = r'C:/Users/TS/WorkBuddy/2026-12-09-01-31-23'
PDF = BASE + '/_frontier_extract/main_two_colour2.pdf'
OUT = BASE + '/_snippets/round2'
os.makedirs(OUT, exist_ok=True)
doc = pymupdf.open(PDF)
GREEN = (46, 125, 50)

f_t = ImageFont.truetype(r'C:/Windows/Fonts/timesbd.ttf', 24)
f_s = ImageFont.truetype(r'C:/Windows/Fonts/times.ttf', 16)
f_n = ImageFont.truetype(r'C:/Windows/Fonts/times.ttf', 13)

SPEC = {
 'R2_A1_EF':      ('Comment A1: EF@10 endpoint and ceiling (green = this round)', 'positive rate of 10.1'),
 'R2_A2_DeLong':  ('Comment A2(a,b): DeLong p values and calibration sweep', 'DeLong tests applied to the per-sample'),
 'R2_A2_Single':  ('Comment A2(d): strongest single tower vs all six', 'strongest single tower reached 0.8711'),
 'R2_A2_HGB':     ('Comment A2(e): margin over the HGB baseline with 95% CI', 're-training of the same HGB-emb'),
 'R2_A3_Disco':   ('Comment A3: DiscoTope-3.0 described as structure-based', 'structure-based predictor that takes solved'),
}

def locate(anchor):
    for pi, p in enumerate(doc):
        rows = []
        for b in p.get_text('dict')['blocks']:
            for l in b.get('lines', []):
                txt = ''.join(s['text'] for s in l['spans']).strip()
                rows.append({'bbox': pymupdf.Rect(l['bbox']), 'text': txt})
        rows.sort(key=lambda r: (round(r['bbox'].y0, 1), r['bbox'].x0))
        for idx, r in enumerate(rows):
            if anchor.lower() in r['text'].lower():
                return pi, idx, rows
    return None, None, None

def para_clip(pi, idx, rows):
    # 向上/下扩到同段（行距<16）
    start = idx
    while start > 0 and (rows[start]['bbox'].y0 - rows[start-1]['bbox'].y0) <= 16:
        start -= 1
    end = idx
    while end < len(rows)-1 and (rows[end+1]['bbox'].y0 - rows[end]['bbox'].y0) <= 16:
        end += 1
    top = min(rows[k]['bbox'].y0 for k in range(start, end+1))
    bot = max(rows[k]['bbox'].y1 for k in range(start, end+1))
    page = doc[pi]
    return pymupdf.Rect(44, max(26, top-8), page.rect.width-28, min(page.rect.height-30, bot+8)), top, bot

for cid, (title, anchor) in SPEC.items():
    pi, idx, rows = locate(anchor)
    if idx is None:
        print(cid, 'NOT FOUND:', anchor); continue
    clip, top, bot = para_clip(pi, idx, rows)
    pix = doc[pi].get_pixmap(dpi=200, clip=clip, alpha=False)
    raw = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)

    W = 1400; PAD = 40; HEAD = 86; FOOT = 56; iw = W - 2*PAD
    raw = raw.resize((iw, int(raw.height*iw/raw.width)), Image.Resampling.LANCZOS)
    H = HEAD + raw.height + 46 + FOOT
    im = Image.new('RGB', (W, H), '#fff'); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W-1, H-1], outline='#D8DEE6', width=2)
    d.rectangle([0, 0, W, 10], fill='#2E7D32')
    d.rectangle([PAD, 28, PAD+6, 70], fill='#2E7D32')
    d.text((PAD+22, 30), title, font=f_t, fill='#1A1A1A')
    y = HEAD
    d.rectangle([PAD-10, y-6, W-PAD+10, y+raw.height+6], fill='#F7F8FA', outline='#DDE2E8', width=1)
    im.paste(raw, (PAD, y))
    fy = y + raw.height + 26
    d.text((PAD, fy), f'Full paragraph (this round), p. {pi+1}', font=f_s, fill='#4A5560')
    lg = 'Green = second-round change'
    d.text((W-PAD-d.textlength(lg, font=f_n), fy+3), lg, font=f_n, fill='#2E7D32')
    path = os.path.join(OUT, cid + '.png')
    im.save(path, 'PNG', optimize=True)
    print(cid, 'p', pi+1, '->', path)

# -*- coding: utf-8 -*-
"""把第二轮绿色截图插入对应 Response 之后。"""
p = r'C:/Users/TS/WorkBuddy/2026-12-09-01-31-23/response_letter_round2_draft_EN.md'
s = open(p, encoding='utf-8').read()

def after_response(marker, inserts):
    """在包含 marker 的 Response 行后插入图片块。"""
    global s
    idx = s.find(marker)
    assert idx > 0, 'marker not found: ' + marker[:40]
    # 找该行的行尾
    nl = s.find('\n', idx)
    block = '\n\n' + '\n\n'.join(inserts)
    s = s[:nl] + block + s[nl:]

after_response('We are grateful to the reviewer for this helpful suggestion', [
    '![Revised text for Comment A1: EF@10 endpoint and ceiling](_snippets/round2/R2_A1_EF.png)',
    '<sub>Excerpt from the revised manuscript (green denotes changes made in this second revision round).</sub>',
])

after_response("We appreciate the reviewer's careful reading here", [
    '![Revised text for Comment A2(a,b): DeLong p values and calibration-ratio sweep](_snippets/round2/R2_A2_DeLong.png)',
    '![Revised text for Comment A2(d): single tower versus all six](_snippets/round2/R2_A2_Single.png)',
    '![Revised text for Comment A2(e): margin over the HGB baseline with 95% CI](_snippets/round2/R2_A2_HGB.png)',
    '<sub>Excerpt from the revised manuscript (green denotes changes made in this second revision round).</sub>',
])

after_response('It is helpful that the reviewer raised this point', [
    '![Revised text for Comment A3: DiscoTope-3.0 as a structure-based tool](_snippets/round2/R2_A3_Disco.png)',
    '<sub>Excerpt from the revised manuscript (green denotes changes made in this second revision round).</sub>',
])

open(p, 'w', encoding='utf-8').write(s)
import re
print('images inserted:', len(re.findall(r'!\[[^\]]*\]\(_snippets/round2', s)))

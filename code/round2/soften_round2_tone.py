# -*- coding: utf-8 -*-
"""第二轮信语气软化（按实际原文整段替换）。"""
p = r'C:/Users/TS/WorkBuddy/2026-12-09-01-31-23/response_letter_round2_draft_EN.md'
lines = open(p, encoding='utf-8').read().split('\n')

# 定位三条 Response 行（以 **Response.** 开头，且位于 A1/A2/A3 之后）
new_a1 = """**Response.** We thank the reviewer for this helpful suggestion, which we have adopted. To make the comparison fully transparent, we now state the endpoint and its positive rate explicitly for each cohort: EF is computed against the top-decile (Q90) reactivity endpoint, whose positive rate is 10.1% for VRC2 and 12.8% for MyImm, giving theoretical ceilings of 9.93 and 7.80 respectively. Expressed against these ceilings, EF@10 of 4.78 (VRC2) and 3.76 (MyImm) reach 48.1% and 48.2% of the respective maxima. Because these two fractions are essentially identical, the cross-cohort comparison is consistent and does not imply a rank reversal. As recommended, we now report each cohort's endpoint positive rate alongside EF@10 and add a ceiling-relative column, EF@10 divided by its ceiling, which equals Precision@10, in both the main table and the Supplementary table, so that enrichment can be read on a common scale. (Table 2, p. 7; Supplementary Table S3)"""

new_a3 = """**Response.** We thank the reviewer for this clarification, which helps us describe these tools more accurately. DiscoTope-3.0 is a structure-based predictor: it takes solved or AlphaFold-modelled structures as input and uses ESM-IF1 inverse-folding representations to predict both linear and conformational B-cell epitopes. We have accordingly revised the manuscript sentence and the corresponding wording in our previous response, so that the paragraph now presents DiscoTope-3.0 as a structural approach and separates structural from sequence-based methods explicitly before comparing EpiCENSUS with them. This distinction matters for the comparison, because a structure-based tool and our sequence-only encoders differ in input modality rather than in predictor quality, and the paragraph now makes this clear. We have also reviewed the other method descriptions in that paragraph with the same care. (Introduction, p. 2)"""

# A1 是第一个 Response（在 A1 标题后）
idx_resp = [i for i, l in enumerate(lines) if l.startswith('**Response.**')]
assert len(idx_resp) >= 3, 'expected 3 responses, got %d' % len(idx_resp)

# 逆序替换，避免索引移动
lines[idx_resp[2]] = new_a3
lines[idx_resp[0]] = new_a1

# 软化 A2 开头
i2 = idx_resp[1]
if lines[i2].startswith('**Response.** We thank the reviewer for this careful accounting'):
    lines[i2] = lines[i2].replace(
        'We thank the reviewer for this careful accounting; each outcome is now stated explicitly.',
        'We thank the reviewer for pointing this out; each outcome is now stated explicitly so that no analysis is left without its result.')

s = '\n'.join(lines).replace('#1E7B34', '#2E7D32')
open(p, 'w', encoding='utf-8').write(s)
print('A1/A2/A3 softened; green unified to 2E7D32')
import re
print('accusatory phrases left:', len(re.findall(r'entirely right|do not correspond|transposed|is neither|cited in the comment', s)))

# -*- coding: utf-8 -*-
"""第二轮回复信 -> PDF。绿色主题（本轮修改），说明页独立，Comment 用绿色横条。"""
import re, os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image,
                                HRFlowable, PageBreak, Table, TableStyle)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

BASE = r'C:/Users/TS/WorkBuddy/2026-12-09-01-31-23'
SRC = BASE + '/response_letter_round2_draft_EN.md'
OUT = BASE + '/response_letter_round2.pdf'

GREEN = colors.HexColor('#2E7D32')

pdfmetrics.registerFont(TTFont('TNR', r'C:/Windows/Fonts/times.ttf'))
pdfmetrics.registerFont(TTFont('TNRB', r'C:/Windows/Fonts/timesbd.ttf'))
pdfmetrics.registerFont(TTFont('TNRI', r'C:/Windows/Fonts/timesi.ttf'))

ss = getSampleStyleSheet()
st_title = ParagraphStyle('t', parent=ss['Title'], fontName='TNRB', fontSize=17, leading=21, alignment=TA_CENTER, spaceAfter=10, textColor=GREEN)
st_meta = ParagraphStyle('meta', parent=ss['BodyText'], fontName='TNR', fontSize=9.3, leading=12.5, spaceAfter=3)
st_h2 = ParagraphStyle('h2', parent=ss['Heading2'], fontName='TNRB', fontSize=15, leading=18, textColor=colors.white)
st_h3 = ParagraphStyle('h3', parent=ss['Heading3'], fontName='TNRB', fontSize=12, leading=15, textColor=colors.white)
st_body = ParagraphStyle('b', parent=ss['BodyText'], fontName='TNR', fontSize=9.3, leading=12.6, alignment=TA_LEFT, spaceAfter=5)
st_resp = ParagraphStyle('resp', parent=st_body, fontSize=9.3, leading=12.6, leftIndent=6, spaceAfter=6)
st_quote = ParagraphStyle('q', parent=st_body, fontName='TNRI', fontSize=8.8, leading=11.5, leftIndent=12, rightIndent=10, textColor=colors.HexColor('#333333'))
st_note = ParagraphStyle('n', parent=st_body, fontName='TNRI', fontSize=7.6, leading=9.5, textColor=colors.HexColor('#777777'))

def inline(text):
    text = re.sub(r'<span style="color:#([0-9A-Fa-f]{6})">(.*?)</span>',
                  lambda m: '@@F@@' + m.group(1) + '@@' + m.group(2) + '@@EF@@', text, flags=re.S)
    text = text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    text = re.sub(r'@@F@@([0-9A-Fa-f]{6})@@', lambda m: '<font color="#' + m.group(1) + '">', text)
    text = text.replace('@@EF@@', '</font>')
    text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
    text = re.sub(r'`([^`]+)`', r'<font face="Courier" size="8">\1</font>', text)
    text = re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)', r'<i>\1</i>', text)
    return text

def banner(text, style, bg):
    t = Table([[Paragraph(text, style)]], colWidths=[A4[0]-3.4*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,-1),bg),
        ('LEFTPADDING',(0,0),(-1,-1),10),('RIGHTPADDING',(0,0),(-1,-1),8),
        ('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),
    ]))
    return t

def response_block(md):
    lab = Paragraph('<b>RESPONSE</b>', ParagraphStyle('rl', fontName='TNRB', fontSize=8.5, leading=10, textColor=GREEN))
    body = Paragraph(inline(md), st_resp)
    inner = Table([[lab],[body]], colWidths=[A4[0]-3.8*cm])
    inner.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(0,0),colors.HexColor('#EAF4EC')),
        ('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),6),
        ('TOPPADDING',(0,0),(0,0),4),('BOTTOMPADDING',(0,0),(0,0),2),
        ('TOPPADDING',(0,1),(-1,-1),4),('BOTTOMPADDING',(0,1),(-1,-1),2),
        ('LINEBEFORE',(0,0),(-1,-1),3,GREEN),
        ('BOX',(0,0),(-1,-1),0.4,colors.HexColor('#D8DEE6')),
    ]))
    return inner

lines = open(SRC, encoding='utf-8').read().split('\n')
doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=1.7*cm, rightMargin=1.7*cm,
                        topMargin=1.5*cm, bottomMargin=1.5*cm,
                        title='Response to Reviewers (Second Revision) - EpiCENSUS (ID 2009787)',
                        author='Tongfei Shen et al.')
story = []
intro_end = next((i for i,l in enumerate(lines) if l.startswith('## Reviewer')), len(lines))

for i, ln in enumerate(lines):
    ln = ln.rstrip()
    if ln.startswith('## '):
        story.append(PageBreak())
        story.append(banner(inline(ln[3:]), st_h2, GREEN))
        story.append(Spacer(1, 8))
        continue
    if ln.startswith('# '):
        story.append(Paragraph(inline(ln[2:]), st_title)); continue
    if ln.startswith('### '):
        story.append(Spacer(1, 18))
        story.append(banner(inline(ln[4:]), st_h3, GREEN))
        story.append(Spacer(1, 9))
        continue
    if ln.strip() == '---':
        if i < intro_end:
            story.append(HRFlowable(width='100%', thickness=0.5, color=colors.HexColor('#CCCCCC'), spaceBefore=3, spaceAfter=3))
        else:
            story.append(Spacer(1, 14))
        continue
    if ln.startswith('> *') and ln.endswith('*'):
        story.append(Paragraph(inline(ln[2:]), st_quote)); continue
    if ln.startswith('!['):
        m = re.match(r'!\[([^]]*)\]\(([^)]+)\)', ln)
        if m:
            path = os.path.join(BASE, m.group(2))
            if os.path.exists(path):
                from PIL import Image as PILImage
                w, h = PILImage.open(path).size
                scale = min((A4[0]-3.4*cm)/w, 1.0)
                story.append(Image(path, width=w*scale, height=h*scale))
                story.append(Spacer(1, 3))
        continue
    if ln.startswith('<sub>'):
        cleaned = ln.replace('<sub>','').replace('</sub>','').replace('</span>','').replace('<span>','')
        story.append(Paragraph(inline(cleaned), st_note)); continue
    if ln.startswith('**Response.**'):
        story.append(response_block(ln[len('**Response.**'):].strip()))
        continue
    if ln.strip():
        story.append(Paragraph(inline(ln), st_body if i >= intro_end else st_meta))

doc.build(story)
print('Round-2 PDF written:', OUT, os.path.getsize(OUT), 'bytes')

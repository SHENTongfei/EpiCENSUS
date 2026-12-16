# -*- coding: utf-8 -*-
"""第二轮：第一轮三色转黑（已通过，改动属正文），新增绿色标记本轮修改。"""
p = r'C:/Users/TS/WorkBuddy/2026-12-09-01-31-23/_frontier_extract/main_two_colour2.tex'
s = open(p, encoding='utf-8').read()

old_defs = r"""\definecolor{revblue}{HTML}{1F4E9C}
\newcommand{\rev}[1]{\textcolor{revblue}{#1}}
\definecolor{revred}{HTML}{CC1414}
\definecolor{revpurple}{HTML}{7B2CBF}
\newcommand{\redmark}[1]{\textcolor{revred}{#1}}
\newcommand{\purple}[1]{\textcolor{revpurple}{#1}}"""

new_defs = r"""% Round 1 colours retired: round-1 revisions are accepted and now part of the text (black).
\definecolor{revblue}{HTML}{000000}
\newcommand{\rev}[1]{\textcolor{revblue}{#1}}
\definecolor{revred}{HTML}{000000}
\definecolor{revpurple}{HTML}{000000}
\newcommand{\redmark}[1]{\textcolor{revred}{#1}}
\newcommand{\purple}[1]{\textcolor{revpurple}{#1}}
% Round 2 colour: green marks changes made in this second revision round.
\definecolor{revgreen}{HTML}{2E7D32}
\newcommand{\greenmark}[1]{\textcolor{revgreen}{#1}}"""

assert old_defs in s, 'colour definitions not found'
s = s.replace(old_defs, new_defs)

# DiscoTope 句：revblue -> revgreen（本轮修改）
old_sent = r'\textcolor{revblue}{Recent methods extend this molecular scope through either structural or sequence representations:'
new_sent = r'\textcolor{revgreen}{Recent methods extend this molecular scope through either structural or sequence representations:'
assert old_sent in s, 'DiscoTope sentence not found'
s = s.replace(old_sent, new_sent)

open(p, 'w', encoding='utf-8').write(s)
print('round-1 colours -> black; revgreen added; DiscoTope -> green')
print('revgreen count:', s.count('textcolor{revgreen}'))

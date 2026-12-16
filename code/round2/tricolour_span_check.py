"""Audit tri-colour spans in the compiled manuscript PDF (no source edits)."""
import collections
import pymupdf

PDF = r"c:\Users\TS\WorkBuddy\2026-12-09-01-31-23\_frontier_extract\main_two_colour2.pdf"
TARGET = {0x1F4E9C: "revblue(#1F4E9C)", 0xCC1414: "revred(#CC1414)", 0x7B2CBF: "revpurple(#7B2CBF)"}

counts = collections.Counter()
pages_of = collections.defaultdict(set)
samples = collections.defaultdict(list)
all_colours = collections.Counter()

doc = pymupdf.open(PDF)
for pno, page in enumerate(doc, start=1):
    data = page.get_text("dict")
    for block in data.get("blocks", []):
        for line in block.get("lines", []):
            for span in line.get("spans", []):
                c = int(span["color"]) & 0xFFFFFF
                all_colours[c] += 1
                if c in TARGET:
                    name = TARGET[c]
                    counts[name] += 1
                    pages_of[name].add(pno)
                    if len(samples[name]) < 8:
                        samples[name].append((pno, span["text"].strip()[:90]))

print("PDF pages:", doc.page_count)
for name in TARGET.values():
    print(f"\n=== {name} : spans={counts[name]} pages={sorted(pages_of[name])}")
    for pno, txt in samples[name]:
        print(f"   p{pno}: {txt}")
print("\nTop 12 span colours overall (hex -> count):")
for c, n in all_colours.most_common(12):
    print(f"   #{c:06X} -> {n}")

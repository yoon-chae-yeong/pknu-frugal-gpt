import re
from pathlib import Path
h = Path("FrugalGPT_발표자료.html").read_text(encoding="utf-8")
for sid in ["slide-3", "slide-15"]:
    m = re.search(rf'<section id="{sid}".*?</section>', h, re.DOTALL).group(0)
    m = re.sub(r'<img[^>]+>', "<img/>", m)
    m = re.sub(r"<template.*", "", m, flags=re.DOTALL)
    body = re.search(r'<div class="body">(.*)</div><div class="take">(.*?)</div>', m, re.DOTALL)
    if body:
        print(sid, "take:", body.group(2)[:100])
        print(body.group(1)[:1200])
        print("---")
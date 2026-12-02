#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Validate translated item files before building the site."""
from __future__ import annotations

import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ITEMS = ROOT / "items"
TICK = chr(96)
FENCE = TICK * 3


def main():
    rows = list(csv.DictReader((ROOT / "data" / "items.tsv").open(encoding="utf-8"), delimiter="\t"))
    errors = []
    warns = []
    total = 0
    for r in rows:
        n = int(r["num"])
        path = ITEMS / ("%s-%02d.md" % (r["book"], n))
        label = "%s-%02d" % (r["book"], n)
        if not path.exists():
            errors.append("%s 缺失" % label)
            continue
        text = path.read_text(encoding="utf-8")
        cjk = len(re.findall(r"[\u4e00-\u9fff]", text))
        total += cjk
        first = text.splitlines()[0].strip() if text.splitlines() else ""
        if not re.match(r"^# 条款 %d[　 ]" % n, first):
            errors.append("%s 标题格式：%r" % (label, first[:60]))
        if text.count(FENCE) % 2:
            errors.append("%s 代码围栏不成对（%d）" % (label, text.count(FENCE)))
        if "{#" in text:
            errors.append("%s 含手写锚点" % label)
        if "要点回顾" not in text:
            warns.append("%s 缺要点回顾" % label)
        if cjk < 300:
            warns.append("%s 仅 %d 个中文字" % (label, cjk))
        # lines that look like untranslated prose
        bad = []
        in_code = False
        for ln in text.splitlines():
            s = ln.strip()
            if s.startswith(FENCE):
                in_code = not in_code
                continue
            if in_code or not s or s.startswith(("#", ">", "!", "|", "-", "*", "<")):
                continue
            if not re.search(r"[\u4e00-\u9fff]", s) and len(re.findall(r"[A-Za-z]{3,}", s)) >= 10:
                bad.append(s[:80])
        if len(bad) >= 3:
            warns.append("%s 可能有未译段落（%d 行），例：%s" % (label, len(bad), bad[0]))
    print("条目：%d，译文合计：%d 个中文字（%.1f 万）" % (len(rows), total, total / 10000))
    if errors:
        print("\n错误 %d 条：" % len(errors))
        for e in errors:
            print("  -", e)
    if warns:
        print("\n提醒 %d 条：" % len(warns))
        for w in warns:
            print("  -", w)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())

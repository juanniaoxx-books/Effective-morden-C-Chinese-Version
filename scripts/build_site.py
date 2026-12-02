#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the two-volume Effective C++ site.

Sources:
  items/<book>-<nn>.md        translated item pages
  items/<book>-ch<nn>.md      translated chapter introductions (optional)
  data/items.tsv              item registry
  data/glossary.tsv           shared glossary
  book.yml                    volumes and chapter titles

Generated:
  docs/chapters/*.md, docs/contents.md, docs/glossary.md,
  docs/index.md regions, and nav in mkdocs.yml.
"""
from __future__ import annotations

import csv
import html
import json
import re
import shutil
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
OUT = DOCS / "chapters"
ITEMS = ROOT / "items"
TICK = chr(96)
FENCE = TICK * 3
TABLE_RE = re.compile(r"^[ \t]*\|?[\s:|-]*-{3,}[\s:|-]*$")
H_RE = re.compile(r"^(#{1,6})[ \t]+(.+?)[ \t]*#*[ \t]*$")
ID_RE = re.compile(r"[ \t]*\{#([^}]+)\}[ \t]*$")
FIG_RE = re.compile(r"^(?P<indent>[ ]{0,8})!\[(?P<alt>[^\]]*)\]\((?P<src>[^)\s]+)(?:\s+\"[^\"]*\")?\)[ \t]*$")
CAP_RE = re.compile(r"^(?P<indent>[ ]{0,8})\*(?P<cap>.+?)\*[ \t]*$")


def vol_no(vol):
    return vol.get("no") or vol.get(False) or "卷"


def cjk_count(text):
    return len(re.findall(r"[\u4e00-\u9fff]", text))


def fmt_words(n):
    return "约 %.1f 万字" % (n / 10000) if n >= 10000 else "约 %d 字" % n


def load_config():
    return yaml.safe_load((ROOT / "book.yml").read_text(encoding="utf-8"))


def load_items():
    rows = []
    with (ROOT / "data" / "items.tsv").open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            row["num"] = int(row["num"])
            row["chapter"] = int(row["chapter"])
            rows.append(row)
    return rows


def item_slug(it):
    return "%s-%02d" % (it["book"], it["num"])


def chapter_slug(book, num):
    return "%s-ch%02d" % (book, num)


def volume_of(cfg, book):
    for v in cfg["volumes"]:
        if v["id"] == book:
            return v
    return None


def chapter_of(cfg, book, num):
    for c in cfg["chapters"]:
        if c["book"] == book and int(c["num"]) == int(num):
            return c
    return None


def unique_anchor(used, base):
    if base not in used:
        used[base] = 1
        return base
    used[base] += 1
    return "%s-%d" % (base, used[base])


def strip_h1(text):
    lines = text.splitlines()
    if lines and lines[0].startswith("# "):
        lines = lines[1:]
        while lines and not lines[0].strip():
            lines.pop(0)
    return "\n".join(lines).strip()


def transform_markdown(body, item, prefix):
    lines = body.splitlines()
    out = []
    used = {}
    in_fence = False
    sec = 0
    for line in lines:
        stripped = line.strip()
        if stripped.startswith(FENCE) or stripped.startswith("~~~"):
            in_fence = not in_fence
            out.append(line)
            continue
        if not in_fence:
            m = H_RE.match(line)
            if m:
                level = len(m.group(1))
                text = m.group(2).strip()
                text = ID_RE.sub("", text).strip()
                if level == 1:
                    continue
                if level in (2, 3):
                    sec += 1
                    anchor = unique_anchor(used, "s%d" % sec)
                    out.append("%s %s {#%s}" % ("#" * level, text, anchor))
                    continue
            fm = FIG_RE.match(line)
            if fm:
                raw = fm.group("src")
                src_path = raw if raw.startswith(("http://", "https://", "/")) else "../../" + raw
                cap = None
                out.append('<figure class="book-figure"><img class="zoomable" src="%s" alt="%s" loading="lazy"></figure>'
                           % (src_path, html.escape(fm.group("alt"), quote=True)))
                continue
        out.append(line)
    return "\n".join(out).strip()


def meta_html(item, vol, ch, stats):
    return (
        '<div class="chap-en">%s《%s》 · 第 %d 章 %s · Item %d</div>\n'
        '<div class="chap-meta"><span>%s</span><span>阅读约 %d 分钟</span>'
        '<span>%d 个代码块</span></div>'
        % (vol_no(vol), html.escape(vol["zh"]), ch["num"], html.escape(ch["zh"]),
           item["num"], fmt_words(stats["cjk"]), max(1, round(stats["cjk"] / 430)), stats["code"])
    )


def item_html(it, vol, ch, src_text):
    stats = {
        "cjk": cjk_count(src_text),
        "code": src_text.count(FENCE) // 2,
        "tables": sum(1 for ln in src_text.splitlines() if "|" in ln and TABLE_RE.match(ln)),
    }
    body = strip_h1(src_text)
    body = transform_markdown(body, it, item_slug(it))
    title = "# 条款 %d　%s {#%s}" % (it["num"], it["zh"], item_slug(it))
    return title + "\n\n" + meta_html(it, vol, ch, stats) + "\n\n" + body + "\n", stats


def chapter_page(cfg, ch, items):
    vol = volume_of(cfg, ch["book"])
    intro_path = ITEMS / ("%s.md" % chapter_slug(ch["book"], ch["num"]))
    intro = ""
    if intro_path.exists():
        intro = strip_h1(intro_path.read_text(encoding="utf-8"))
        intro = transform_markdown(intro, {"book": ch["book"], "num": ch["num"]}, chapter_slug(ch["book"], ch["num"]))
    links = []
    for it in items:
        links.append(
            '<a class="item-link" href="../%s/">'
            '<span class="item-no">%02d</span>'
            '<span class="item-title">%s</span>'
            '<span class="item-en">%s</span></a>'
            % (item_slug(it), it["num"], html.escape(it["zh"]), html.escape(it["en"]))
        )
    total = cjk_count(intro) if intro else 0
    out = [
        "# 第 %d 章　%s {#%s}" % (ch["num"], ch["zh"], chapter_slug(ch["book"], ch["num"])),
        "",
        '<div class="chap-en">%s《%s》 · Chapter %d · %s</div>'
        % (vol_no(vol), html.escape(vol["zh"]), ch["num"], html.escape(ch["en"])),
        "",
        '<div class="chap-meta"><span>%d 个条款</span><span>%s</span></div>'
        % (len(items), fmt_words(total) if total else "章导语"),
        "",
    ]
    if intro:
        out.append(intro)
        out.append("")
    else:
        out.append("本章包含以下 %d 个条款。" % len(items))
        out.append("")
    out.append('<div class="item-list">')
    out.extend(links)
    out.append("</div>")
    return "\n".join(out) + "\n"


def build_contents(cfg, items, chapter_stats):
    out = [
        "---",
        "title: 完整目录",
        "hide:",
        "  - toc",
        "---",
        "",
        "# 完整目录",
        "",
        '<p class="page-lead">两卷共 97 个条款。按卷、章排列；点击条款进入正文，点击小节跳到对应位置。</p>',
        "",
    ]
    for vol in cfg["volumes"]:
        vitems = [i for i in items if i["book"] == vol["id"]]
        out.append('<div class="toc-vol">')
        out.append('<h2 id="vol-%s">%s　%s</h2>' % (vol["id"], vol_no(vol), html.escape(vol["zh"])))
        out.append('<p class="toc-vol-en">%s · %s · %d 个条款</p>'
                   % (html.escape(vol["en"]), html.escape(vol["edition"]), len(vitems)))
        for ch in cfg["chapters"]:
            if ch["book"] != vol["id"]:
                continue
            citems = [i for i in vitems if i["chapter"] == ch["num"]]
            out.append('<div class="toc-chap"><span class="toc-ch-no">第 %d 章</span>'
                       '<a class="toc-ch-title" href="../chapters/%s/">%s</a></div>'
                       % (ch["num"], chapter_slug(ch["book"], ch["num"]), html.escape(ch["zh"])))
            for it in citems:
                out.append('<a class="toc-ch" href="../chapters/%s/">'
                           '<span class="toc-ch-no">条款 %d</span>'
                           '<span class="toc-ch-title">%s</span>'
                           '<span class="toc-ch-en">%s</span></a>'
                           % (item_slug(it), it["num"], html.escape(it["zh"]), html.escape(it["en"])))
                secs = chapter_stats.get(item_slug(it), {}).get("sections", [])
                if secs:
                    out.append('<div class="toc-secs">')
                    for s in secs:
                        out.append('<a href="../chapters/%s/#%s">%s</a>'
                                   % (item_slug(it), s[1], html.escape(s[0])))
                    out.append("</div>")
        out.append("</div>")
    return "\n".join(out) + "\n"


def build_glossary(cfg):
    path = ROOT / "data" / "glossary.tsv"
    rows = []
    with path.open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            rows.append(row)
    out = [
        "---",
        "title: 术语表",
        "hide:",
        "  - toc",
        "---",
        "",
        "# 术语表",
        "",
        '<p class="page-lead">两卷共用一套术语。按卷分组、按英文条目排序；「说明」为空时用「—」。</p>',
        "",
    ]
    for vol in cfg["volumes"]:
        entries = [r for r in rows if r["vol"] in ("both", vol["id"])]
        out.append('<h2 id="g-%s">%s　%s</h2>' % (vol["id"], vol_no(vol), html.escape(vol["zh"])))
        out.append("")
        out.append("| English | 中文 | 说明 |")
        out.append("|---|---|---|")
        for r in sorted(entries, key=lambda x: x["en"].lower()):
            out.append("| %s | %s | %s |" % (r["en"].replace("|", "\\|"), r["zh"].replace("|", "\\|"), (r["note"] or "—").replace("|", "\\|")))
        out.append("")
    return "\n".join(out) + "\n"


def build_cards(cfg, items, item_stats):
    cards = []
    for vi, vol in enumerate(cfg["volumes"]):
        vitems = [i for i in items if i["book"] == vol["id"]]
        chapters = [c for c in cfg["chapters"] if c["book"] == vol["id"]]
        words = sum(item_stats.get(item_slug(i), {}).get("cjk", 0) for i in vitems)
        chap_line = "".join('<span class="vol-chap-item"><span class="vol-chap-no">%02d</span>%s</span>' % (c["num"], html.escape(c["zh"])) for c in chapters)
        cards.append(
            '<a class="vol-card vol-%s" href="chapters/%s/">'
            '<span class="vol-num">%02d</span>'
            '<div class="vol-no">%s</div>'
            '<div class="vol-title">%s</div>'
            '<div class="vol-sub">%s</div>'
            '<div class="vol-en">%s</div>'
            '<div class="vol-meta"><span><b>%d</b> 条款</span><span><b>%d</b> 章</span><span><b>%.1f</b> 万字</span></div>'
            '<div class="vol-chap">%s</div>'
            '<div class="vol-go">开始阅读 →</div></a>'
            % (vol["id"], chapter_slug(vol["id"], chapters[0]["num"]), vi + 1,
               vol_no(vol), html.escape(vol["zh"]), html.escape(vol["subtitle"]), html.escape(vol["en"]),
               len(vitems), len(chapters), words / 10000, chap_line)
        )
    return "\n".join(cards)


def build_stats(cfg, items, item_stats):
    total = sum(v.get("cjk", 0) for v in item_stats.values())
    code = sum(v.get("code", 0) for v in item_stats.values())
    glossary = len(list(csv.DictReader((ROOT / "data" / "glossary.tsv").open(encoding="utf-8"), delimiter="\t")))
    return ("<span><b>%d</b> 条款</span><span><b>%d</b> 章</span><span><b>%.1f</b> 万字</span>"
            "<span><b>%d</b> 个代码块</span><span><b>%d</b> 条术语</span>"
            % (len(items), len(cfg["chapters"]), total / 10000, code, glossary))


def update_region(text, start, end, payload):
    if start not in text or end not in text:
        return text
    pre, rest = text.split(start, 1)
    _, post = rest.split(end, 1)
    return pre + start + "\n" + payload + "\n" + end + post


def sync_nav(cfg, items):
    path = ROOT / "mkdocs.yml"
    text = path.read_text(encoding="utf-8")
    q = lambda s: json.dumps(str(s), ensure_ascii=False)
    nav = ["nav:", "  - %s: index.md" % q("首页"), "  - %s: contents.md" % q("完整目录")]
    for vol in cfg["volumes"]:
        nav.append("  - %s:" % q("%s　%s" % (vol_no(vol), vol["zh"])))
        for ch in cfg["chapters"]:
            if ch["book"] != vol["id"]:
                continue
            nav.append("      - %s:" % q("第 %d 章　%s" % (ch["num"], ch["zh"])))
            nav.append("          - %s: %s" % (q("章导语"), q("chapters/%s.md" % chapter_slug(ch["book"], ch["num"]))))
            for it in items:
                if it["book"] == vol["id"] and it["chapter"] == ch["num"]:
                    nav.append("          - %s: %s" % (q("条款 %d　%s" % (it["num"], it["zh"])), q("chapters/%s.md" % item_slug(it))))
    nav.append("  - %s: glossary.md" % q("术语表"))
    nav.append("  - %s: about.md" % q("关于本书"))

    booknav = ["  booknav:", "    - text: 首页", "      link: .", "    - text: 目录", "      link: contents/"]
    booknav.append("    - text: 卷")
    booknav.append("      children:")
    for vol in cfg["volumes"]:
        first = next(i for i in items if i["book"] == vol["id"])
        booknav.append("        - text: %s　%s" % (vol_no(vol), vol["zh"]))
        booknav.append("          link: chapters/%s/" % item_slug(first))
    booknav.append("    - text: 附录")
    booknav.append("      children:")
    booknav.append("        - text: 术语表")
    booknav.append("          link: glossary/")
    booknav.append("        - text: 关于本书")
    booknav.append("          link: about/")
    text = update_region(text, "# NAV:START", "# NAV:END", "\n".join(nav))
    text = update_region(text, "# BOOKNAV:START", "# BOOKNAV:END", "\n".join(booknav))
    path.write_text(text, encoding="utf-8")


def main():
    cfg = load_config()
    items = load_items()
    OUT.mkdir(parents=True, exist_ok=True)
    item_stats = {}
    chapter_stats = {}

    for it in items:
        vol = volume_of(cfg, it["book"])
        ch = chapter_of(cfg, it["book"], it["chapter"])
        path = ITEMS / ("%s.md" % item_slug(it))
        if not path.exists():
            text = "# 条款 %d　%s\n\n!!! warning \"本条尚在翻译中\"\n    请稍后再来，或先阅读其他条款。\n" % (it["num"], it["zh"])
        else:
            text = path.read_text(encoding="utf-8")
        rendered, stats = item_html(it, vol, ch, text)
        (OUT / ("%s.md" % item_slug(it))).write_text(rendered, encoding="utf-8")
        item_stats[item_slug(it)] = stats
        secs = []
        in_fence = False
        for ln in rendered.splitlines():
            if ln.strip().startswith(FENCE):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            m = re.match(r"^##[ \t]+(.+?)[ \t]*\{#([^}]+)\}", ln)
            if m:
                title = m.group(1).strip()
                if title in ("要点回顾", "小结", "本章小结"):
                    continue
                secs.append((title, m.group(2)))
        chapter_stats[item_slug(it)] = {"sections": secs}

    for ch in cfg["chapters"]:
        citems = [i for i in items if i["book"] == ch["book"] and i["chapter"] == ch["num"]]
        (OUT / ("%s.md" % chapter_slug(ch["book"], ch["num"]))).write_text(chapter_page(cfg, ch, citems), encoding="utf-8")

    (DOCS / "contents.md").write_text(build_contents(cfg, items, chapter_stats), encoding="utf-8")
    (DOCS / "glossary.md").write_text(build_glossary(cfg), encoding="utf-8")

    index = DOCS / "index.md"
    if index.exists():
        text = index.read_text(encoding="utf-8")
        text = update_region(text, "<!-- VOLUMES:START -->", "<!-- VOLUMES:END -->", build_cards(cfg, items, item_stats))
        text = update_region(text, "<!-- STATS:START -->", "<!-- STATS:END -->", build_stats(cfg, items, item_stats))
        index.write_text(text, encoding="utf-8")

    sync_nav(cfg, items)
    done = sum(1 for it in items if (ITEMS / ("%s.md" % item_slug(it))).exists())
    total = sum(v["cjk"] for v in item_stats.values())
    print("已生成 %d 个条款页、%d 个章导语页；译文 %d/%d 条，%s。" % (len(items), len(cfg["chapters"]), done, len(items), fmt_words(total)))


if __name__ == "__main__":
    main()
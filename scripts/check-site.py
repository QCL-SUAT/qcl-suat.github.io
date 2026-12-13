#!/usr/bin/env python3
"""Site-wide quality gate for the QCL-SUAT Jekyll site.

Read-only: never modifies source files and never triggers a build.
Runs locally before every push and inside GitHub Actions before deploy.
Exits 0 when all checks pass, 1 with an issue list otherwise.

Usage (from any working directory):
    bundle exec jekyll build
    python3 scripts/check-site.py
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "_site"
EXCLUDE_DIRS = {"_site", "vendor", "node_modules", ".git", ".bundle", ".jekyll-cache", ".claude"}
SITE_ORIGIN = "https://qcl-suat.github.io"

try:
    import yaml as _pyyaml
except ImportError:
    _pyyaml = None


def load_yaml(path: Path):
    """Parse a YAML file using PyYAML if available, falling back to Ruby's stdlib Psych."""
    text = path.read_text(encoding="utf-8")
    if _pyyaml is not None:
        return _pyyaml.safe_load(text)
    ruby_code = (
        "require 'yaml'; require 'json'; require 'date'; "
        "puts JSON.generate(YAML.safe_load(STDIN.read, permitted_classes: [Date, Time]))"
    )
    proc = subprocess.run(
        ["ruby", "-e", ruby_code],
        input=text,
        text=True,
        capture_output=True,
        check=True,
    )
    return json.loads(proc.stdout)


def load_front_matter_and_body(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---\n", 4)
    if end == -1:
        end = text.find("\n---", 4)
        if end == -1:
            return {}, text
        fm_raw, body = text[4:end], text[end + 4 :]
    else:
        fm_raw, body = text[4:end], text[end + 5 :]
    if _pyyaml is not None:
        fm = _pyyaml.safe_load(fm_raw) or {}
    else:
        ruby_code = (
            "require 'yaml'; require 'json'; require 'date'; "
            "puts JSON.generate(YAML.safe_load(STDIN.read, permitted_classes: [Date, Time]) || {})"
        )
        proc = subprocess.run(
            ["ruby", "-e", ruby_code],
            input=fm_raw,
            text=True,
            capture_output=True,
            check=True,
        )
        fm = json.loads(proc.stdout)
    return fm, body


def rel(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def url_to_site_file(url: str, current_page: Path | None = None) -> Path:
    clean = url.split("#", 1)[0].split("?", 1)[0]
    if clean.startswith(SITE_ORIGIN):
        clean = clean[len(SITE_ORIGIN) :]
    if clean.startswith("/"):
        target = SITE / clean.lstrip("/")
    elif clean and current_page is not None:
        target = current_page.parent / clean
    elif current_page is not None:
        target = current_page
    else:
        target = SITE / "index.html"
    if clean.endswith("/") or target.is_dir():
        target = target / "index.html"
    return target


def flat_keys(d, prefix: str = "") -> set[str]:
    out: set[str] = set()
    if isinstance(d, dict):
        for k, v in d.items():
            full = f"{prefix}{k}"
            if isinstance(v, dict):
                out |= flat_keys(v, f"{full}.")
            else:
                out.add(full)
    return out


def main() -> int:
    issues: list[str] = []
    notes: list[str] = []

    if not SITE.is_dir():
        print("FATAL: _site/ not found - run `bundle exec jekyll build` first")
        return 1

    built_html = sorted(SITE.rglob("*.html"))
    page_cache: dict[Path, str] = {p: p.read_text(encoding="utf-8") for p in built_html}

    # ------------------------------------------------- 1. dead links & anchors
    href_pat = re.compile(r'(?:href|src)=["\']([^"\']+)["\']')
    skip_pat = re.compile(r"^(https?:|mailto:|data:|javascript:|tel:)")
    checked = dead = anchors = 0
    bad_anchors: dict[str, set[str]] = {}
    for page, html in page_cache.items():
        for raw in href_pat.findall(html):
            if skip_pat.match(raw) or raw.startswith("//"):
                continue
            frag = raw.split("#", 1)[1] if "#" in raw else ""
            u = raw.split("#", 1)[0].split("?", 1)[0]
            if not u and not frag:
                continue
            target = url_to_site_file(raw, page)
            checked += 1
            if not target.is_file():
                dead += 1
                issues.append(f"DEAD LINK: {page.relative_to(SITE)} -> {raw}")
                continue
            if frag and target.suffix == ".html":
                anchors += 1
                thtml = page_cache.get(target) or target.read_text(encoding="utf-8")
                if f'id="{frag}"' not in thtml and f'name="{frag}"' not in thtml:
                    key = f"{target.relative_to(SITE)}#{frag}"
                    bad_anchors.setdefault(key, set()).add(str(page.relative_to(SITE)))
    for key, srcs in sorted(bad_anchors.items()):
        sample = sorted(srcs)[0]
        extra = f" (+{len(srcs) - 1} more)" if len(srcs) > 1 else ""
        issues.append(f"DEAD ANCHOR: {key} referenced by {sample}{extra}")
    print(f"[1] links & anchors: {checked} refs ({dead} dead), {anchors} anchors ({len(bad_anchors)} broken)")

    # ------------------------------------------ 2. lang-toggle & hreflang targets
    bad_toggle = bad_hreflang = 0
    hreflang_pat = re.compile(r'<link\s+rel="alternate"\s+hreflang="([^"]+)"\s+href="([^"]+)"')
    for page, html in page_cache.items():
        m = re.search(r'<a\s+href="([^"]*)"\s+class="lang-toggle"', html)
        if not m:
            bad_toggle += 1
            issues.append(f"LANG TOGGLE MISSING: {page.relative_to(SITE)}")
        else:
            if not url_to_site_file(m.group(1), page).is_file():
                bad_toggle += 1
                issues.append(f"LANG TOGGLE DEAD: {page.relative_to(SITE)} -> {m.group(1)}")
        for lang_code, href in hreflang_pat.findall(html):
            if not url_to_site_file(href, page).is_file():
                bad_hreflang += 1
                issues.append(f"HREFLANG DEAD ({lang_code}): {page.relative_to(SITE)} -> {href}")
    print(f"[2] bilingual navigation: {len(built_html)} pages, {bad_toggle} toggle errors, {bad_hreflang} hreflang errors")

    # ------------------------------------------------------------ 3. i18n parity
    zh_i18n = load_yaml(ROOT / "_data/i18n/zh.yml")
    en_i18n = load_yaml(ROOT / "_data/i18n/en.yml")
    kz, ke = flat_keys(zh_i18n), flat_keys(en_i18n)
    for k in sorted(kz - ke):
        issues.append(f"i18n zh-only key: {k}")
    for k in sorted(ke - kz):
        issues.append(f"i18n en-only key: {k}")

    tref_pat = re.compile(r"\bt\.([a-zA-Z_][\w]*(?:\.[\w]+)+)")
    tpl_files = (
        list(ROOT.glob("*.html"))
        + list((ROOT / "en").glob("*.html"))
        + list((ROOT / "_includes").rglob("*.html"))
        + list((ROOT / "_layouts").rglob("*.html"))
    )
    all_tpl_text = ""
    refs: set[str] = set()
    for p in tpl_files:
        txt = p.read_text(encoding="utf-8")
        all_tpl_text += txt
        refs.update(tref_pat.findall(txt))
    for r in sorted(refs):
        for data, lang in ((zh_i18n, "zh"), (en_i18n, "en")):
            cur = data
            ok = True
            for part in r.split("."):
                if isinstance(cur, dict) and part in cur:
                    cur = cur[part]
                else:
                    ok = False
                    break
            if not ok:
                issues.append(f"i18n missing {lang} key for template ref t.{r}")
    # Dynamic bracket lookups like t.team_sub[g.key] / t.join_page[tier.key] count as using that section
    dyn_sections = set(re.findall(r"\bt\.([a-zA-Z_][\w]*)\[", all_tpl_text))
    unused_i18n = sorted(
        k for k in kz
        if f"t.{k}" not in all_tpl_text and k.split(".", 1)[0] not in dyn_sections
    )
    if unused_i18n:
        issues.append(f"i18n unused keys: {unused_i18n}")
    print(f"[3] i18n: zh={len(kz)} en={len(ke)} leaf keys, diff={len(kz ^ ke)}, {len(refs)} refs, {len(unused_i18n)} unused")

    # ----------------------------------------------------------- 4. page symmetry
    zh_only = {"404.html", "resources.html"}
    root_pages = {p.name for p in ROOT.glob("*.html")} - zh_only
    en_pages = {p.name for p in (ROOT / "en").glob("*.html")}
    for name in sorted(root_pages - en_pages):
        issues.append(f"page without en/ mirror: {name}")
    for name in sorted(en_pages - root_pages):
        issues.append(f"en/ page without root mirror: {name}")

    zh_r = {p.stem for p in (ROOT / "_research").glob("*.md")}
    en_r = {p.stem for p in (ROOT / "en/research").glob("*.md")}
    for s in sorted(zh_r - en_r):
        issues.append(f"research detail without en: {s}")
    for s in sorted(en_r - zh_r):
        issues.append(f"en research detail without zh: {s}")
    print(f"[4] symmetry: pages {len(root_pages)}/{len(en_pages)}, research details {len(zh_r)}/{len(en_r)}")

    # -------------------------------------------------- 5. news mirrors & parity
    posts = sorted((ROOT / "_posts").glob("*.md"))
    for p in posts:
        fm, _ = load_front_matter_and_body(p)
        m = re.match(r"(\d{4}-\d{2}-\d{2})-(.+)\.md$", p.name)
        if not m:
            issues.append(f"post bad filename: {p.name}")
            continue
        slug = m.group(2)
        pe = fm.get("permalink_en")
        if not pe:
            issues.append(f"post missing permalink_en: {p.name}")
            continue
        exp_slug = pe.rstrip("/").split("/")[-1].removesuffix(".html")
        if exp_slug != slug:
            issues.append(f"post permalink_en slug mismatch: {p.name} -> {pe}")
        en_file = ROOT / "en/news" / f"{exp_slug}.md"
        if not en_file.is_file():
            issues.append(f"post missing en/news mirror: {exp_slug}.md")
            continue
        body_en = str(fm.get("body_en", "")).strip()
        if not body_en:
            issues.append(f"post missing body_en: {p.name}")
        en_fm, en_body = load_front_matter_and_body(en_file)
        if body_en != en_body.strip():
            issues.append(f"news body_en differs from en/news/{exp_slug}.md")
        if fm.get("title_en") != en_fm.get("title"):
            issues.append(f"news title_en mismatch for {slug}")
        if fm.get("tag_en") != en_fm.get("tag"):
            issues.append(f"news tag_en mismatch for {slug}")
        if str(fm.get("date")) != str(en_fm.get("date")):
            issues.append(f"news date mismatch for {slug}")

    for p in sorted((ROOT / "en/news").glob("*.md")):
        fm, _ = load_front_matter_and_body(p)
        pz = fm.get("permalink_zh")
        if not pz:
            issues.append(f"en/news missing permalink_zh: {p.name}")
            continue
        m = re.search(r"/(\d{4})/(\d{2})/(\d{2})/([^/]+?)\.html$", pz)
        if not m:
            issues.append(f"en/news permalink_zh odd format: {p.name} -> {pz}")
            continue
        y, mo, d, slug = m.groups()
        if not (ROOT / "_posts" / f"{y}-{mo}-{d}-{slug}.md").is_file():
            issues.append(f"en/news permalink_zh target missing: {p.name} -> {pz}")

    # News policy since 2026-10-06: no author lines in news posts (authors live in publications.yml)
    author_line_pat = re.compile(r"^(?:作者为|Authors?:)", re.M)
    for p in posts:
        m = re.match(r"(\d{4}-\d{2}-\d{2})-", p.name)
        if not m or m.group(1) < "2026-10-06":
            continue
        fm, body = load_front_matter_and_body(p)
        if author_line_pat.search(body) or author_line_pat.search(str(fm.get("body_en", ""))):
            issues.append(f"news author line forbidden since 2026-10-06: {p.name}")

    # Funding policy: every funding.yml grant number must appear in a news post & its en mirror
    posts_all_text = "\n".join(p.read_text(encoding="utf-8") for p in posts)
    en_news_all_text = "\n".join(p.read_text(encoding="utf-8") for p in (ROOT / "en/news").glob("*.md"))
    for grant in load_yaml(ROOT / "_data/funding.yml"):
        num = str(grant.get("number", "")).strip()
        if num:
            if num not in posts_all_text:
                issues.append(f"funding grant '{num}' has no matching _posts/*.md news post")
            if num not in en_news_all_text:
                issues.append(f"funding grant '{num}' has no matching en/news/*.md mirror")
    print(f"[5] news: {len(posts)} posts + en/news mirrors + author/funding policies verified")

    # ---------------------------------------------- 6. data parity & references
    config = load_yaml(ROOT / "_config.yml")
    team_groups = config.get("team_groups", [])
    valid_team_cats = {g["key"] for g in team_groups}
    neutral_keys = {
        "email", "scholar_url", "photo", "year", "category", "id", "image",
        "date", "arxiv", "doi", "pdf", "icon", "number", "key",
    }
    for name in ("team", "research", "funding", "join"):
        data = load_yaml(ROOT / "_data" / f"{name}.yml")
        for i, item in enumerate(data):
            label = item.get("name", item.get("title", item.get("key", item.get("number", i))))
            for k in item:
                if k.endswith("_en") or k in neutral_keys:
                    continue
                if f"{k}_en" not in item:
                    issues.append(f"{name}.yml [{label}]: field '{k}' lacks _en counterpart")

    team_data = load_yaml(ROOT / "_data/team.yml")
    active_anchors: set[str] = set()
    anchor_by_key = {g["key"]: g["anchor"] for g in team_groups}
    for member in team_data:
        cat = member.get("category")
        if cat not in valid_team_cats:
            issues.append(f"team.yml [{member.get('name')}]: unknown category '{cat}'")
        else:
            active_anchors.add(anchor_by_key[cat])
        if re.search(r"XXXXXX", str(member.get("scholar_url", ""))):
            issues.append(f"team.yml [{member.get('name')}]: placeholder scholar_url")

    research_data = load_yaml(ROOT / "_data/research.yml")
    research_ids = {r["id"] for r in research_data}
    pubs_data = load_yaml(ROOT / "_data/publications.yml")
    for i, pub in enumerate(pubs_data):
        for req in ("title", "authors", "journal", "year", "category"):
            if not pub.get(req):
                issues.append(f"publications.yml [{i}]: missing '{req}'")
        if pub.get("category") not in research_ids:
            issues.append(f"publications.yml [{i}]: unknown category '{pub.get('category')}'")

    join_data = load_yaml(ROOT / "_data/join.yml")
    for tier in join_data:
        k = tier.get("key")
        if k not in zh_i18n.get("join_page", {}):
            issues.append(f"join.yml key '{k}' missing from i18n join_page")

    # Verify nav team dropdown mirrors active team categories exactly
    for team_page_rel in ("team/index.html", "en/team/index.html"):
        html = page_cache[SITE / team_page_rel]
        nav_anchors = set(re.findall(r'/team/#([a-z0-9_-]+)"', html))
        if nav_anchors != active_anchors:
            issues.append(
                f"nav team anchors in {team_page_rel} ({sorted(nav_anchors)}) "
                f"!= active team_groups ({sorted(active_anchors)})"
            )
    print(f"[6] data parity + nav sync: {len(team_data)} members, {len(research_data)} topics, {len(pubs_data)} pubs")

    # ------------------------------------------------- 7. media exists & unused
    for member in team_data:
        ph = member.get("photo", "")
        if ph and not (ROOT / ph.lstrip("/")).is_file():
            issues.append(f"team photo missing on disk: {ph} ({member.get('name')})")
    for item in research_data:
        img = item.get("image", "")
        if img:
            jpg = ROOT / img.lstrip("/")
            webp = jpg.with_suffix(".webp")
            if not jpg.is_file():
                issues.append(f"research image missing on disk: {img}")
            if not webp.is_file():
                issues.append(f"research webp missing on disk: {rel(webp)}")

    src_all = ""
    for root, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        for f in files:
            if f.endswith((".html", ".css", ".js", ".yml", ".md")):
                src_all += (Path(root) / f).read_text(encoding="utf-8", errors="ignore")
    unused_media = 0
    for p in sorted((ROOT / "assets/img").rglob("*")):
        if not p.is_file() or p.name == ".gitkeep":
            continue
        if p.name not in src_all and p.stem not in src_all:
            unused_media += 1
            issues.append(f"unused media: {rel(p)}")
    print(f"[7] media: all referenced files present, {unused_media} unused")

    # ---------------------------------------------- 8. SEO, metadata & leakage
    cjk_pat = re.compile(r"[一-鿿]")
    jsonld_pat = re.compile(r'<script\s+type="application/ld\+json">(.*?)</script>', re.S)
    seo_errs = 0
    for page, html in page_cache.items():
        rpath = str(page.relative_to(SITE))
        titles = re.findall(r"<title>(.*?)</title>", html, re.S)
        if len(titles) != 1:
            seo_errs += 1
            issues.append(f"SEO: {rpath} has {len(titles)} <title> tags (expected 1)")
        elif rpath.startswith("en/") and cjk_pat.search(titles[0]):
            seo_errs += 1
            issues.append(f"SEO: English page {rpath} has CJK in <title>: {titles[0]!r}")

        if "&amp;amp;" in html:
            seo_errs += 1
            issues.append(f"HTML: double-escaped '&amp;amp;' in {rpath}")

        for img_meta in re.findall(r'<meta\s+(?:property="og:image"|name="twitter:image")\s+content="([^"]+)"', html):
            if img_meta.startswith(SITE_ORIGIN) and not url_to_site_file(img_meta).is_file():
                seo_errs += 1
                issues.append(f"SEO: broken social image in {rpath} -> {img_meta}")

        for blob in jsonld_pat.findall(html):
            try:
                parsed = json.loads(blob)
            except json.JSONDecodeError as exc:
                seo_errs += 1
                issues.append(f"SEO: invalid JSON-LD in {rpath}: {exc}")
                continue
            if "&amp;" in json.dumps(parsed):
                seo_errs += 1
                issues.append(f"SEO: HTML entity '&amp;' leaked into JSON-LD in {rpath}")

    # sitemap.xml validation
    sitemap_path = SITE / "sitemap.xml"
    if not sitemap_path.is_file():
        issues.append("SEO: _site/sitemap.xml missing")
    else:
        try:
            tree = ET.parse(sitemap_path)
            ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9", "xh": "http://www.w3.org/1999/xhtml"}
            locs = [el.text for el in tree.findall(".//sm:loc", ns) if el.text]
            alts = [el.attrib.get("href", "") for el in tree.findall(".//xh:link", ns)]
            if not locs:
                issues.append("SEO: sitemap.xml has 0 URLs")
            for u in locs + alts:
                if "/resources" in u or "404" in u:
                    issues.append(f"SEO: private/404 URL in sitemap.xml: {u}")
                if not url_to_site_file(u).is_file():
                    issues.append(f"SEO: sitemap.xml URL does not exist in _site: {u}")
            covered = {url_to_site_file(u).resolve() for u in locs + alts}
            expected_public = {
                p.resolve() for p in built_html
                if p.relative_to(SITE).as_posix() not in {"404.html", "resources/index.html"}
            }
            for missing in sorted(expected_public - covered):
                issues.append(f"SEO: public page missing from sitemap.xml: {missing.relative_to(SITE.resolve())}")
        except ET.ParseError as exc:
            issues.append(f"SEO: sitemap.xml XML parse error: {exc}")

    # No leaked repository metadata in _site root
    forbidden_top = {"CLAUDE.md", "README.md", "Gemfile", "Gemfile.lock", "package.json", "package-lock.json"}
    for entry in SITE.iterdir():
        if entry.name in forbidden_top or entry.name.endswith(".code-workspace"):
            issues.append(f"LEAKED FILE IN _site: {entry.name}")
    print(f"[8] SEO, JSON-LD, sitemap & _site hygiene: {seo_errs} page errors")

    # ------------------------------------------------------ 9. accessibility
    a11y_errs = 0
    for page, html in page_cache.items():
        rpath = str(page.relative_to(SITE))
        for img in re.findall(r"<img\b[^>]*>", html):
            if not re.search(r'alt="[^"]+"', img):
                a11y_errs += 1
                issues.append(f"A11Y: <img> missing non-empty alt in {rpath} -> {img[:80]}")
        heads = [int(m) for m in re.findall(r"<h([1-6])\b", html)]
        if heads.count(1) != 1:
            a11y_errs += 1
            issues.append(f"A11Y: {rpath} has {heads.count(1)} <h1> tags (expected 1)")
        prev = None
        for h in heads:
            if prev and h - prev > 1:
                a11y_errs += 1
                issues.append(f"A11Y: {rpath} heading level jumps h{prev} -> h{h}")
                break
            prev = h
    print(f"[9] accessibility: {len(built_html)} pages, {a11y_errs} issues")

    # ------------------------------------------------- 10. card heading CSS
    css = (ROOT / "assets/css/main.css").read_text(encoding="utf-8")
    callers = list(ROOT.glob("*.html")) + list((ROOT / "en").rglob("*.html")) + list((ROOT / "_includes/pages").glob("*.html"))
    levels: set[str] = set()
    uses_default = False
    for f in callers:
        text = f.read_text(encoding="utf-8")
        levels |= set(re.findall(r'include research-card\.html[^%]*?level="(h[1-6])"', text))
        if re.search(r"include research-card\.html(?!\s[^%]*level=)", text):
            uses_default = True
    if uses_default:
        levels.add("h3")
    for lv in sorted(levels):
        if f".research-card {lv}" not in css:
            issues.append(f"CSS: research-card uses {lv}, but main.css lacks `.research-card {lv}`")
    print(f"[10] research-card heading CSS coverage: {sorted(levels)}")

    # --------------------------------------------- 11. raw markdown in .html
    md_pat = re.compile(r"\*\*[^*]+\*\*|^#{1,4} |^[-*] \[", re.M)
    for p in list(ROOT.glob("*.html")) + list((ROOT / "en").glob("*.html")):
        if md_pat.search(p.read_text(encoding="utf-8")):
            issues.append(f"raw markdown in .html source: {rel(p)}")
    print("[11] markdown-in-html scan done")

    # ------------------------------------------------------ 12. text hygiene
    # 弯引号在所有源文件里都禁止；日式角引号只查内容文件（html/md/yml），CSS 与 JS 的注释里不查。
    curly_pat = re.compile("[“”‘’]")
    corner_pat = re.compile("[「」『』]")
    scan_suffix = {".md", ".html", ".yml", ".css", ".js"}
    scanned = 0
    for root, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        for f in files:
            p = Path(root) / f
            if p.suffix not in scan_suffix:
                continue
            scanned += 1
            raw = p.read_bytes()
            text = raw.decode("utf-8", errors="replace")
            if curly_pat.search(text) or (p.suffix != ".css" and corner_pat.search(text)):
                issues.append(f"curly quotes / corner brackets: {rel(p)}")
            if b"\r" in raw:
                issues.append(f"CR line ending: {rel(p)}")
            bad_ctrl = [c for c in text if ord(c) < 32 and c not in "\n\t"]
            if bad_ctrl:
                issues.append(f"control char {hex(ord(bad_ctrl[0]))}: {rel(p)}")
            tw = sum(1 for line in text.splitlines() if line != line.rstrip())
            if tw:
                issues.append(f"trailing whitespace ({tw} lines): {rel(p)}")
    print(f"[12] text hygiene: {scanned} source files scanned")

    # -------------------------------------------------------- 13. weight note
    all_built = sorted((p for p in SITE.rglob("*") if p.is_file()), key=lambda p: -p.stat().st_size)
    total_bytes = sum(p.stat().st_size for p in all_built)
    top5 = ", ".join(f"{p.relative_to(SITE)} ({p.stat().st_size / 1024:.0f} KB)" for p in all_built[:5])
    notes.append(f"_site weight: {len(all_built)} files, {total_bytes / 1e6:.2f} MB; heaviest: {top5}")
    for n in notes:
        print(f"[13] {n}")

    print("=" * 60)
    if issues:
        print(f"{len(issues)} ISSUE(S):")
        for item in issues:
            print(" -", item)
        return 1
    print("ALL CLEAN")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""
ants project - Sitemap & robots.txt generator (zero external dependencies)

Usage:
  python scripts/update_sitemap.py
  python scripts/update_sitemap.py --sync-domain   # Also updates canonical/hreflang/JSON-LD base URLs in HTML files
"""

import argparse
import datetime
import json
import os
import re
from xml.sax.saxutils import escape

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_PATH = os.path.join(ROOT_DIR, "scripts", "site-config.json")
EXCLUDED_DIRS = {"_archive", "assets", "scripts", ".agent", ".agents", ".git", "node_modules"}


def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    cfg["baseUrl"] = cfg["baseUrl"].rstrip("/")
    return cfg


def file_to_rel_url(lang, full_path):
    lang_root = os.path.join(ROOT_DIR, lang)
    rel = os.path.relpath(full_path, lang_root).replace("\\", "/")
    if rel == "index.html":
        return ""
    if rel.endswith("/index.html"):
        return rel[:-len("index.html")]
    return rel


def collect_pages(languages):
    """Returns dict: rel_key -> { lang: (url_path, lastmod_iso, priority) }"""
    groups = {}
    for lang in languages:
        lang_dir = os.path.join(ROOT_DIR, lang)
        if not os.path.isdir(lang_dir):
            continue
        for dirpath, dirnames, filenames in os.walk(lang_dir):
            dirnames[:] = [d for d in sorted(dirnames) if d not in EXCLUDED_DIRS]
            for fn in sorted(filenames):
                if not fn.endswith(".html"):
                    continue
                full_path = os.path.join(dirpath, fn)
                rel_key = file_to_rel_url(lang, full_path)
                url_path = f"/{lang}/{rel_key}"
                mtime = os.path.getmtime(full_path)
                lastmod = datetime.date.fromtimestamp(mtime).isoformat()

                if rel_key == "":
                    priority = "1.0"
                elif rel_key.startswith("tools/"):
                    priority = "0.9"
                else:
                    priority = "0.4"

                groups.setdefault(rel_key, {})[lang] = (url_path, lastmod, priority)
    return groups


def generate_sitemap(cfg, groups):
    base = cfg["baseUrl"]
    languages = cfg["languages"]
    default_lang = cfg.get("defaultLanguage", "en")

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
        '        xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ]

    # Sort: portal root ("") first, then tools/*, then static legal pages
    def sort_key(k):
        if k == "":
            return (0, k)
        if k.startswith("tools/"):
            return (1, k)
        return (2, k)

    url_count = 0
    for rel_key in sorted(groups.keys(), key=sort_key):
        lang_map = groups[rel_key]
        x_default_path = "/" if rel_key == "" else (
            lang_map[default_lang][0] if default_lang in lang_map else next(iter(lang_map.values()))[0]
        )

        for lang in languages:
            if lang not in lang_map:
                continue
            url_path, lastmod, priority = lang_map[lang]
            loc = f"{base}{url_path}"
            lines.append("  <url>")
            lines.append(f"    <loc>{escape(loc)}</loc>")
            lines.append(f"    <lastmod>{lastmod}</lastmod>")
            lines.append(f"    <priority>{priority}</priority>")
            for alt_lang in languages:
                if alt_lang in lang_map:
                    alt_loc = f"{base}{lang_map[alt_lang][0]}"
                    lines.append(f'    <xhtml:link rel="alternate" hreflang="{alt_lang}" href="{escape(alt_loc)}"/>')
            lines.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{escape(base + x_default_path)}"/>')
            lines.append("  </url>")
            url_count += 1

    lines.append("</urlset>")
    sitemap_path = os.path.join(ROOT_DIR, "sitemap.xml")
    with open(sitemap_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    return sitemap_path, url_count


def generate_robots(cfg):
    base = cfg["baseUrl"]
    content = "\n".join([
        "# ants project - robots.txt",
        "User-agent: *",
        "Allow: /",
        "Disallow: /_archive/",
        "Disallow: /scripts/",
        "Disallow: /.agent/",
        "",
        f"Sitemap: {base}/sitemap.xml",
        "",
    ])
    robots_path = os.path.join(ROOT_DIR, "robots.txt")
    with open(robots_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    return robots_path


def sync_domain_in_html(cfg):
    """Replaces placeholder or previous canonical/hreflang domain with cfg['baseUrl']."""
    base = cfg["baseUrl"]
    pattern = re.compile(r'https://[a-zA-Z0-9.-]+(?=/(?:ja|en|es|sitemap\.xml)|"|\')')
    updated_files = 0
    for dirpath, dirnames, filenames in os.walk(ROOT_DIR):
        dirnames[:] = [d for d in dirnames if d not in EXCLUDED_DIRS]
        for fn in filenames:
            if not fn.endswith(".html"):
                continue
            full_path = os.path.join(dirpath, fn)
            with open(full_path, "r", encoding="utf-8") as f:
                text = f.read()
            new_text = re.sub(
                r'(href|content|"url")\s*[:=]\s*"https://[^"/?#]+(/[^"]*)"',
                lambda m: f'{m.group(1)}="{base}{m.group(2)}"' if m.group(1) != '"url"' else f'"url": "{base}{m.group(2)}"',
                text,
            )
            # Only touch internal site links (skip google.com / aboutads.info etc.)
            def safe_replace(m):
                url = m.group(2)
                if any(ext in url for ext in ("google.com", "aboutads.info", "schema.org", "w3.org", "forms.gle")):
                    return m.group(0)
                sep = ": " if m.group(1) == '"url"' else "="
                path = m.group(3)
                return f'{m.group(1)}{sep}"{base}{path}"'

            new_text = re.sub(
                r'(href|"url")(?:\s*[:=]\s*)"(https://[^"/?#]+)(/[^"]*)"',
                safe_replace,
                text,
            )
            if new_text != text:
                with open(full_path, "w", encoding="utf-8", newline="\n") as f:
                    f.write(new_text)
                updated_files += 1
    return updated_files


def main():
    parser = argparse.ArgumentParser(description="Update sitemap.xml and robots.txt for ants project")
    parser.add_argument("--sync-domain", action="store_true", help="Also sync baseUrl across all HTML files")
    args = parser.parse_args()

    cfg = load_config()
    if args.sync_domain:
        n = sync_domain_in_html(cfg)
        print(f"Synced baseUrl ({cfg['baseUrl']}) in {n} HTML file(s).")

    groups = collect_pages(cfg["languages"])
    sitemap_path, count = generate_sitemap(cfg, groups)
    robots_path = generate_robots(cfg)
    print(f"Updated {os.path.relpath(sitemap_path, ROOT_DIR)} ({count} URLs across {len(groups)} page groups)")
    print(f"Updated {os.path.relpath(robots_path, ROOT_DIR)} -> {cfg['baseUrl']}/sitemap.xml")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
from __future__ import annotations

import argparse
import html as html_lib
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from urllib.parse import parse_qs, urljoin, urlparse


CHAPTER_PAGES = {
    "Pre-Algebra": "https://whyu.org/whyuchapters.php?currentchapter=1&currentbook=1&prefix=PA&youtubeid=xSi0lfl-31U",
    "Algebra": "https://whyu.org/whyuchapters.php?currentchapter=1&currentbook=4&prefix=AL&youtubeid=GYlhVuGBl5E",
    "Topology": "https://whyu.org/whyuchapters.php?currentchapter=1&currentbook=2&prefix=TO&youtubeid=p2ofJPh2yMw",
    "Infinite Series": "https://whyu.org/whyuchapters.php?currentchapter=1&currentbook=3&prefix=IS&youtubeid=jktaz0ZautY",
}

DEFAULT_OUT = Path.home() / "Desktop" / "math_videos" / "whyu_hd"
PLAYER_HREF_RE = re.compile(
    r'href=["\'](whyuplayer\.php\?[^"\']+)["\']',
    re.IGNORECASE,
)
USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
)


def prepare_path() -> None:
    extras = [Path.home() / ".local" / "bin", Path.home() / ".deno" / "bin"]
    parts = os.environ.get("PATH", "").split(":")
    for extra in extras:
        value = str(extra)
        if extra.exists() and value not in parts:
            parts.insert(0, value)
    os.environ["PATH"] = ":".join(parts)


def sanitize_filename(name: str) -> str:
    name = html_lib.unescape(name).strip()
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", name)
    name = re.sub(r"\s+", " ", name).strip(" .")
    return name or "untitled"


def fetch_html(url: str) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8", errors="replace")


def scrape_series(series: str, page_url: str) -> list[dict]:
    html = fetch_html(page_url)
    items: list[dict] = []
    seen: set[str] = set()
    for match in PLAYER_HREF_RE.finditer(html):
        href = urljoin("https://whyu.org/", html_lib.unescape(match.group(1)))
        qs = parse_qs(urlparse(href).query)
        video_id = (qs.get("youtubeid") or [""])[0].strip()
        title = html_lib.unescape((qs.get("chapterhead") or [""])[0].strip())
        try:
            sequence = int((qs.get("sequence") or ["0"])[0])
        except ValueError:
            sequence = 0
        if not video_id or video_id in seen:
            continue
        seen.add(video_id)
        if sequence:
            title = re.sub(rf"^{sequence}\.\s*", "", title)
            filename = f"{series} {sequence:02d} - {sanitize_filename(title)}.mp4"
        else:
            filename = f"{series} - {sanitize_filename(title or video_id)}.mp4"
        items.append(
            {
                "series": series,
                "sequence": sequence,
                "title": title or video_id,
                "video_id": video_id,
                "url": f"https://www.youtube.com/watch?v={video_id}",
                "filename": filename,
            }
        )
    items.sort(key=lambda row: (row["sequence"] or 10_000, row["title"]))
    return items


def yt_dlp_cmd() -> list[str]:
    local = Path.home() / ".local" / "bin" / "yt-dlp"
    if local.exists() and os.access(local, os.X_OK):
        return [str(local)]
    found = shutil.which("yt-dlp")
    if found:
        return [found]
    print("yt-dlp not found.", file=sys.stderr)
    sys.exit(1)


def deno_spec() -> str:
    candidates = [
        Path.home() / ".deno" / "bin" / "deno",
        Path(shutil.which("deno") or ""),
    ]
    for path in candidates:
        if path and path.exists() and os.access(path, os.X_OK):
            return f"deno:{path}"
    return "deno"


def already_have(dest: Path) -> bool:
    if dest.exists() and dest.stat().st_size > 1024:
        return True
    for ext in (".mkv", ".webm", ".m4a"):
        alt = dest.with_suffix(ext)
        if alt.exists() and alt.stat().st_size > 1024:
            return True
    return False


def download_one(cmd, item, dest, retries, browser, cookies_file) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if already_have(dest):
        print(f"[skip] {dest.name}")
        return True

    out_template = str(dest.with_suffix("")) + ".%(ext)s"
    full_cmd = cmd + [
        "--no-playlist",
        "--ignore-errors",
        "--no-overwrites",
        "--newline",
        "--js-runtimes",
        deno_spec(),
        "-f",
        "bv*+ba/b",
        "--merge-output-format",
        "mp4",
        "--remux-video",
        "mp4",
        "-o",
        out_template,
    ]
    if cookies_file:
        full_cmd += ["--cookies", cookies_file]
    else:
        full_cmd += ["--cookies-from-browser", browser]
    full_cmd += ["--", item["url"]]

    for attempt in range(1, retries + 1):
        print(f"[dl  ] {item['filename']}  (attempt {attempt}/{retries})")
        print(f"       {item['url']}")
        print(f"       runtime {deno_spec()}")
        try:
            result = subprocess.run(full_cmd)
        except KeyboardInterrupt:
            raise
        if result.returncode == 0 and already_have(dest):
            print(f"[ok  ] {dest.name}")
            return True
        print(f"[warn] attempt {attempt}/{retries} failed")
        time.sleep(min(15, 5 * attempt))

    print(f"[fail] {item['filename']}")
    return False


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--series", default="")
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--start", type=int, default=1)
    parser.add_argument("--retries", type=int, default=2)
    parser.add_argument("--sleep", type=float, default=5.0)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--flat", action="store_true")
    parser.add_argument("--browser", default="chrome")
    parser.add_argument("--cookies", default="")
    return parser.parse_args()


def main() -> int:
    prepare_path()
    args = parse_args()
    wanted = args.series.casefold() if args.series else ""
    items = []
    for series, url in CHAPTER_PAGES.items():
        if wanted and series.casefold() != wanted:
            continue
        print(f"Scraping {series}")
        found = scrape_series(series, url)
        print(f"  {len(found)} videos")
        items.extend(found)

    if not items:
        print("No videos found.", file=sys.stderr)
        return 1

    items = items[max(1, args.start) - 1 :]
    if args.limit > 0:
        items = items[: args.limit]

    if args.dry_run:
        for item in items:
            print(f"{item['series']:16}  {item['filename']}  {item['url']}")
        return 0

    cmd = yt_dlp_cmd()
    print(f"Using {cmd[0]}")
    print(f"Deno {deno_spec()}")
    print("yt-dlp", subprocess.check_output(cmd + ["--version"], text=True).strip())

    args.out.mkdir(parents=True, exist_ok=True)
    ok = 0
    failed = []
    for index, item in enumerate(items):
        folder = args.out if args.flat else args.out / item["series"]
        dest = folder / item["filename"]
        if download_one(cmd, item, dest, args.retries, args.browser, args.cookies):
            ok += 1
        else:
            failed.append(f"{item['filename']}\t{item['url']}")
        if index < len(items) - 1 and args.sleep > 0:
            time.sleep(args.sleep)

    print()
    print(f"Finished: {ok} ok, {len(failed)} failed, {len(items)} attempted")
    print(f"Saved to: {args.out}")
    if failed:
        fail_log = args.out / "failed_downloads.txt"
        fail_log.write_text("\n".join(failed) + "\n", encoding="utf-8")
        print(f"Failed list: {fail_log}")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
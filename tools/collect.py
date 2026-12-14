"""Turn a Threads post the agent collected while browsing into repo data + a draft episode.

python collect.py raw.json [--id 2026-12-14-slug] [--top 8]

raw.json (written by the agent):
{
  "url": "https://www.threads.com/@user/post/XXXX",
  "author": "user", "author_avatar": "https://...jpg",
  "created": "2026-12-14T09:30:00Z",          # or "hours_ago": 5
  "text": "nguyên văn bài", "likes": 8020, "replies": 108, "reposts": 1478,
  "media": ["https://...jpg"],                 # optional, first image is shown on the card
  "top_comments": [ {"user": "a", "avatar": "https://...", "text": "...", "likes": 292, "replies": 0, "hours_ago": 4} ]
}
Writes:
  top-comment/<date>/comments_<author>.json + COMMENTS_<AUTHOR>.md   (same format as scripts/crawl.py)
  viral-post-top-comment/episodes/<id>/av_<user>.jpg, media_<author>_1.jpg
  viral-post-top-comment/episodes/<id>.json   (draft, no intro: edit tts/meme/sfx/caption before rendering)
"""
import argparse, datetime, json, os, re, sys, unicodedata, urllib.request
from pathlib import Path

HOME = Path(os.environ.get("KIMQ_HOME", Path.home() / "kimq"))
TC, VP = HOME / "top-comment", HOME / "viral-post-top-comment"
VN = datetime.timezone(datetime.timedelta(hours=7))
NOW = datetime.datetime.now(VN)
VOICES = ["f1", "m1", "f2", "m2", "f3"]


def slug(s, n=4):
    s = unicodedata.normalize("NFD", s.replace("đ", "d").replace("Đ", "D"))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").lower()
    return "-".join(re.findall(r"[a-z0-9]+", s)[:n]) or "post"


def ago(item):
    if item.get("hours_ago") is not None:
        h = float(item["hours_ago"])
    elif item.get("created"):
        h = (NOW - datetime.datetime.fromisoformat(item["created"].replace("Z", "+00:00"))).total_seconds() / 3600
    else:
        return ""
    if h < 1:
        return f"{max(1, round(h * 60))} phút"
    if h < 24:
        return f"{round(h)} giờ"
    if h < 24 * 7:
        return f"{round(h / 24)} ngày"
    return (NOW - datetime.timedelta(hours=h)).strftime("%d/%m")


def get(url, dest):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        dest.write_bytes(urllib.request.urlopen(req, timeout=30).read())
        return dest.name
    except Exception as e:
        print("  ! không tải được", dest.name, e)
        return None


def clean_tts(t):
    t = re.sub(r"[=:;]+\)+|\(+[=:;]+|:v|=\)\)+|<3", " ", t)
    t = "".join(c for c in t if not unicodedata.category(c).startswith("S") or c in "%&+=-")
    return re.sub(r"\s+", " ", t).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw"); ap.add_argument("--id"); ap.add_argument("--top", type=int, default=8)
    a = ap.parse_args()
    raw = json.loads(Path(a.raw).read_text(encoding="utf-8-sig"))
    author = raw["author"].lstrip("@")
    day = NOW.strftime("%Y-%m-%d")
    ep_id = a.id or f"{day}-{slug(raw['text'])}"
    for f in (VP / "episodes").glob("*.json"):
        try:
            if json.loads(f.read_text(encoding="utf-8-sig")).get("source") == raw["url"]:
                print(f"! Bài này đã làm rồi: {f.name}"); sys.exit(2)
        except Exception:
            pass
    comments = sorted(raw["top_comments"], key=lambda c: -int(c.get("likes", 0)))

    d = TC / day; d.mkdir(parents=True, exist_ok=True)
    data = {k: raw.get(k) for k in ("url", "created", "text", "likes", "replies", "reposts")}
    data["author"] = author
    data["top_comments"] = [{"rank": i + 1, "user": c["user"].lstrip("@"), "text": c["text"], "likes": c.get("likes", 0), "replies": c.get("replies", 0)} for i, c in enumerate(comments)]
    (d / f"comments_{author}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    cell = lambda t: t.replace("|", "\\|").replace("\n", " ")
    md = [f'# Top comment: @{author} "{cell(raw["text"])[:60]}"', "", raw["url"] + "  ",
          f'Đăng {ago(raw)} trước · ❤ {raw.get("likes", 0):,} · 💬 {raw.get("replies", 0):,} · 🔁 {raw.get("reposts", 0):,}', "",
          "> " + raw["text"].replace("\n", "\n> "), "", "| # | User | Comment | ❤ | Rep |", "|---|---|---|---|---|"]
    md += [f'| {c["rank"]} | @{c["user"]} | {cell(c["text"])} | {c["likes"]} | {c["replies"]} |' for c in data["top_comments"]]
    (d / f"COMMENTS_{author.upper().split('.')[0][:20]}.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    ad = VP / "episodes" / ep_id; ad.mkdir(parents=True, exist_ok=True)
    av = lambda user, url: get(url, ad / f"av_{user}.jpg") if url else None
    voice_of, order = {}, iter(VOICES * 10)
    vo = lambda user: voice_of.setdefault(user, next(order))
    post = {"user": author, "avatar": av(author, raw.get("author_avatar")), "voice": vo(author), "time": ago(raw),
            "likes": raw.get("likes", 0), "replies": raw.get("replies", 0), "reposts": raw.get("reposts", 0),
            "text": raw["text"], "tts": clean_tts(raw["text"])}
    if raw.get("media"):
        post["media"] = get(raw["media"][0], ad / f"media_{author}_1.jpg")
    items = []
    for c in comments[: a.top]:
        user = c["user"].lstrip("@")
        items.append({"kind": "comment", "user": user, "avatar": av(user, c.get("avatar")), "voice": vo(user), "time": ago(c),
                      "likes": c.get("likes", 0), "replies": c.get("replies", 0), "text": c["text"], "tts": clean_tts(c["text"])})
    items.append({"kind": "say", "text": "Bạn thì sao?\nComment đi!"})
    for x in [post, *items]:
        for k in [k for k, v in x.items() if v is None]:
            del x[k]
    ep = {"id": ep_id, "source": raw["url"], "output": f"pvsc-{ep_id}.mp4", "assetsDir": ep_id, "bgOffset": NOW.timetuple().tm_yday % 80,
          "caption": "", "voice": {"engine": "omnivoice", "mascotPreset": "male, young adult, high pitch", "speed": 1.15},
          "post": post, "items": items}
    out = VP / "episodes" / f"{ep_id}.json"
    out.write_text(json.dumps(ep, ensure_ascii=False, indent=1), encoding="utf-8")
    print("data   ->", d / f"comments_{author}.json")
    print("assets ->", ad, f"({len(list(ad.iterdir()))} file)")
    print("draft  ->", out)
    print("Việc tiếp: sửa tts / voice (nam-nữ) / meme / sfx / caption trong draft, rồi: kimq topcomment", out)


main()
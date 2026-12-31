"""SRK Sir Geography Telegram चैनल की पोस्ट पढ़कर ca.json बनाता है।
GitHub Actions इसे हर घंटे चलाता है; पोर्टल का "करेंट अफेयर्स" पेज ca.json दिखाता है।

दो तरीके:
1. Bot (मुख्य): GitHub Secret TG_BOT_TOKEN हो तो चैनल में एडमिन बने bot से नई पोस्ट लेता है।
   "Restrict saving content" चालू रहने पर भी काम करता है। Bot जुड़ने के बाद की पोस्ट ही मिलती हैं।
2. वेब पेज (वैकल्पिक): token न हो तो t.me/s/<चैनल> पढ़ता है (तभी चलता है जब चैनल का वेब पेज खुला हो)।
केवल Python की मानक लाइब्रेरी — कुछ इंस्टॉल नहीं करना।"""
import html, json, os, re, urllib.parse, urllib.request
from datetime import datetime, timezone

CHANNEL = os.environ.get("TG_CHANNEL", "Srksirgeography")
TOKEN = os.environ.get("TG_BOT_TOKEN", "").strip()
OUT, STATE, IMG = "ca.json", "tg_state.json", "ca_img"
KEEP, KEEP_IMG, PAGES = 1500, 300, 5
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"

def fetch(url, binary=False):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read()
        return data if binary else data.decode("utf-8", "replace")

def load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default

def clean(s):
    s = re.sub(r"<br\s*/?>", "\n", s)
    s = re.sub(r"<[^>]+>", "", s)
    return html.unescape(s).strip()

# ---------- 1. Bot से ----------
def api(method, **params):
    q = urllib.parse.urlencode({k: (json.dumps(v) if isinstance(v, (list, dict)) else v) for k, v in params.items()})
    try:
        d = json.loads(fetch(f"https://api.telegram.org/bot{TOKEN}/{method}?{q}"))
    except Exception as e:  # token कभी log में न छपे
        raise RuntimeError(f"Telegram API ({method}) तक नहीं पहुँच सके: {type(e).__name__}") from None
    if not d.get("ok"):
        raise RuntimeError(f"Telegram API ({method}) त्रुटि: {d.get('description', '')}")
    return d["result"]

def save_photo(post):
    sizes = post.get("photo") or []
    if not sizes:
        return ""
    small = [s for s in sizes if max(s.get("width", 0), s.get("height", 0)) <= 900] or sizes[:1]
    best = max(small, key=lambda s: s.get("width", 0))
    try:
        fp = api("getFile", file_id=best["file_id"])["file_path"]
        data = fetch(f"https://api.telegram.org/file/bot{TOKEN}/{fp}", binary=True)
    except Exception as e:
        print("फोटो नहीं ली जा सकी:", e)
        return ""
    os.makedirs(IMG, exist_ok=True)
    name = f"{IMG}/{post['message_id']}.jpg"
    with open(name, "wb") as f:
        f.write(data)
    return name

def from_bot(posts):
    state = load(STATE, {})
    upd = api("getUpdates", offset=state.get("offset", 0), timeout=0, limit=100,
              allowed_updates=["channel_post", "edited_channel_post"])
    found = 0
    for u in upd:
        state["offset"] = u["update_id"] + 1
        p = u.get("channel_post") or u.get("edited_channel_post")
        if not p:
            continue
        chat = p.get("chat", {})
        if chat.get("type") != "channel":
            continue
        uname = chat.get("username") or CHANNEL
        if uname.lower() != CHANNEL.lower():
            print("दूसरे चैनल की पोस्ट छोड़ी:", uname)
            continue
        mid = p["message_id"]
        text = p.get("text") or p.get("caption") or ""
        docs = [p["document"].get("file_name", "PDF")] if p.get("document") else []
        old = posts.get(mid, {})
        photo = save_photo(p) or old.get("photo", "")
        if not text and not docs and not photo:
            continue
        posts[mid] = {"id": mid, "date": datetime.fromtimestamp(p["date"], timezone.utc).isoformat(),
                      "text": text[:3000], "docs": docs[:5], "photo": photo,
                      "url": f"https://t.me/{uname}/{mid}"}
        found += 1
    with open(STATE, "w", encoding="utf-8") as f:
        json.dump(state, f)
    print(f"Bot से {len(upd)} अपडेट, {found} पोस्ट")
    return found

# ---------- 2. वेब पेज से ----------
def from_web(posts):
    before, found = None, 0
    for _ in range(PAGES):
        url = f"https://t.me/s/{CHANNEL}" + (f"?before={before}" if before else "")
        try:
            page = fetch(url)
        except Exception as e:
            print("Telegram तक नहीं पहुँच सके:", type(e).__name__)
            break
        blocks = page.split('class="tgme_widget_message_wrap')[1:]
        if not blocks:
            print("चैनल का वेब पेज बंद है — TG_BOT_TOKEN वाला bot तरीका चाहिए")
            break
        ids = []
        for b in blocks:
            m = re.search(r'data-post="[^/"]+/(\d+)"', b)
            if not m:
                continue
            pid = int(m.group(1)); ids.append(pid)
            t = re.search(r'<div class="tgme_widget_message_text[^"]*"[^>]*>(.*?)</div>', b, re.S)
            d = re.search(r'<time[^>]*datetime="([^"]+)"', b)
            docs = [clean(x) for x in re.findall(r'tgme_widget_message_document_title[^>]*>(.*?)</div>', b, re.S)]
            ph = re.search(r"tgme_widget_message_photo_wrap[^>]*background-image:url\('([^']+)'\)", b)
            text = clean(t.group(1)) if t else ""
            if not text and not docs and not ph:
                continue
            posts[pid] = {"id": pid, "date": d.group(1) if d else "", "text": text[:3000], "docs": docs[:5],
                          "photo": ph.group(1) if ph else "", "url": f"https://t.me/{CHANNEL}/{pid}"}
            found += 1
        if not ids:
            break
        before = min(ids)
    print(f"वेब पेज से {found} पोस्ट")
    return found

def prune_images(keep_ids):
    if not os.path.isdir(IMG):
        return
    for fn in os.listdir(IMG):
        stem = fn.split(".")[0]
        if stem.isdigit() and int(stem) not in keep_ids:
            os.remove(os.path.join(IMG, fn))

def main():
    posts = {p["id"]: p for p in load(OUT, []) if isinstance(p, dict) and "id" in p}
    found = from_bot(posts) if TOKEN else from_web(posts)
    if not found:
        print("कोई नई पोस्ट नहीं — ca.json नहीं बदला")
        return
    out = sorted(posts.values(), key=lambda p: p["id"], reverse=True)[:KEEP]
    prune_images({p["id"] for p in out[:KEEP_IMG]})
    for p in out[KEEP_IMG:]:
        if p.get("photo", "").startswith(IMG + "/"):
            p["photo"] = ""
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=0)
    print(f"ca.json में कुल {len(out)} पोस्ट")

if __name__ == "__main__":
    main()

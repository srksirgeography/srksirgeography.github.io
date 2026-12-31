"""SRK Sir Geography Telegram चैनल की सार्वजनिक पोस्ट पढ़कर ca.json बनाता है।
GitHub Actions इसे हर घंटे चलाता है; पोर्टल का "करेंट अफेयर्स" पेज ca.json दिखाता है।
केवल Python की मानक लाइब्रेरी — कुछ इंस्टॉल नहीं करना।"""
import html, json, os, re, sys, urllib.request

CHANNEL = os.environ.get("TG_CHANNEL", "Srksirgeography")
OUT = "ca.json"
KEEP = 1500      # अधिकतम कितनी पुरानी पोस्ट रखें
PAGES = 5        # हर बार नवीनतम ~100 पोस्ट जाँचें

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36", "Accept-Language": "en-US,en;q=0.9"})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = r.read().decode("utf-8", "replace")
        print("जाँच:", url, "→", r.geturl(), "| आकार", len(body), "| पोस्ट-ब्लॉक", body.count("tgme_widget_message_wrap"),
              "| शीर्षक", (re.search(r"<title>(.*?)</title>", body, re.S) or [None, ""])[1][:80])
        return body

def clean(s):
    s = re.sub(r"<br\s*/?>", "\n", s)
    s = re.sub(r"<[^>]+>", "", s)
    return html.unescape(s).strip()

def main():
    try:
        with open(OUT, encoding="utf-8") as f:
            posts = {p["id"]: p for p in json.load(f) if isinstance(p, dict) and "id" in p}
    except Exception:
        posts = {}
    before, found = None, 0
    for _ in range(PAGES):
        url = f"https://t.me/s/{CHANNEL}" + (f"?before={before}" if before else "")
        try:
            page = get(url)
        except Exception as e:
            print("Telegram तक नहीं पहुँच सके:", e)
            break
        blocks = page.split('class="tgme_widget_message_wrap')[1:]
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
            posts[pid] = {"id": pid, "date": d.group(1) if d else "", "text": text[:3000],
                          "docs": docs[:5], "photo": ph.group(1) if ph else "",
                          "url": f"https://t.me/{CHANNEL}/{pid}"}
            found += 1
        if not ids:
            break
        before = min(ids)
    if not found and not posts:
        print("कोई पोस्ट नहीं मिली — ca.json नहीं बदला")
        return
    out = sorted(posts.values(), key=lambda p: p["id"], reverse=True)[:KEEP]
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=0)
    print(f"{found} पोस्ट पढ़ी गईं; ca.json में कुल {len(out)}")

if __name__ == "__main__":
    main()

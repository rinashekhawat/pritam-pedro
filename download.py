import requests
import os
from urllib.parse import quote

# ---- Config ----
PROXY = "socks4://103.149.75.82:1080"
PROXIES = {"http": PROXY, "https": PROXY}
BASE = "http://ftp.ctgfun.com/TV_Series/Pritam%20and%20Pedro/Pritam%20and%20Pedro%20S01%20Hindi%20720p%20WEBRip%20x264%20ESub%20%5BDDN%5D/"

# Saari 6 episodes ki list
EPISODES = [
    "Pritam and Pedro S01E01 Hindi 720p WEBRip x264 ESub [DDN].mp4",
    "Pritam and Pedro S01E02 Hindi 720p WEBRip x264 ESub [DDN].mp4",
    "Pritam and Pedro S01E03 Hindi 720p WEBRip x264 ESub [DDN].mp4",
    "Pritam and Pedro S01E04 Hindi 720p WEBRip x264 ESub [DDN].mp4",
    "Pritam and Pedro S01E05 Hindi 720p WEBRip x264 ESub [DDN].mp4",
    "Pritam and Pedro S01E06 Hindi 720p WEBRip x264 ESub [DDN].mp4",
]

print(f"🎬 Total Episodes to Download: {len(EPISODES)}\n")

for idx, FILENAME in enumerate(EPISODES, start=1):
    URL = BASE + quote(FILENAME)
    print(f"{'='*60}")
    print(f"📥 [{idx}/{len(EPISODES)}] Processing: {FILENAME}")
    
    # Agar file pehle se download ho chuki hai (resume support), toh skip karo
    if os.path.exists(FILENAME):
        print(f"✅ File already exists locally. Skipping download.")
        continue

    # ---- Size check ----
    try:
        # Range header se size check karna zyada reliable hai flaky proxies ke liye
        headers = {"Range": "bytes=0-0"}
        head = requests.get(URL, proxies=PROXIES, headers=headers, timeout=30)
        if 'Content-Range' in head.headers:
            total_size = int(head.headers['Content-Range'].split('/')[-1])
        else:
            total_size = int(head.headers.get('content-length', 0))
        print(f"📦 Size: {total_size / (1024**2):.2f} MB")
    except Exception as e:
        print(f"⚠️ Size check fail: {e}")
        total_size = 0

    # ---- Download ----
    try:
        r = requests.get(URL, proxies=PROXIES, stream=True, timeout=120)
        r.raise_for_status()

        done = 0
        with open(FILENAME, 'wb') as f:
            for chunk in r.iter_content(chunk_size=1024*1024):
                if chunk:
                    f.write(chunk)
                    done += len(chunk)
                    # Har 50MB par progress dikhayein
                    if total_size and done % (50 * 1024 * 1024) < (1024*1024):
                        print(f"   📥 {done/(1024**2):.0f} MB / {total_size/(1024**2):.0f} MB", flush=True)

        final_size = os.path.getsize(FILENAME)
        print(f"✅ Download mukammal: {final_size/(1024**2):.2f} MB")

        # Verify
        if total_size and abs(final_size - total_size) > 1024:
            print(f"❌ Size mismatch! Expected {total_size}, got {final_size}")
            raise SystemExit(1) # Workflow fail kardo agar file adhoori hai
        print("✅ Size verified.\n")
        
    except Exception as e:
        print(f"❌ Error downloading {FILENAME}: {e}")
        print("🛑 Stopping download to prevent incomplete release.")
        raise SystemExit(1)

print(f"{'='*60}")
print("🎉 Saari files successfully download ho gayi hain!")
#!/usr/bin/env python3
"""Small Vivix W1.2 client: upload, send one job, wait, download, log.

vivix.py <folder> up <file>
vivix.py <folder> first <name> <picture-link> <seconds> <720p|1080p|1440p> <prompt.txt> [--go]
vivix.py <folder> ref <name> <links,...> <voice-links,...|-> <voice-seconds> <seconds> <res> <prompt.txt> [--go]
vivix.py <folder> wait
vivix.py <folder> balance

Jobs are printed with their cost and only sent with --go. The folder keeps
jobs.json (the log) and takes/ (the videos). If VIVIX_API_KEY is set it is
used; otherwise the request goes out without a key, for sessions whose proxy
adds it.
"""
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

API = "https://api.vivix.ai/v1"
MODEL = "vivix-w1.2"
RATE = {"720p": 5 / 3, "1080p": 10 / 3, "1440p": 5.0}  # credits per second, 2026-12-22
TYPES = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
         ".webp": "image/webp", ".mp3": "audio/mpeg", ".wav": "audio/wav"}


def api(*args):
    key = os.environ.get("VIVIX_API_KEY")
    cmd = ["curl", "-sS", "-m", "60"]
    if key:
        cmd += ["-H", "@-"]  # read from stdin, so the key is not in the process list
    r = subprocess.run(cmd + list(args), capture_output=True, text=True,
                       input=f"Authorization: Bearer {key}\n" if key else None)
    try:
        d = json.loads(r.stdout)
    except ValueError:
        sys.exit("Unexpected reply: " + (r.stdout + r.stderr)[:500])
    if d.get("code") != 0:
        sys.exit("Vivix error: " + json.dumps(d)[:500])
    return d["data"]


def balance():
    return api(API + "/balance?scope=W")["balances"][0]["available"]


def cost(seconds, res, pictures=0, voice_seconds=0.0):
    c = RATE[res] * seconds
    if pictures:
        c += 5 * max(1, pictures - 4)
    return c + math.ceil(voice_seconds / 5)


def send(name, job, credits, go, jobs, log):
    if name in jobs:
        sys.exit(f"{name} was already sent; use a new name for a retake")
    print(f"{name}: {job['duration']} s at {job['resolution']}, about {credits:.0f} credits")
    if not go:
        print("Not sent. Add --go to send it.")
        return
    before = balance()
    body = json.dumps({"model": MODEL, "jobs": [job]})
    d = api("-X", "POST", API + "/videos/jobs", "-H", "Content-Type: application/json", "-d", body)
    jobs[name] = {"id": d["results"][0]["job_id"], "sent": time.time(), "credits_estimate": round(credits, 1),
                  "balance_before": before, "prompt": job["prompt"]}
    log.write_text(json.dumps(jobs, indent=1))
    print("sent, balance before:", before)


def wait(jobs, log, takes, limit=3000):
    end = time.time() + limit
    while time.time() < end:
        pending = [n for n, j in jobs.items() if not j.get("status")]
        if not pending:
            break
        for n in pending:
            j = jobs[n]
            d = api(f"{API}/videos/jobs/{j['id']}")
            if d["status"] not in ("succeeded", "failed"):
                continue
            j.update(status=d["status"], seconds=round(time.time() - j["sent"]), error=d.get("error"))
            if d["status"] == "succeeded":
                j["url"] = d["video_url"]
                out = takes / f"{n}.mp4"
                r = subprocess.run(["curl", "-sSfL", "-m", "300", "--retry", "3", "-o", str(out), d["video_url"]])
                j["file"] = str(out) if r.returncode == 0 else "DOWNLOAD FAILED"
            log.write_text(json.dumps(jobs, indent=1))
            print(n, j["status"], j["seconds"], "s", j.get("file") or j["error"], flush=True)
        time.sleep(8)
    left = [n for n, j in jobs.items() if not j.get("status")]
    if left:
        print("still rendering, run wait again:", ", ".join(left))
    print("balance:", balance())


def main():
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    go = "--go" in a
    a = [x for x in a if x != "--go"]
    root, cmd, rest = Path(a[0]), a[1], a[2:]
    takes = root / "takes"
    takes.mkdir(parents=True, exist_ok=True)
    log = root / "jobs.json"
    jobs = json.loads(log.read_text()) if log.exists() else {}
    if cmd == "up" and len(rest) == 1:
        f = Path(rest[0])
        mime = TYPES.get(f.suffix.lower()) or sys.exit("Use png, jpg, webp, mp3 or wav")
        kind = "audios" if mime.startswith("audio") else "images"
        print(api("-X", "POST", f"{API}/files/{kind}", "-F", f"file=@{f};type={mime}")["url"])
    elif cmd == "first" and len(rest) == 5:
        name, pic, sec, res, prompt = rest
        job = {"prompt": Path(prompt).read_text().strip(), "duration": int(sec), "aspect_ratio": "16:9",
               "resolution": res, "first_frame_image": pic}
        send(name, job, cost(int(sec), res), go, jobs, log)
    elif cmd == "ref" and len(rest) == 7:
        name, pics, voices, vsec, sec, res, prompt = rest
        pics = pics.split(",")
        job = {"prompt": Path(prompt).read_text().strip(), "duration": int(sec), "aspect_ratio": "16:9",
               "resolution": res, "ref_images": [{"url": u} for u in pics]}
        if voices != "-":
            job["ref_audios"] = [{"url": u} for u in voices.split(",")]
        send(name, job, cost(int(sec), res, len(pics), float(vsec) if voices != "-" else 0), go, jobs, log)
    elif cmd == "wait":
        wait(jobs, log, takes)
    elif cmd == "balance":
        print(balance())
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()

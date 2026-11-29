# For each jobs/<name>.json without out/<name>.*, call Pollinations' free anonymous image API.
# Job: {"prompt": "...", "model": "kontext", "images": ["refs/x.jpg"], "params": {"width": 768, "height": 512}}
import json, os, pathlib, urllib.parse, urllib.request, urllib.error, time
repo = os.environ["GITHUB_REPOSITORY"]
out = pathlib.Path("out"); out.mkdir(exist_ok=True)
for job in sorted(pathlib.Path("jobs").glob("*.json")):
    name = job.stem
    if any(f for f in out.glob(name + ".*") if not f.name.endswith(".error.txt")): continue
    (out / f"{name}.error.txt").unlink(missing_ok=True)
    spec = json.loads(job.read_text())
    q = {**({"model": spec["model"]} if spec.get("model") else {}), "nologo": "true", "private": "true", **spec.get("params", {})}
    if spec.get("images"):
        q["image"] = ",".join(f"https://raw.githubusercontent.com/{repo}/main/{p}" for p in spec["images"])
    url = "https://image.pollinations.ai/prompt/" + urllib.parse.quote(spec["prompt"]) + "?" + urllib.parse.urlencode(q)
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "zolti-scratch/1.0"}), timeout=300) as r:
            ctype, raw = r.headers.get("Content-Type", ""), r.read()
        if not ctype.startswith("image/"): raise RuntimeError(f"{ctype} {raw[:800].decode(errors='replace')}")
        (out / f"{name}.{'png' if 'png' in ctype else 'jpg'}").write_bytes(raw); (out / f"{name}.headers.txt").write_text(str(dict(r.headers))); print("ok", name)
    except urllib.error.HTTPError as e:
        (out / f"{name}.error.txt").write_text(f"{e.code} {e.read()[:2000].decode(errors='replace')}")
    except Exception as e:
        (out / f"{name}.error.txt").write_text(str(e))
    time.sleep(46)  # anonymous limit: one image at a time, 45 s apart

"""Download + unpack the private bundle (voices/ + media/) from a GitHub release of a PRIVATE repo.
python fetch_private.py <dest_dir>     env: GH_TOKEN, PRIVATE_REPO (default ThanaLamth/viral-post---top-comment), PRIVATE_RELEASE (default private-v1)"""
import io, json, os, sys, tarfile, urllib.request

dest = sys.argv[1]
tag = os.environ.get("PRIVATE_RELEASE", "private-v1")
repo = os.environ.get("PRIVATE_REPO", "ThanaLamth/viral-post---top-comment")
hdr = {"Authorization": "Bearer " + os.environ["GH_TOKEN"], "Accept": "application/vnd.github+json"}
rel = json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.github.com/repos/{repo}/releases/tags/{tag}", headers=hdr)))
asset = next(a for a in rel["assets"] if a["name"] == "kimq-private.tar.gz")
req = urllib.request.Request(asset["url"], headers={**hdr, "Accept": "application/octet-stream"})
data = urllib.request.urlopen(req).read()
os.makedirs(dest, exist_ok=True)
tarfile.open(fileobj=io.BytesIO(data), mode="r:gz").extractall(dest, filter="data")
print("private bundle ->", dest, round(len(data) / 1e6, 1), "MB")
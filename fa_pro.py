import re
import requests
from urllib.parse import urljoin, urlparse
from pathlib import Path

HEADERS = { 
    'Referer': 'https://fontawesome.com',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}
API_URL = "https://api.github.com/repos/FortAwesome/Font-Awesome/releases/latest"

def get_latest_version():
    res = requests.get(API_URL)
    res.raise_for_status()
    data = res.json()
    return data.get("tag_name")

def fetch(url, out_path="all.css"):
    response = requests.get(url, headers=HEADERS)
    response.raise_for_status()
    
    with open(out_path, "wb") as out_file:
        out_file.write(response.content)

def main():
    version = get_latest_version()
    print(f"Latest Font Awesome Pro version: {version}")

    css_files = [
        "all.css", "solid.css", "regular.css", "light.css", "thin.css",
        "duotone.css", "duotone-regular.css", "duotone-light.css", "duotone-thin.css",
        "sharp-solid.css", "sharp-regular.css", "sharp-light.css", "sharp-thin.css",
        "sharp-duotone-solid.css", "sharp-duotone-regular.css", "sharp-duotone-light.css", "sharp-duotone-thin.css",
        "brands.css", "chisel-regular.css", "etch-solid.css", "graphite-thin.css",
        "jelly-regular.css", "jelly-duo-regular.css", "jelly-fill-regular.css",
        "mosaic-solid.css", "notdog-solid.css", "notdog-duo-solid.css", "pixel-regular.css",
        "slab-regular.css", "slab-press-regular.css", "slab-duo-regular.css", "slab-press-duo-regular.css",
        "thumbprint-light.css", "utility-semibold.css", "utility-fill-semibold.css", "utility-duo-semibold.css",
        "vellum-solid.css", "whiteboard-semibold.css"
    ]

    fetched_urls = set()

    for css_file in css_files:
        base_url = f"https://site-assets.fontawesome.com/releases/v{version}/css/{css_file}"
        base_path = Path(f"css/{css_file}")
        
        base_path.parent.mkdir(parents=True, exist_ok=True)
        print(f"\n[{css_file}] Fetching {base_url} to {base_path}...")
        
        try:
            fetch(base_url, base_path)
        except Exception as e:
            print(f"  -> Failed to fetch {css_file}: {e}")
            continue

        with open(base_path, "r", encoding="utf-8") as f:
            content = f.read()

        urls = re.findall(r'url\((.*?)\)', content)
        for u in set(urls):
            u = u.strip('"\'')
            
            # Skip inline data URIs
            if u.startswith('data:'):
                continue
                
            fetch_url = urljoin(base_url, u)
            if fetch_url in fetched_urls:
                continue
                
            # Dynamically handle absolute http(s) URL
            if u.startswith('http://') or u.startswith('https://') or u.startswith('//'):
                filename = Path(urlparse(fetch_url).path).name
                out_path = base_path.parent / filename
            # Dynamically handle relative path (eg. css/../webfonts -> webfonts)
            else:
                out_path = (base_path.parent / u).resolve().relative_to(Path.cwd())
                
            out_path.parent.mkdir(parents=True, exist_ok=True)
            
            if not out_path.exists():
                print(f"  -> Fetching asset {fetch_url}...")
                try:
                    fetch(fetch_url, out_path)
                except Exception as e:
                    print(f"  -> Failed to fetch asset: {e}")
                    
            fetched_urls.add(fetch_url)

if __name__ == "__main__":
    main()
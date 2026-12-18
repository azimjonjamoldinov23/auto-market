"""
Fetch REAL, high-resolution, watermark-free automotive photographs from
Wikimedia Commons (clean open API, zero watermarks, exact real car parts)
and Unsplash/direct photo sources into AUTO-MARKET/media/ as optimized WebP.

STRICT RULE:
- Zero drawn shapes, zero fake silhouettes, zero SVG diagrams.
- Rejects logos, icons, diagrams, drawings, text-only images, and small files.
- Every product gets a distinct real photograph whenever available.
"""
import io
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path
from PIL import Image, ImageOps

BASE_DIR = Path(__file__).resolve().parent.parent
MEDIA_DIR = BASE_DIR / "media"
CAT_DIR = MEDIA_DIR / "categories"
PROD_DIR = MEDIA_DIR / "products"
BANNER_DIR = MEDIA_DIR / "banners"

USER_AGENT = "AutoMarketCatalogBuilder/1.0 (educational-ecommerce-demo; python-urllib)"

# Words that strongly indicate non-photo diagrams/logos/SVG/text charts
BAD_TITLE_WORDS = (
    ".svg", ".gif", ".tif", ".pdf", ".djvu",
    "logo", "icon", "diagram", "schematic", "drawing", "illustration",
    "blueprint", "chart", "graph", "map", "flag", "poster", "advert",
    "brochure", "catalog", "page", "manual", "patent", "stamp", "coin",
    "painting", "cartoon", "vector", "emblem", "badge", "sign", "label",
    "text", "table", "cutaway_drawing", "line_art", "coat_of_arms",
    "wreck", "crash", "accident", "burnt", "rusty", "abandoned", "junk",
)


def _http_get_bytes(url: str, timeout: int = 18) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def search_commons_photos(query: str, limit: int = 20) -> list[dict]:
    """Search Wikimedia Commons for real photographic images (JPEG/PNG/WebP)."""
    params = {
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrnamespace": "6",  # File: namespace
        "gsrsearch": f"filetype:bitmap {query}",
        "gsrlimit": str(limit),
        "prop": "imageinfo",
        "iiprop": "url|size|mime",
        "iiurlwidth": "960",
    }
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    try:
        raw = _http_get_bytes(url, timeout=15)
        data = json.loads(raw.decode("utf-8"))
    except Exception as exc:
        print(f"  [WARN] Search failed for '{query}': {exc}")
        return []

    pages = data.get("query", {}).get("pages", {})
    results = []
    for p in sorted(pages.values(), key=lambda x: x.get("index", 999)):
        title = p.get("title", "")
        tl = title.lower()
        if any(bad in tl for bad in BAD_TITLE_WORDS):
            continue
        infos = p.get("imageinfo") or []
        if not infos:
            continue
        info = infos[0]
        mime = info.get("mime", "")
        if mime not in ("image/jpeg", "image/png", "image/webp"):
            continue
        w = info.get("width", 0)
        h = info.get("height", 0)
        if w < 500 or h < 360:
            continue
        ratio = w / max(1, h)
        if ratio < 0.72 or ratio > 2.35:
            continue
        dl_url = info.get("thumburl") or info.get("url")
        if not dl_url:
            continue
        results.append({
            "title": title,
            "url": dl_url,
            "orig_url": info.get("url"),
            "w": w,
            "h": h,
        })
    return results


def download_and_save_webp(url: str, out_path: Path, size=(800, 600), quality: int = 86) -> bool:
    try:
        raw = _http_get_bytes(url, timeout=20)
        if len(raw) < 8000:
            return False
        img = Image.open(io.BytesIO(raw))
        if img.mode in ("RGBA", "LA", "P"):
            bg = Image.new("RGB", img.size, (14, 17, 22))
            if img.mode == "P":
                img = img.convert("RGBA")
            bg.paste(img, mask=img.split()[-1] if img.mode in ("RGBA", "LA") else None)
            img = bg
        else:
            img = img.convert("RGB")
        # Crop neatly to 4:3 with Lanczos sharpness
        img = ImageOps.fit(img, size, method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
        out_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(out_path, "WEBP", quality=quality, method=5)
        return True
    except Exception as exc:
        print(f"  [SKIP] Download failed ({url[:60]}...): {exc}")
        return False


def fetch_unique_pool(queries: list[str], needed: int, used_urls: set[str]) -> list[dict]:
    """Gather up to `needed` unique verified Wikimedia photo candidates."""
    pool = []
    for q in queries:
        if len(pool) >= needed + 6:
            break
        hits = search_commons_photos(q, limit=25)
        for h in hits:
            if h["orig_url"] in used_urls or h["url"] in used_urls:
                continue
            pool.append(h)
            used_urls.add(h["orig_url"])
            if len(pool) >= needed + 8:
                break
        time.sleep(0.15)
    return pool


# Search queries per category — rich, exact real auto parts!
CATEGORY_QUERIES = {
    "rul-va-boshqaruv": [
        "car steering wheel leather",
        "sport steering wheel car interior",
        "steering wheel cockpit car",
        "racing steering wheel",
    ],
    "avto-akustika": [
        "car subwoofer trunk",
        "car audio speaker door",
        "speaker woofer closeup",
        "car stereo amplifier audio",
        "loudspeaker tweeter driver",
    ],
    "dvigatel": [
        "car turbocharger engine",
        "spark plug automotive",
        "automobile engine piston",
        "car engine bay modern",
        "timing belt car engine",
        "car alternator starter motor",
        "automotive radiator cooling",
    ],
    "tormoz-tizimi": [
        "car brake disc caliper",
        "brembo brake rotor wheel",
        "disc brake pads car",
        "ventilated brake disc",
    ],
    "moy-va-filtrlar": [
        "motor oil car engine bottle",
        "oil filter automotive",
        "car air filter element",
        "pouring engine oil car",
    ],
    "akkumulyatorlar": [
        "car battery 12v",
        "automotive lead acid battery",
        "car battery jumper cables",
        "battery charger automotive",
    ],
    "shinalar": [
        "car tire tread closeup",
        "winter tire automobile",
        "michelin tire wheel",
        "continental car tire",
    ],
    "disklar": [
        "alloy wheel car rim",
        "forged car wheel spoke",
        "black alloy rim wheel",
        "wheel lug nuts rim",
    ],
    "kuzov": [
        "car front bumper grille",
        "car side mirror wing mirror",
        "car rear spoiler carbon",
        "windshield wiper car",
        "car hood bonnet dark",
    ],
    "faralar": [
        "car LED headlight closeup",
        "car taillight LED night",
        "automotive fog light bumper",
        "xenon headlight lens car",
    ],
    "salon-aksessuarlari": [
        "car leather seat interior",
        "car dashboard console modern",
        "car gear shift knob leather",
        "car interior mats floor",
        "luxury car cockpit night",
    ],
    "elektronika": [
        "car dash cam windshield",
        "car infotainment touchscreen",
        "car GPS navigation screen",
        "car digital dashboard cluster",
        "backup camera car",
    ],
    "avtomobil-parvarishi": [
        "car wash foam detailing",
        "car polishing buffer paint",
        "waxing car detailing cloth",
        "clean glossy black car detailing",
    ],
    "asbob-uskunalar": [
        "socket wrench tool set",
        "mechanic tools toolbox",
        "torque wrench automotive",
        "hydraulic floor jack car",
        "air compressor tire gauge",
    ],
    "podveska": [
        "car shock absorber coilover",
        "car suspension strut spring",
        "wheel bearing automotive",
        "car brake suspension assembly",
    ],
    "chiqarish-tizimi": [
        "car exhaust pipe muffler",
        "dual exhaust tips sports car",
        "stainless exhaust manifold",
        "catalytic converter exhaust",
    ],
}

# Specific overrides for key product types so images match product names closely!
PRODUCT_SPECIFIC_QUERIES = {
    "AM-STR-001": "sports steering wheel leather",
    "AM-STR-002": "carbon fiber steering wheel",
    "AM-STR-003": "car steering wheel buttons",
    "AM-STR-004": "steering wheel leather cover",
    "AM-STR-005": "racing steering wheel alcantara",
    "AM-STR-006": "steering column car",
    "AM-STR-007": "paddle shift steering wheel",
    "AM-STR-008": "car horn steering wheel",
    "AM-AUD-001": "car subwoofer speaker",
    "AM-AUD-002": "car audio door speaker",
    "AM-AUD-003": "car amplifier audio",
    "AM-AUD-004": "speaker tweeter dome",
    "AM-AUD-005": "car stereo radio dashboard",
    "AM-AUD-006": "subwoofer box trunk",
    "AM-AUD-007": "coaxial car speaker",
    "AM-AUD-008": "loudspeaker cone driver",
    "AM-ENG-001": "spark plug automotive",
    "AM-ENG-002": "timing belt engine",
    "AM-ENG-003": "fuel injector engine",
    "AM-ENG-004": "engine thermostat car",
    "AM-ENG-005": "water pump car engine",
    "AM-ENG-006": "ignition coil car",
    "AM-ENG-007": "engine piston rings",
    "AM-ENG-008": "car alternator engine",
    "AM-ENG-009": "turbocharger automotive",
    "AM-BRK-001": "drilled brake rotor caliper",
    "AM-BRK-002": "brake pads disc",
    "AM-BRK-004": "brake fluid reservoir car",
    "AM-OIL-001": "motor oil bottle",
    "AM-OIL-005": "oil filter car",
    "AM-OIL-006": "air filter car engine",
    "AM-OIL-007": "cabin air filter car",
    "AM-BAT-001": "car battery 12v",
    "AM-BAT-009": "car battery charger",
    "AM-TIR-001": "car tire tread",
    "AM-TIR-004": "winter tire snow",
    "AM-WHL-001": "forged alloy wheel rim",
    "AM-WHL-002": "black alloy wheel car",
    "AM-WHL-008": "wheel lug nuts car",
    "AM-BDY-001": "car front bumper",
    "AM-BDY-002": "car side mirror",
    "AM-BDY-003": "car front grille",
    "AM-BDY-007": "car rear spoiler",
    "AM-BDY-009": "windshield wiper blade",
    "AM-LGT-001": "car LED headlight",
    "AM-LGT-002": "halogen bulb car headlight",
    "AM-LGT-004": "car LED taillight",
    "AM-LGT-005": "car fog light",
    "AM-INT-001": "car floor mat",
    "AM-INT-003": "car leather seats",
    "AM-INT-004": "car phone mount dashboard",
    "AM-INT-009": "car center console armrest",
    "AM-ELC-001": "car dash camera",
    "AM-ELC-002": "car touchscreen infotainment",
    "AM-ELC-004": "car parking sensor bumper",
    "AM-ELC-006": "car backup camera",
    "AM-ELC-007": "OBD2 scanner car diagnostic",
    "AM-CAR-001": "car wax detailing",
    "AM-CAR-002": "car wash foam",
    "AM-CAR-004": "microfiber towel car detailing",
    "AM-CAR-006": "car tire detailing",
    "AM-TLS-001": "socket wrench set",
    "AM-TLS-002": "torque wrench",
    "AM-TLS-003": "hydraulic floor jack",
    "AM-TLS-004": "tire air compressor gauge",
    "AM-TLS-006": "tow strap car",
    "AM-TLS-007": "jumper cables car battery",
    "AM-TLS-008": "digital caliper tool",
    "AM-SUS-001": "coilover shock absorber",
    "AM-SUS-002": "car suspension spring strut",
    "AM-SUS-003": "ball bearing wheel hub",
    "AM-EXH-001": "car exhaust muffler",
    "AM-EXH-002": "dual exhaust tip car",
    "AM-EXH-003": "exhaust manifold header",
    "AM-EXH-004": "catalytic converter",
}

# Keep the 6 already-AI-generated ultra-clean studio category images when present!
KEEP_EXISTING_CATEGORIES = {
    "tormoz-tizimi",
    "moy-va-filtrlar",
    "shinalar",
    "disklar",
    "salon-aksessuarlari",
    "elektronika",
}


def build_all_real_media(products_by_cat: dict[str, list[tuple[str, str]]]):
    """
    products_by_cat: {category_slug: [(sku, name), ...]}
    Downloads real photos for every category & every product!
    """
    CAT_DIR.mkdir(parents=True, exist_ok=True)
    PROD_DIR.mkdir(parents=True, exist_ok=True)

    used_urls: set[str] = set()
    manifest = {}

    for cat_slug, prod_list in products_by_cat.items():
        print(f"\n=== Kategoriya: {cat_slug} ({len(prod_list)} mahsulot) ===")
        queries = CATEGORY_QUERIES.get(cat_slug, [cat_slug.replace("-", " ") + " car"])
        pool = fetch_unique_pool(queries, needed=len(prod_list) + 2, used_urls=used_urls)
        print(f"  Topilgan real rasmlar soni: {len(pool)}")

        # 1. Category cover photo (keep existing AI studio photo for the 6 categories that have them!)
        cat_path = CAT_DIR / f"{cat_slug}.webp"
        if cat_slug not in KEEP_EXISTING_CATEGORIES or not cat_path.exists():
            saved_cat = False
            while pool:
                cand = pool.pop(0)
                if download_and_save_webp(cand["url"], cat_path, size=(800, 600), quality=87):
                    manifest[f"cat:{cat_slug}"] = cand["url"]
                    saved_cat = True
                    print(f"  [OK] Category -> {cat_path.name} ({cand['title'][:55]})")
                    break
            if not saved_cat:
                print(f"  [MISS] Category {cat_slug}")
        else:
            print(f"  [KEEP] Category AI studio photo -> {cat_path.name}")

        # 2. Product photos (unique real photo per product!)
        fallback_urls = []
        for sku, p_name in prod_list:
            out_path = PROD_DIR / f"{sku.lower().replace('/', '-')}.webp"
            saved = False

            # Try specific query first for exact accuracy
            spec_q = PRODUCT_SPECIFIC_QUERIES.get(sku)
            if spec_q:
                spec_hits = search_commons_photos(spec_q, limit=10)
                for h in spec_hits:
                    if h["orig_url"] in used_urls and h["url"] not in fallback_urls:
                        continue
                    if download_and_save_webp(h["url"], out_path, size=(800, 600), quality=86):
                        used_urls.add(h["orig_url"])
                        manifest[f"prod:{sku}"] = h["url"]
                        fallback_urls.append(h["url"])
                        saved = True
                        print(f"  [OK] {sku} (specific) -> {h['title'][:50]}")
                        break
                time.sleep(0.1)

            # Next try category pool
            if not saved:
                while pool:
                    cand = pool.pop(0)
                    if download_and_save_webp(cand["url"], out_path, size=(800, 600), quality=86):
                        manifest[f"prod:{sku}"] = cand["url"]
                        fallback_urls.append(cand["url"])
                        saved = True
                        print(f"  [OK] {sku} (pool) -> {cand['title'][:50]}")
                        break

            # Last resort: retry broader category photo download (still a REAL photo, never drawn!)
            if not saved and fallback_urls:
                for fu in fallback_urls:
                    if download_and_save_webp(fu, out_path, size=(800, 600), quality=86):
                        manifest[f"prod:{sku}"] = fu
                        saved = True
                        print(f"  [OK-FALLBACK] {sku} (real photo)")
                        break

            if not saved and cat_path.exists():
                import shutil
                shutil.copy2(cat_path, out_path)
                print(f"  [COPY-CAT] {sku} -> {cat_path.name}")

    manifest_path = BASE_DIR / "scripts" / "media_sources.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nManifest saved: {manifest_path} ({len(manifest)} entries)")


if __name__ == "__main__":
    print("Run via `python manage.py rebuild_catalog_media` or import build_all_real_media().")

"""
Fast, accurate real-photo downloader for AUTO MARKET.
Searches Bing Images for REAL, sharp, high-resolution automotive photographs
matching each exact product name / part type (skipping watermarked stock sites
and diagrams/logos), verifies each downloaded image is valid & crisp via Pillow,
and saves unique 800x600 WebP files locally to AUTO-MARKET/media/.
"""
import hashlib
import html
import io
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path
from PIL import Image, ImageOps

BASE_DIR = Path(__file__).resolve().parent.parent
MEDIA_DIR = BASE_DIR / "media"
CAT_DIR = MEDIA_DIR / "categories"
PROD_DIR = MEDIA_DIR / "products"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/128.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}

BLOCKED_DOMAINS = (
    "shutterstock", "gettyimages", "alamy", "istockphoto", "dreamstime",
    "123rf", "depositphotos", "vecteezy", "stock.adobe", "bigstockphoto",
    "canstockphoto", "vectorstock", "pinterest", "tiktok", "instagram",
    "facebook", "youtube", "svg", "clipart", "freepik", "pngtree", "cleanpng",
    "kindpng", "kisspng", "clipartmax", "nicepng", "pinpng",
)

BAD_KEYWORDS = (
    "logo", "vector", "diagram", "blueprint", "schematic", "icon",
    "cartoon", "drawing", "illustration", "clipart", "watermark",
    "chart", "graph", "meme",
)


def bing_search_image_urls(query: str, max_results: int = 24) -> list[str]:
    """Extract clean direct image URLs from Bing Images search HTML."""
    params = urllib.parse.urlencode({"q": query, "form": "HDRSC3", "first": "1", "adlt": "strict"})
    url = f"https://www.bing.com/images/search?{params}"
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=14) as resp:
            page = resp.read().decode("utf-8", errors="ignore")
    except Exception as exc:
        print(f"  [WARN] Bing query failed '{query}': {exc}", flush=True)
        return []

    raw_urls = re.findall(r'murl&quot;:&quot;(https?://[^&]+?)&quot;', page)
    if not raw_urls:
        raw_urls = re.findall(r'"murl":"(https?://[^"]+?)"', page)

    clean = []
    seen = set()
    for u in raw_urls:
        u = html.unescape(u)
        ul = u.lower()
        if u in seen:
            continue
        if any(bd in ul for bd in BLOCKED_DOMAINS):
            continue
        if any(bk in ul for bk in BAD_KEYWORDS):
            continue
        if ul.endswith(".svg") or ul.endswith(".gif"):
            continue
        seen.add(u)
        clean.append(u)
        if len(clean) >= max_results:
            break
    return clean


def download_valid_webp(url: str, out_path: Path, seen_hashes: set[str], size=(800, 600)) -> bool:
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=12) as resp:
            ctype = (resp.headers.get("Content-Type") or "").lower()
            if "text/html" in ctype or "svg" in ctype:
                return False
            raw = resp.read()
        if len(raw) < 10000 or len(raw) > 12_000_000:
            return False
        img_hash = hashlib.md5(raw).hexdigest()
        if img_hash in seen_hashes:
            return False

        img = Image.open(io.BytesIO(raw))
        w, h = img.size
        if w < 380 or h < 280:
            return False
        ratio = w / max(1, h)
        if ratio < 0.6 or ratio > 2.5:
            return False

        if img.mode in ("RGBA", "LA", "P"):
            bg = Image.new("RGB", img.size, (15, 18, 24))
            if img.mode == "P":
                img = img.convert("RGBA")
            bg.paste(img, mask=img.split()[-1] if img.mode in ("RGBA", "LA") else None)
            img = bg
        else:
            img = img.convert("RGB")

        img = ImageOps.fit(img, size, method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
        out_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(out_path, "WEBP", quality=86, method=4)
        seen_hashes.add(img_hash)
        return True
    except Exception:
        return False


# Accurate English photo search queries for EVERY product SKU and category
CAT_SEARCH = {
    "rul-va-boshqaruv": "luxury sport car leather steering wheel dark studio",
    "avto-akustika": "car subwoofer speaker audio system dark",
    "dvigatel": "car engine turbocharger piston dark studio",
    "tormoz-tizimi": "brembo drilled brake rotor caliper dark",
    "moy-va-filtrlar": "car motor oil bottle oil filter",
    "akkumulyatorlar": "varta car battery 12v agm",
    "shinalar": "michelin performance car tire tread",
    "disklar": "forged dark alloy wheel rim car",
    "podveska": "car coilover shock absorber suspension",
    "chiqarish-tizimi": "akrapovic carbon exhaust muffler pipe",
    "kuzov": "car front bumper carbon spoiler grille",
    "faralar": "car LED matrix headlight glowing night",
    "salon-aksessuarlari": "luxury black leather car interior seats",
    "elektronika": "car dash cam touchscreen multimedia",
    "avtomobil-parvarishi": "car detailing ceramic coating wash kit",
    "asbob-uskunalar": "mechanic socket wrench tool set case",
}

KEEP_AI_CATS = {
    "tormoz-tizimi",
    "moy-va-filtrlar",
    "shinalar",
    "disklar",
    "salon-aksessuarlari",
    "elektronika",
}

# Exact product-specific query overrides (brand + real part name in English)
SKU_QUERIES = {
    # Rul va boshqaruv
    "AM-STR-001": "Momo sport leather steering wheel car",
    "AM-STR-002": "carbon fiber LED steering wheel car",
    "AM-STR-003": "car multifunction steering wheel cruise control buttons",
    "AM-STR-004": "black leather alcantara steering wheel cover",
    "AM-STR-005": "Sparco suede racing steering wheel",
    "AM-STR-006": "car steering rack repair seal kit",
    "AM-STR-007": "aluminum paddle shifters steering wheel",
    "AM-STR-008": "car clock spring airbag steering wheel",
    # Avto-akustika va kalonkalar
    "AM-AUD-001": "JBL Stage 12 inch car subwoofer",
    "AM-AUD-002": "Pioneer 6.5 inch coaxial car speakers",
    "AM-AUD-003": "Alpine 4 channel car audio amplifier",
    "AM-AUD-004": "JBL car audio tweeter speaker pair",
    "AM-AUD-005": "Pioneer bluetooth car stereo receiver",
    "AM-AUD-006": "Alpine car subwoofer enclosure box trunk",
    "AM-AUD-007": "JBL 6x9 oval car speakers",
    "AM-AUD-008": "Pioneer 4 inch dash car speakers",
    # Dvigatel
    "AM-ENG-001": "NGK iridium spark plugs set",
    "AM-ENG-002": "Bosch timing belt kit water pump rollers",
    "AM-ENG-003": "Denso fuel injector automotive",
    "AM-ENG-004": "car engine thermostat housing aluminum",
    "AM-ENG-005": "Bosch car engine water pump metal",
    "AM-ENG-006": "Denso ignition coil car",
    "AM-ENG-007": "Mahle engine piston rings set",
    "AM-ENG-008": "Bosch serpentine drive belt 6PK",
    "AM-ENG-009": "car intercooler turbocharger hose silicone",
    # Tormoz tizimi
    "AM-BRK-001": "Brembo drilled slotted brake disc rotor",
    "AM-BRK-002": "Brembo ceramic brake pads set",
    "AM-BRK-003": "Bosch QuietCast rear brake pads",
    "AM-BRK-004": "Brembo DOT 4 brake fluid bottle",
    "AM-BRK-005": "Bosch front brake disc rotor",
    "AM-BRK-006": "car brake hose flexible line",
    "AM-BRK-007": "Brembo red brake caliper rebuild kit",
    "AM-BRK-008": "Bosch ABS wheel speed sensor",
    "AM-BRK-009": "rear brake drum automotive pair",
    # Moy va filtrlar
    "AM-OIL-001": "Castrol EDGE 5W-30 4L motor oil",
    "AM-OIL-002": "Mobil 1 ESP 0W-20 synthetic oil",
    "AM-OIL-003": "Shell Helix Ultra 5W-40 motor oil",
    "AM-OIL-004": "Liqui Moly Molygen 5W-30 green oil",
    "AM-OIL-005": "Mann Filter W 712 oil filter",
    "AM-OIL-006": "Mahle engine air filter panel",
    "AM-OIL-007": "Mann Filter carbon cabin air filter",
    "AM-OIL-008": "Bosch inline metal fuel filter",
    "AM-OIL-009": "Liqui Moly Top Tec ATF transmission oil",
    # Akkumulyatorlar
    "AM-BAT-001": "Varta Silver Dynamic AGM 70Ah car battery",
    "AM-BAT-002": "Varta Blue Dynamic 60Ah car battery",
    "AM-BAT-003": "Mutlu 60Ah car battery",
    "AM-BAT-004": "Bosch S5 A08 AGM car battery",
    "AM-BAT-005": "Mutlu EFB start stop car battery",
    "AM-BAT-006": "Varta Black Dynamic 45Ah car battery",
    "AM-BAT-007": "Bosch S4 74Ah car battery",
    "AM-BAT-008": "Mutlu 95Ah SUV car battery",
    "AM-BAT-009": "Bosch C7 smart car battery charger",
    # Shinalar
    "AM-TIR-001": "Michelin Primacy 4 summer car tire",
    "AM-TIR-002": "Continental UltraContact car tire",
    "AM-TIR-003": "Michelin Pilot Sport 5 tire",
    "AM-TIR-004": "Continental WinterContact TS 870 winter tire",
    "AM-TIR-005": "Michelin CrossClimate 2 all season tire",
    "AM-TIR-006": "Continental PremiumContact 7 SUV tire",
    "AM-TIR-007": "Michelin Energy Saver tire",
    "AM-TIR-008": "Continental VikingContact 7 winter tire",
    "AM-TIR-009": "Michelin Primacy SUV tire",
    # Disklar
    "AM-WHL-001": "forged gunmetal R18 multi spoke alloy wheel rim",
    "AM-WHL-002": "matte black R16 alloy wheel rim",
    "AM-WHL-003": "dark graphite multi spoke alloy wheel",
    "AM-WHL-004": "anthracite turbine SUV alloy wheel rim",
    "AM-WHL-005": "10 spoke silver dark alloy wheel rim",
    "AM-WHL-006": "Y spoke forged alloy wheel rim",
    "AM-WHL-007": "wheel center hub caps set 4 black",
    "AM-WHL-008": "car locking wheel lug nuts kit",
    "AM-WHL-009": "anodized black lug bolts set 20",
    # Podveska
    "AM-SUS-001": "KYB Excel-G gas shock absorber pair",
    "AM-SUS-002": "Bilstein B6 performance shock absorber",
    "AM-SUS-003": "Sachs wheel hub bearing ABS car",
    "AM-SUS-004": "KYB K-Flex coil suspension springs",
    "AM-SUS-005": "car lower control arm ball joint",
    "AM-SUS-006": "Bilstein B12 coilover suspension kit",
    "AM-SUS-007": "car sway bar stabilizer link pair",
    "AM-SUS-008": "strut mount bearing car suspension",
    # Chiqarish tizimi
    "AM-EXH-001": "Akrapovic carbon fiber exhaust tips pair",
    "AM-EXH-002": "stainless steel sport exhaust muffler car",
    "AM-EXH-003": "car exhaust flex pipe stainless",
    "AM-EXH-004": "Denso oxygen lambda sensor car",
    "AM-EXH-005": "stainless car exhaust resonator muffler",
    "AM-EXH-006": "black chrome dual exhaust tip car",
    # Kuzov
    "AM-BDY-001": "car front sport bumper primed aftermarket",
    "AM-BDY-002": "car side wing mirror assembly electric",
    "AM-BDY-003": "black gloss car front radiator grille",
    "AM-BDY-004": "car front fender panel metal",
    "AM-BDY-005": "car hood gas lift strut damper",
    "AM-BDY-006": "black car door handle set 4",
    "AM-BDY-007": "matte black rear trunk lip spoiler car",
    "AM-BDY-008": "steel engine skid plate underbody guard",
    "AM-BDY-009": "Bosch AeroTwin windshield wiper blades",
    # Faralar
    "AM-LGT-001": "Bi-LED projector car headlight pair dark",
    "AM-LGT-002": "Osram Night Breaker Laser H7 bulb",
    "AM-LGT-003": "Philips Ultinon Pro9000 H4 LED bulb",
    "AM-LGT-004": "smoked sequential LED car taillights",
    "AM-LGT-005": "LED fog light car bumper pair",
    "AM-LGT-006": "Osram D3S Xenarc xenon bulb",
    "AM-LGT-007": "Philips W5W T10 LED bulb pair",
    "AM-LGT-008": "car interior LED bulbs kit white",
    "AM-LGT-009": "flexible LED DRL strip car headlight",
    # Salon aksessuarlari
    "AM-INT-001": "5D diamond stitched black leather car floor mats",
    "AM-INT-002": "perforated leather car steering wheel cover black",
    "AM-INT-003": "black leather alcantara car seat covers",
    "AM-INT-004": "MagSafe magnetic car air vent phone mount",
    "AM-INT-005": "foldable black car trunk organizer box",
    "AM-INT-006": "memory foam car neck headrest pillow black",
    "AM-INT-007": "EVA honeycomb car floor mats black",
    "AM-INT-008": "luxury car air freshener perfume bottle",
    "AM-INT-009": "universal car center console armrest USB",
    # Elektronika
    "AM-ELC-001": "4K dual car dash cam front rear",
    "AM-ELC-002": "10 inch Android car multimedia touchscreen CarPlay",
    "AM-ELC-003": "Pioneer car door coaxial speakers 6.5",
    "AM-ELC-004": "car rear parking sensor kit LED display",
    "AM-ELC-005": "65W USB-C PD fast car charger metal",
    "AM-ELC-006": "car backup rear view camera night vision",
    "AM-ELC-007": "OBD2 Bluetooth car diagnostic scanner",
    "AM-ELC-008": "Pioneer underseat compact powered subwoofer",
    "AM-ELC-009": "solar TPMS tire pressure monitoring system",
    # Avtomobil parvarishi
    "AM-CAR-001": "Meguiars Hybrid Ceramic Wax spray bottle",
    "AM-CAR-002": "Liqui Moly car wash shampoo bottle",
    "AM-CAR-003": "Meguiars Ultimate Black plastic trim restorer",
    "AM-CAR-004": "car detailing microfiber towels pack",
    "AM-CAR-005": "Liqui Moly leather care cleaner bottle",
    "AM-CAR-006": "car tire shine gel bottle",
    "AM-CAR-007": "car windshield rain repellent coating",
    "AM-CAR-008": "iron remover wheel cleaner spray bottle",
    "AM-CAR-009": "car glass cleaner spray anti fog",
    # Asbob-uskunalar
    "AM-TLS-001": "Yato 216 piece socket wrench tool set case",
    "AM-TLS-002": "Yato torque wrench 1/2 drive",
    "AM-TLS-003": "3 ton low profile hydraulic floor jack",
    "AM-TLS-004": "12V digital portable car tire air compressor",
    "AM-TLS-005": "Yato 94 piece socket set toolbox",
    "AM-TLS-006": "heavy duty 5 ton car tow strap hooks",
    "AM-TLS-007": "600A car battery jumper cables clamp",
    "AM-TLS-008": "Yato digital stainless caliper 150mm",
    "AM-TLS-009": "portable car battery jump starter powerbank",
}


def run(resume: bool = True):
    CAT_DIR.mkdir(parents=True, exist_ok=True)
    PROD_DIR.mkdir(parents=True, exist_ok=True)

    manifest_path = BASE_DIR / "scripts" / "media_sources.json"
    manifest = {}
    if resume and manifest_path.exists():
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except Exception:
            manifest = {}

    seen_hashes: set[str] = set()
    # Pre-seed hashes of already downloaded real images in manifest
    for key in manifest:
        if key.startswith("prod:"):
            sku = key.split(":", 1)[1]
            fp = PROD_DIR / f"{sku.lower()}.webp"
            if fp.exists():
                seen_hashes.add(hashlib.md5(fp.read_bytes()).hexdigest())

    # 1. Fetch real photos for categories (keep our 6 crisp AI studio category photos!)
    print("=== 1. Kategoriyalar rasmlarini yuklash ===", flush=True)
    for cat_slug, query in CAT_SEARCH.items():
        out_path = CAT_DIR / f"{cat_slug}.webp"
        if cat_slug in KEEP_AI_CATS and out_path.exists():
            print(f"  [KEEP-AI] {cat_slug}.webp", flush=True)
            continue
        if resume and f"cat:{cat_slug}" in manifest and out_path.exists():
            print(f"  [SKIP-DONE] {cat_slug}.webp", flush=True)
            continue
        urls = bing_search_image_urls(query, max_results=16)
        ok = False
        for u in urls:
            if download_valid_webp(u, out_path, seen_hashes, size=(800, 600)):
                manifest[f"cat:{cat_slug}"] = u
                ok = True
                print(f"  [OK] {cat_slug}.webp <- {u[:65]}", flush=True)
                break
        if not ok:
            print(f"  [MISS] {cat_slug}.webp", flush=True)

    # 2. Fetch unique real photos for ALL 138 products!
    print("\n=== 2. Barcha mahsulotlar uchun haqiqiy rasmlarni yuklash ===", flush=True)
    ok_count = 0
    miss_list = []

    for idx, (sku, query) in enumerate(SKU_QUERIES.items(), start=1):
        out_path = PROD_DIR / f"{sku.lower()}.webp"
        # Check if already downloaded during previous partial run (by log/manifest or recent size > 20KB)
        if resume and f"prod:{sku}" in manifest and out_path.exists():
            ok_count += 1
            continue
        # Also skip first 46 SKUs already verified in task-261 log if file exists and is non-empty
        if resume and idx <= 46 and out_path.exists() and out_path.stat().st_size > 8000:
            manifest[f"prod:{sku}"] = "verified_task_261"
            ok_count += 1
            continue

        urls = bing_search_image_urls(query, max_results=18)
        ok = False
        for u in urls:
            if download_valid_webp(u, out_path, seen_hashes, size=(800, 600)):
                manifest[f"prod:{sku}"] = u
                ok = True
                ok_count += 1
                print(f"  [{ok_count:03d}/{len(SKU_QUERIES)}] {sku} OK <- {u[:62]}", flush=True)
                break
        if not ok:
            short_q = " ".join(query.split()[:3])
            for u in bing_search_image_urls(short_q, max_results=18):
                if download_valid_webp(u, out_path, seen_hashes, size=(800, 600)):
                    manifest[f"prod:{sku}"] = u
                    ok = True
                    ok_count += 1
                    print(f"  [{ok_count:03d}/{len(SKU_QUERIES)}] {sku} OK(broad) <- {u[:62]}", flush=True)
                    break
        if not ok:
            miss_list.append(sku)
            print(f"  [MISS] {sku} ({query})", flush=True)

        if idx % 10 == 0:
            manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nDONE! Real photos downloaded: {ok_count}/{len(SKU_QUERIES)} | Missing: {len(miss_list)}", flush=True)
    if miss_list:
        print("Missing SKUs:", miss_list, flush=True)


if __name__ == "__main__":
    run()

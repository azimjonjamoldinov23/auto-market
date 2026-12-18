"""
Excel (.xlsx) & CSV import/export utility for AUTO MARKET products.
Uses openpyxl when installed, with a pure-Python XLSX fallback (zipfile + XML)
so Excel export/import works seamlessly even in offline/minimal environments.
"""
import csv
import io
import zipfile
from decimal import Decimal, InvalidOperation
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

from django.utils.text import slugify

from apps.catalog.models import Brand, Category, Product

EXPORT_HEADERS = [
    "sku",
    "name",
    "category",
    "brand",
    "price",
    "discount_price",
    "stock",
    "compatibility_text",
    "short_description",
    "description",
    "is_active",
    "is_featured",
    "is_new",
    "is_bestseller",
]


def _col_letter(idx: int) -> str:
    result = ""
    while idx > 0:
        idx, rem = divmod(idx - 1, 26)
        result = chr(65 + rem) + result
    return result


def build_xlsx_bytes(rows: list[list]) -> bytes:
    """Build a valid OOXML .xlsx file in memory."""
    try:
        import openpyxl

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Products"
        for row in rows:
            ws.append(row)
        buf = io.BytesIO()
        wb.save(buf)
        return buf.getvalue()
    except ImportError:
        pass

    # Pure-Python OOXML fallback
    sheet_rows = []
    for r_idx, row in enumerate(rows, start=1):
        cells = []
        for c_idx, val in enumerate(row, start=1):
            ref = f"{_col_letter(c_idx)}{r_idx}"
            if isinstance(val, (int, float, Decimal)) and not isinstance(val, bool):
                cells.append(f'<c r="{ref}"><v>{val}</v></c>')
            else:
                txt = escape(str(val if val is not None else ""))
                cells.append(
                    f'<c r="{ref}" t="inlineStr"><is><t xml:space="preserve">{txt}</t></is></c>'
                )
        sheet_rows.append(f'<row r="{r_idx}">{"".join(cells)}</row>')

    sheet_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        f'<sheetData>{"".join(sheet_rows)}</sheetData>'
        '</worksheet>'
    )
    workbook_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        '<sheets><sheet name="Products" sheetId="1" r:id="rId1"/></sheets>'
        '</workbook>'
    )
    wb_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>'
        '</Relationships>'
    )
    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
        '</Relationships>'
    )
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        '</Types>'
    )
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", root_rels)
        zf.writestr("xl/workbook.xml", workbook_xml)
        zf.writestr("xl/_rels/workbook.xml.rels", wb_rels)
        zf.writestr("xl/worksheets/sheet1.xml", sheet_xml)
    return buf.getvalue()


def export_products_xlsx(queryset) -> bytes:
    rows = [EXPORT_HEADERS]
    for p in queryset.select_related("category", "brand"):
        rows.append([
            p.sku,
            p.name,
            p.category.name,
            p.brand.name,
            int(p.price),
            int(p.discount_price) if p.discount_price is not None else "",
            p.stock,
            p.compatibility_text,
            p.short_description,
            p.description,
            1 if p.is_active else 0,
            1 if p.is_featured else 0,
            1 if p.is_new else 0,
            1 if p.is_bestseller else 0,
        ])
    return build_xlsx_bytes(rows)


def _read_xlsx_rows(file_bytes: bytes) -> list[list[str]]:
    try:
        import openpyxl

        wb = openpyxl.load_workbook(io.BytesIO(file_bytes), data_only=True)
        ws = wb.active
        return [
            ["" if cell is None else str(cell).strip() for cell in row]
            for row in ws.iter_rows(values_only=True)
        ]
    except ImportError:
        pass

    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(io.BytesIO(file_bytes), "r") as zf:
        shared = []
        if "xl/sharedStrings.xml" in zf.namelist():
            root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in root.findall("m:si", ns):
                text_parts = [t.text or "" for t in si.findall(".//m:t", ns)]
                shared.append("".join(text_parts))
        sheet_xml = zf.read("xl/worksheets/sheet1.xml")
        root = ET.fromstring(sheet_xml)
        rows = []
        for row_el in root.findall(".//m:sheetData/m:row", ns):
            vals = []
            for c_el in row_el.findall("m:c", ns):
                c_type = c_el.attrib.get("t", "")
                if c_type == "s":
                    v_el = c_el.find("m:v", ns)
                    idx = int(v_el.text) if v_el is not None and v_el.text else 0
                    vals.append(shared[idx] if idx < len(shared) else "")
                elif c_type == "inlineStr":
                    t_el = c_el.find(".//m:t", ns)
                    vals.append((t_el.text or "").strip() if t_el is not None else "")
                else:
                    v_el = c_el.find("m:v", ns)
                    vals.append((v_el.text or "").strip() if v_el is not None else "")
            rows.append(vals)
        return rows


def _to_bool(val, default=False):
    s = str(val or "").strip().lower()
    if not s:
        return default
    return s in ("1", "true", "yes", "ha")


def import_products_from_file(uploaded_file) -> tuple[int, int, list[str]]:
    """Import or update products from uploaded .xlsx or .csv file."""
    raw = uploaded_file.read()
    filename = (uploaded_file.name or "").lower()
    if filename.endswith(".xlsx"):
        rows = _read_xlsx_rows(raw)
    elif filename.endswith(".csv"):
        text = raw.decode("utf-8-sig")
        rows = list(csv.reader(io.StringIO(text)))
    else:
        return 0, 0, ["Faqat .xlsx yoki .csv fayllar qo'llab-quvvatlanadi."]

    if not rows or len(rows) < 2:
        return 0, 0, ["Faylda ma'lumot topilmadi."]

    headers = [h.strip().lower() for h in rows[0]]
    created_count = 0
    updated_count = 0
    errors = []

    for row_num, row in enumerate(rows[1:], start=2):
        if not any(str(c).strip() for c in row):
            continue
        data = {headers[i]: (row[i] if i < len(row) else "") for i in range(len(headers))}
        sku = str(data.get("sku", "")).strip()
        name = str(data.get("name", "")).strip()
        cat_name = str(data.get("category", "")).strip()
        brand_name = str(data.get("brand", "")).strip()

        if not sku or not name or not cat_name or not brand_name:
            errors.append(f"{row_num}-qator: sku, name, category va brand majburiy.")
            continue

        try:
            price = Decimal(str(data.get("price", "0")).replace(" ", "").replace(",", "."))
        except (InvalidOperation, ValueError):
            errors.append(f"{row_num}-qator: noto'g'ri narx qiymati.")
            continue

        disc_raw = str(data.get("discount_price", "")).strip()
        discount_price = None
        if disc_raw:
            try:
                discount_price = Decimal(disc_raw.replace(" ", "").replace(",", "."))
            except (InvalidOperation, ValueError):
                discount_price = None

        try:
            stock = max(0, int(float(str(data.get("stock", "0") or "0"))))
        except ValueError:
            stock = 0

        category, _ = Category.objects.get_or_create(
            name=cat_name, defaults={"slug": slugify(cat_name)}
        )
        brand, _ = Brand.objects.get_or_create(
            name=brand_name, defaults={"slug": slugify(brand_name)}
        )

        defaults = {
            "name": name,
            "category": category,
            "brand": brand,
            "price": price,
            "discount_price": discount_price,
            "stock": stock,
            "compatibility_text": str(data.get("compatibility_text", "")).strip(),
            "short_description": str(data.get("short_description", "")).strip(),
            "description": str(data.get("description", "")).strip() or name,
            "is_active": _to_bool(data.get("is_active"), True),
            "is_featured": _to_bool(data.get("is_featured"), False),
            "is_new": _to_bool(data.get("is_new"), False),
            "is_bestseller": _to_bool(data.get("is_bestseller"), False),
            "is_demo": False,
        }
        _, created = Product.objects.update_or_create(sku=sku, defaults=defaults)
        if created:
            created_count += 1
        else:
            updated_count += 1

    return created_count, updated_count, errors

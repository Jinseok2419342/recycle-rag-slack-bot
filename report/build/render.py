import sys
sys.path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__file__), "pylib"))   # pip install --target pylib pymupdf
import pymupdf  # noqa: E402

pdf, outdir, dpi = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 70
doc = pymupdf.open(pdf)
print("pages", doc.page_count)
for i, page in enumerate(doc, 1):
    page.get_pixmap(dpi=dpi).save(f"{outdir}/p{i:02d}.png")

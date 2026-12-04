import sys, glob
from PIL import Image

pages_dir, out, cols = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 5
files = sorted(glob.glob(pages_dir + "/p*.png"))
ims = [Image.open(f) for f in files]
w, h = ims[0].size
scale = 0.5
tw, th = int(w * scale), int(h * scale)
rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (cols * (tw + 8), rows * (th + 8)), "gray")
for i, im in enumerate(ims):
    sheet.paste(im.convert("RGB").resize((tw, th)), ((i % cols) * (tw + 8), (i // cols) * (th + 8)))
sheet.save(out)
print(len(ims), sheet.size)

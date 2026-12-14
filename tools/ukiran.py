#!/usr/bin/env python3
"""ukiran.py - foto pura -> lapisan PNG transparan gaya ukiran biru-putih-emas.
pip install pillow numpy opencv-python   (opsional: rembg)
python tools/ukiran.py foto.jpg --debug          # lihat kotak potongan
python tools/ukiran.py foto.jpg --out assets/layers
"""
import argparse, json, os, sys
import numpy as np
import cv2
from PIL import Image

NAVY=(31,58,110); BLUE=(96,132,200); CREAM=(251,250,245)
GOLD_INK=(138,100,20); GOLD_LIGHT=(224,182,74); GOLD_PAPER=(244,226,168)
TERRA=(196,92,70); TERRA_PAPER=(244,205,190)

# kotak (x0,y0,x1,y1) untuk foto 960x1280. Foto lain: pakai --boxes boxes.json
REF_W, REF_H = 960, 1280
BOXES = {
    "kori": (325,195,672,1000),
    "kulkul": (0,285,362,695),
    "tiang-kiri": (135,635,322,965),
    "tiang-kanan": (680,630,870,965),
    "lengkung-kiri": (185,835,378,1062),
    "lengkung-kanan": (640,840,832,1062),
    "arca-kiri": (303,648,396,805),
    "arca-kanan": (608,648,702,795),
    "tedung-kiri": (215,500,395,662),
    "tedung-kanan": (610,500,800,645),
}

def clean(m):
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, k)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, k)
    area = m.size
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    out = np.zeros_like(m)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] > area*0.01: out[lab==i] = 255
    n, lab, st, _ = cv2.connectedComponentsWithStats(255-out, 8)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < area*0.01: out[lab==i] = 255
    return out

def segment(crop, name, mask_dir, use_rembg):
    h, w = crop.shape[:2]
    mp = os.path.join(mask_dir, name+".png")
    if os.path.exists(mp):                       # topeng buatan sendiri (putih = ambil)
        m = cv2.imread(mp, cv2.IMREAD_GRAYSCALE)
        return (cv2.resize(m,(w,h))>127).astype(np.uint8)*255
    if use_rembg:
        from rembg import remove
        rgba = remove(Image.fromarray(cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)))
        return (np.array(rgba)[:,:,3]>127).astype(np.uint8)*255
    mask = np.zeros((h,w), np.uint8)
    rect = (int(w*.03), int(h*.03), int(w*.94), int(h*.94))
    bgd = np.zeros((1,65), np.float64); fgd = np.zeros((1,65), np.float64)
    cv2.grabCut(crop, mask, rect, bgd, fgd, 6, cv2.GC_INIT_WITH_RECT)
    m = np.where((mask==cv2.GC_FGD)|(mask==cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    m = clean(m)
    if m.mean() < 255*0.08:                      # gagal -> pakai seluruh kotak
        m[:] = 255
    return m

def engrave(crop, mask, a):
    S = a.scale
    crop = cv2.resize(crop, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
    h, w = crop.shape[:2]
    mask = cv2.resize(mask, (w,h), interpolation=cv2.INTER_LINEAR)
    m = mask > 127

    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    gray = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8,8)).apply(gray)
    gray = cv2.bilateralFilter(gray, 9, 45, 9)
    L = gray.astype(np.float32)/255.
    if m.any():
        lo, hi = np.percentile(L[m], (4,96))
        L = np.clip((L-lo)/max(hi-lo,1e-3), 0, 1)
    dark = np.power(1-L, a.gamma)

    yy, xx = np.mgrid[0:h,0:w].astype(np.float32)
    P = a.period*S
    def tri(theta, off=0.0):
        t = np.deg2rad(theta)
        u = xx*np.cos(t) + yy*np.sin(t)
        u += 1.4*S*np.sin(yy/(9*S) + xx/(23*S) + off)     # goyang tangan
        return np.abs((u/P)%1.0 - 0.5)*2
    k = P*0.35
    ink = np.clip((dark - tri(62))*k + 0.5, 0, 1)
    cross = np.clip(((dark-0.55)*1.6 - tri(-28,1.7))*k + 0.5, 0, 1) * (dark>0.5)
    edges = cv2.dilate(cv2.Canny(gray,45,125), np.ones((2,2),np.uint8))
    edge = cv2.GaussianBlur(edges.astype(np.float32)/255, (0,0), 0.7)
    ink = np.maximum.reduce([ink, cross, edge*0.9])

    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV).astype(np.float32)
    Hh, Ss, Vv = hsv[...,0], hsv[...,1], hsv[...,2]
    gold = ((Hh>=8)&(Hh<=36)&(Ss>85)&(Vv>70)).astype(np.float32)
    gold = np.clip(cv2.GaussianBlur(gold,(0,0),2.0*S)*1.6, 0, 1)[...,None]
    d = dark[...,None]
    blue_ink = np.array(BLUE)*(1-d) + np.array(NAVY)*d
    gold_ink = np.array(GOLD_LIGHT)*(1-d) + np.array(GOLD_INK)*d
    inkcol = blue_ink*(1-gold) + gold_ink*gold
    paper = np.array(CREAM)*(1-gold) + np.array(GOLD_PAPER)*gold
    if a.accent_red:
        red = (((Hh<8)|(Hh>168))&(Ss>110)&(Vv>60)).astype(np.float32)
        red = np.clip(cv2.GaussianBlur(red,(0,0),2.0*S)*1.6, 0, 1)[...,None]
        inkcol = inkcol*(1-red) + np.array(TERRA)*red
        paper = paper*(1-red) + np.array(TERRA_PAPER)*red

    al = ink[...,None]
    rgb = paper*(1-al) + inkcol*al

    mu = m.astype(np.uint8)*255
    er = cv2.erode(mu, np.ones((3,3),np.uint8), iterations=max(1,S))
    border = cv2.GaussianBlur((mu-er).astype(np.float32)/255, (0,0), 0.6)[...,None]
    rgb = rgb*(1-border) + np.array(NAVY)*border
    alpha = cv2.GaussianBlur(mu.astype(np.float32), (0,0), 0.8)
    return np.dstack([rgb, alpha]).clip(0,255).astype(np.uint8)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("foto")
    ap.add_argument("--out", default="assets/layers")
    ap.add_argument("--only", default="")
    ap.add_argument("--boxes", default="")
    ap.add_argument("--masks", default="tools/masks")
    ap.add_argument("--rembg", action="store_true")
    ap.add_argument("--scale", type=int, default=2)
    ap.add_argument("--period", type=float, default=3.2)   # kerapatan garis
    ap.add_argument("--gamma", type=float, default=1.15)   # >1 = lebih terang
    ap.add_argument("--accent-red", action="store_true")
    ap.add_argument("--debug", action="store_true")
    a = ap.parse_args()

    img = cv2.imread(a.foto)
    if img is None: sys.exit("Foto tidak terbaca: "+a.foto)
    H, W = img.shape[:2]; sx, sy = W/REF_W, H/REF_H
    boxes = dict(BOXES)
    if a.boxes: boxes.update(json.load(open(a.boxes)))
    names = [n for n in a.only.split(",") if n] or list(boxes)
    os.makedirs(a.out, exist_ok=True)

    def px(b): return (max(0,int(b[0]*sx)), max(0,int(b[1]*sy)), min(W,int(b[2]*sx)), min(H,int(b[3]*sy)))

    if a.debug:
        dbg = img.copy()
        for n in names:
            x0,y0,x1,y1 = px(boxes[n])
            cv2.rectangle(dbg,(x0,y0),(x1,y1),(0,255,255),3)
            cv2.putText(dbg,n,(x0+6,y0+26),cv2.FONT_HERSHEY_SIMPLEX,0.8,(0,255,255),2)
        p = os.path.join(a.out,"_debug-kotak.jpg"); cv2.imwrite(p,dbg)
        print("Kotak tersimpan di", p); return

    manifest = {}
    for n in names:
        x0,y0,x1,y1 = px(boxes[n])
        crop = img[y0:y1, x0:x1]
        m = segment(crop, n, a.masks, a.rembg)
        im = Image.fromarray(engrave(crop, m, a), "RGBA")
        bb = im.getchannel("A").point(lambda v: 255 if v>8 else 0).getbbox()
        if bb: im = im.crop(bb)
        im.save(os.path.join(a.out,n+".png"), optimize=True)
        im.save(os.path.join(a.out,n+".webp"), quality=90, method=6)
        manifest[n] = {"w": im.width, "h": im.height}
        print(f"{n:16s} {im.width}x{im.height}")
    json.dump(manifest, open(os.path.join(a.out,"manifest.json"),"w"), indent=1)

if __name__ == "__main__":
    main()

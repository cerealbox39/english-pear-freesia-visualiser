from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

W, H = 1280, 720
A = '/cursor/stores/bc-80827dbf-5b12-5405-af9c-f98bdd83536c/artifacts'

def paper(w=W, h=H):
    src = Image.open(A + '/assets/label-paper-grain.jpg').convert('RGB')
    sw, sh = src.size
    scale = max(w / sw, h / sh)
    src = src.resize((int(sw * scale) + 1, int(sh * scale) + 1), Image.LANCZOS)
    l = (src.width - w) // 2
    t = (src.height - h) // 2
    return src.crop((l, t, l + w, t + h))

def label_src():
    bot = Image.open('refs/bottle_official.png').convert('RGB')
    return bot.crop((1164, 1248, 1840, 2240))

def ink_alpha(img, paper_rgb=(246, 240, 222), ink_rgb=(22, 20, 16)):
    a = np.asarray(img).astype(np.float32)
    # darkness vs paper, using luminance
    lum = a.mean(axis=2)
    p = np.mean(paper_rgb)
    k = np.mean(ink_rgb)
    alpha = np.clip((p - lum) / (p - k), 0, 1)
    # suppress paper grain
    alpha = np.clip((alpha - 0.08) / 0.92, 0, 1)
    return alpha

def paste_ink(canvas, ink_img, xy, scale=1.0, color=(26, 23, 20)):
    if scale != 1.0:
        ink_img = ink_img.resize((max(1, int(round(ink_img.width * scale))), max(1, int(round(ink_img.height * scale)))), Image.LANCZOS)
    alpha = ink_alpha(ink_img)
    base = np.asarray(canvas).astype(np.float32)
    x, y = int(round(xy[0])), int(round(xy[1]))
    h, w = alpha.shape
    region = base[y:y+h, x:x+w]
    col = np.array(color, dtype=np.float32)
    region[:] = region * (1 - alpha[..., None]) + col * alpha[..., None]
    base[y:y+h, x:x+w] = region
    canvas.paste(Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)))
    return w, h

def option_a():
    bg = paper()
    lab = label_src()
    height = 648
    scale = height / lab.height
    lab_r = lab.resize((int(round(lab.width * scale)), height), Image.LANCZOS)
    x = (W - lab_r.width) // 2
    y = (H - lab_r.height) // 2

    # lift printed elements (border, type, monogram) onto the film paper
    alpha = ink_alpha(lab_r)
    # keep monogram square fully, including its black ground and white script
    # monogram bounds in source label coords
    # source crop origin (1164,1248); monogram original approx
    mx0 = int(round((1170 + 484/2 - 1164) * scale))
    my0 = int(round((1250 + 754/2 - 1248) * scale))
    mx1 = int(round((1170 + 832/2 - 1164) * scale))
    my1 = int(round((1250 + 1102/2 - 1248) * scale))
    arr_lab = np.asarray(lab_r).astype(np.float32)
    base = np.asarray(bg).astype(np.float32)
    region = base[y:y+lab_r.height, x:x+lab_r.width]
    ink = np.array([24, 22, 18], dtype=np.float32)
    painted = region * (1 - alpha[..., None]) + ink * alpha[..., None]
    # restore monogram pixels from the real label, color-matched slightly
    mono = arr_lab[my0:my1, mx0:mx1].copy()
    painted[my0:my1, mx0:mx1] = mono
    region[:] = painted
    base[y:y+lab_r.height, x:x+lab_r.width] = region
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))

def crops():
    lab = label_src()
    # coordinates measured on 2x crop whose origin was (1170,1250)
    # convert 2x crop coords to this label crop origin (1164,1248)
    def box(x0, y0, x1, y1, pad=8):
        X0 = 1170 + x0/2 - 1164 - pad
        Y0 = 1250 + y0/2 - 1248 - pad
        X1 = 1170 + x1/2 - 1164 + pad
        Y1 = 1250 + y1/2 - 1248 + pad
        return lab.crop((int(X0), int(Y0), int(round(X1)), int(round(Y1))))
    return {
        'jm': box(197, 347, 1097, 425, 6),
        'lon': box(483, 496, 833, 533, 6),
        'mono': box(484, 754, 832, 1102, 2),
        'pear': box(291, 1322, 1025, 1385, 6),
        'fre': box(399, 1445, 919, 1507, 6),
        'col': box(456, 1592, 860, 1637, 6),
    }

def paste_centered(canvas, img, cx, top, scale, ink=True):
    w = int(round(img.width * scale))
    h = int(round(img.height * scale))
    x = cx - w / 2
    if ink:
        paste_ink(canvas, img, (x, top), scale)
    else:
        im = img.resize((w, h), Image.LANCZOS)
        canvas.paste(im, (int(round(x)), int(round(top))))
    return h

def option_b():
    bg = paper()
    c = crops()
    # scale so JO MALONE width is about 430px, airy
    scale = 430 / c['jm'].width
    # stack
    items = []
    gap_jm_lon = 28
    gap_lon_mono = 46
    gap_mono_prod = 42
    gap_lines = 16
    gap_col = 22
    heights = {k: c[k].height * scale for k in c}
    total = (heights['jm'] + gap_jm_lon + heights['lon'] + gap_lon_mono + heights['mono']
             + gap_mono_prod + heights['pear'] + gap_lines + heights['fre'] + gap_col + heights['col'])
    y = (H - total) / 2
    cx = W / 2
    paste_centered(bg, c['jm'], cx, y, scale); y += heights['jm'] + gap_jm_lon
    paste_centered(bg, c['lon'], cx, y, scale); y += heights['lon'] + gap_lon_mono
    paste_centered(bg, c['mono'], cx, y, scale, ink=False); y += heights['mono'] + gap_mono_prod
    paste_centered(bg, c['pear'], cx, y, scale); y += heights['pear'] + gap_lines
    paste_centered(bg, c['fre'], cx, y, scale); y += heights['fre'] + gap_col
    paste_centered(bg, c['col'], cx, y, scale)
    return bg

def option_c():
    frame = Image.open('refs/last_frame.png').convert('RGB')
    arr = np.asarray(frame).astype(np.float32)
    parr = np.asarray(paper()).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    # warm cream wash, upper left, fading before flower
    nx = (xx - 40) / 560.0
    ny = (yy - 10) / 340.0
    dist = np.sqrt(np.clip(nx, 0, None) ** 2 + np.clip(ny, 0, None) ** 2)
    wash = np.clip(1.05 - dist, 0, 1)
    wash = np.clip(wash * 1.25, 0, 1) ** 0.85
    # protect flower: petals begin around x 530, y 150
    protect_x = np.clip((xx - 455) / 110.0, 0, 1)
    protect_y = np.clip((yy - 95) / 90.0, 0, 1)
    wash = wash * (1 - 0.95 * protect_x * protect_y)
    out = arr * (1 - wash[..., None]) + parr * wash[..., None]
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

    c = crops()
    scale = 250 / c['jm'].width
    cx = 248
    y = 62
    heights = {k: c[k].height * scale for k in c}
    paste_centered(img, c['jm'], cx, y, scale); y += heights['jm'] + 12
    paste_centered(img, c['lon'], cx, y, scale); y += heights['lon'] + 28
    paste_centered(img, c['pear'], cx, y, scale); y += heights['pear'] + 10
    paste_centered(img, c['fre'], cx, y, scale)
    return img

if __name__ == '__main__':
    a = option_a(); a.save('option_a_classic_framed.jpg', quality=95)
    b = option_b(); b.save('option_b_minimal_cream.jpg', quality=95)
    c = option_c(); c.save('option_c_over_final_frame.jpg', quality=95)
    print('ok', a.size)

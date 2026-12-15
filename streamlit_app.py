import io
import uuid

import numpy as np
import streamlit as st
from PIL import (Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont,
                 ImageOps)

st.set_page_config(page_title="Studio Pro", page_icon="🎨", layout="wide")

MAX_SIDE = 1800  # limite de taille pour garder l'app rapide

BUILTIN_FONTS = {
    "Sans Gras": "DejaVuSans-Bold.ttf",
    "Sans": "DejaVuSans.ttf",
    "Serif Gras": "DejaVuSerif-Bold.ttf",
    "Serif": "DejaVuSerif.ttf",
    "Mono": "DejaVuSansMono-Bold.ttf",
}

# ------------------------------------------------------------------ utils


def hex_to_rgba(h, alpha=255):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (alpha,)


def get_font(name, size):
    custom = st.session_state.get("custom_font")
    if name == "Police importée" and custom:
        try:
            return ImageFont.truetype(io.BytesIO(custom), size)
        except Exception:
            pass
    path = BUILTIN_FONTS.get(name, "DejaVuSans-Bold.ttf")
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        try:
            return ImageFont.load_default(size=size)
        except TypeError:
            return ImageFont.load_default()


def on_rgb(img, fn):
    """Applique fn sur les canaux RGB en conservant la transparence."""
    alpha = img.getchannel("A")
    out = fn(img.convert("RGB")).convert("RGBA")
    out.putalpha(alpha)
    return out


def load_image(file):
    img = Image.open(file)
    img = ImageOps.exif_transpose(img).convert("RGBA")
    if max(img.size) > MAX_SIDE:
        img.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
    return img


# --------------------------------------------------------------- adjustments


def adjust(img, p):
    def fn(im):
        im = ImageEnhance.Brightness(im).enhance(p["bright"])
        im = ImageEnhance.Contrast(im).enhance(p["contrast"])
        im = ImageEnhance.Color(im).enhance(p["sat"])
        im = ImageEnhance.Sharpness(im).enhance(p["sharp"])
        arr = np.asarray(im).astype(np.float32)
        if p["gamma"] != 1.0:
            arr = 255.0 * np.power(arr / 255.0, 1.0 / p["gamma"])
        if p["temp"]:
            arr[..., 0] += p["temp"]
            arr[..., 2] -= p["temp"]
        arr = np.clip(arr, 0, 255).astype(np.uint8)
        im = Image.fromarray(arr, "RGB")
        if p["hue"]:
            hsv = np.asarray(im.convert("HSV")).copy()
            shift = int(p["hue"] / 360 * 255)
            hsv[..., 0] = ((hsv[..., 0].astype(int) + shift) % 256).astype(np.uint8)
            im = Image.fromarray(hsv, "HSV").convert("RGB")
        return im

    return on_rgb(img, fn)


def vignette(img, strength):
    if strength <= 0:
        return img

    def fn(im):
        arr = np.asarray(im).astype(np.float32)
        h, w = arr.shape[:2]
        y, x = np.ogrid[:h, :w]
        d = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2)
        mask = 1 - np.clip(d - 0.4, 0, 1) * strength
        arr *= mask[..., None]
        return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")

    return on_rgb(img, fn)


def grain(img, amount):
    if amount <= 0:
        return img

    def fn(im):
        arr = np.asarray(im).astype(np.float32)
        noise = np.random.normal(0, amount, arr.shape[:2] + (1,))
        return Image.fromarray(np.clip(arr + noise, 0, 255).astype(np.uint8), "RGB")

    return on_rgb(img, fn)


# ------------------------------------------------------------------ filters


def sepia(im):
    g = ImageOps.grayscale(im)
    return ImageOps.colorize(g, "#2b1a0a", "#f3deb5", mid="#9c7a4d")


def pixel_art(im, n):
    w, h = im.size
    small = im.resize((max(1, w // n), max(1, h // n)), Image.BILINEAR)
    return small.resize((w, h), Image.NEAREST)


def cartoon(im):
    edges = ImageOps.invert(im.convert("L").filter(ImageFilter.FIND_EDGES))
    edges = edges.point(lambda v: 0 if v < 215 else 255).convert("RGB")
    color = ImageOps.posterize(im.filter(ImageFilter.SMOOTH_MORE), 3)
    return Image.fromarray(
        (np.asarray(color).astype(np.float32) * np.asarray(edges) / 255).astype(np.uint8)
    )


def duotone(im):
    return ImageOps.colorize(ImageOps.grayscale(im), "#1b1464", "#fbc531")


FILTERS = {
    "Aucun": lambda im, n: im,
    "Noir & blanc": lambda im, n: ImageOps.grayscale(im).convert("RGB"),
    "Sépia": lambda im, n: sepia(im),
    "Négatif": lambda im, n: ImageOps.invert(im),
    "Flou": lambda im, n: im.filter(ImageFilter.GaussianBlur(n)),
    "Netteté forte": lambda im, n: im.filter(ImageFilter.UnsharpMask(2, 180, 3)),
    "Contours": lambda im, n: im.filter(ImageFilter.FIND_EDGES),
    "Relief": lambda im, n: im.filter(ImageFilter.EMBOSS),
    "Posteriser": lambda im, n: ImageOps.posterize(im, 3),
    "Solariser": lambda im, n: ImageOps.solarize(im, 110),
    "Pixel art": lambda im, n: pixel_art(im, max(2, int(n * 2))),
    "Cartoon": lambda im, n: cartoon(im),
    "Duotone": lambda im, n: duotone(im),
    "Auto-contraste": lambda im, n: ImageOps.autocontrast(im, cutoff=1),
    "Égaliser": lambda im, n: ImageOps.equalize(im),
}

# ---------------------------------------------------------------- layers


def paste_layer(base, layer, cx, cy):
    canvas = Image.new("RGBA", base.size, (0, 0, 0, 0))
    canvas.paste(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))
    return Image.alpha_composite(base, canvas)


def set_opacity(layer, opacity):
    if opacity < 1:
        a = layer.getchannel("A").point(lambda v: int(v * opacity))
        layer.putalpha(a)
    return layer


def render_text(base, t):
    size = max(8, int(base.width * t["size"] / 100))
    font = get_font(t["font"], size)
    probe = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    stroke = int(t["stroke"])
    bbox = probe.multiline_textbbox((0, 0), t["text"], font=font,
                                    stroke_width=stroke, align="center")
    pad = 20 + int(t["shadow"]) * 2
    w = bbox[2] - bbox[0] + 2 * pad
    h = bbox[3] - bbox[1] + 2 * pad
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    pos = (pad - bbox[0], pad - bbox[1])
    if t["shadow"]:
        sh = int(t["shadow"])
        d.multiline_text((pos[0] + sh, pos[1] + sh), t["text"], font=font,
                         fill=(0, 0, 0, 170), stroke_width=stroke,
                         stroke_fill=(0, 0, 0, 170), align="center")
    d.multiline_text(pos, t["text"], font=font, fill=hex_to_rgba(t["color"]),
                     stroke_width=stroke, stroke_fill=hex_to_rgba(t["stroke_color"]),
                     align="center")
    layer = layer.rotate(t["angle"], expand=True, resample=Image.BICUBIC)
    layer = set_opacity(layer, t["opacity"])
    return paste_layer(base, layer, base.width * t["x"] / 100,
                       base.height * t["y"] / 100)


def render_sticker(base, s):
    im = Image.open(io.BytesIO(s["data"])).convert("RGBA")
    w = max(4, int(base.width * s["scale"] / 100))
    h = max(4, int(im.height * w / im.width))
    im = im.resize((w, h), Image.LANCZOS)
    if s["flip"]:
        im = ImageOps.mirror(im)
    im = im.rotate(s["angle"], expand=True, resample=Image.BICUBIC)
    im = set_opacity(im, s["opacity"])
    return paste_layer(base, im, base.width * s["x"] / 100,
                       base.height * s["y"] / 100)


# --------------------------------------------------------------- pipeline


def process(src, P):
    img = src.copy()

    # recadrage (en %)
    w, h = img.size
    l, r = int(w * P["crop_l"] / 100), int(w * (100 - P["crop_r"]) / 100)
    t, b = int(h * P["crop_t"] / 100), int(h * (100 - P["crop_b"]) / 100)
    if r - l > 10 and b - t > 10:
        img = img.crop((l, t, r, b))

    if P["flip_h"]:
        img = ImageOps.mirror(img)
    if P["flip_v"]:
        img = ImageOps.flip(img)
    if P["angle"]:
        img = img.rotate(P["angle"], expand=True, resample=Image.BICUBIC)
    if P["resize"] != 100:
        k = P["resize"] / 100
        img = img.resize((max(1, int(img.width * k)), max(1, int(img.height * k))),
                         Image.LANCZOS)

    img = adjust(img, P)
    img = on_rgb(img, lambda im: FILTERS[P["filter"]](im, P["filter_n"]))
    img = vignette(img, P["vignette"])
    img = grain(img, P["grain"])

    if P["border"] > 0:
        bw = int(img.width * P["border"] / 100)
        img = ImageOps.expand(img, bw, fill=hex_to_rgba(P["border_color"]))

    for s in st.session_state.stickers:
        img = render_sticker(img, s)
    for tx in st.session_state.texts:
        img = render_text(img, tx)
    return img


# ------------------------------------------------------------------- state

for k, v in {"texts": [], "stickers": [], "custom_font": None}.items():
    st.session_state.setdefault(k, v)

# --------------------------------------------------------------------- UI

st.title("🎨 Studio Pro")
st.caption("Retouche façon Photoshop + texte et stickers façon PixelLab")

up = st.file_uploader("📂 Choisis une image", type=["png", "jpg", "jpeg", "webp"])
if not up:
    st.info("Importe une image pour commencer.")
    st.stop()

if st.session_state.get("file_id") != (up.name, up.size):
    st.session_state.file_id = (up.name, up.size)
    st.session_state.src = load_image(up)
    st.session_state.bg_removed = False
src = st.session_state.src

preview = st.container()

tabs = st.tabs(["🎚️ Réglages", "✨ Filtres", "✂️ Transformer",
                "🔤 Texte", "🖼️ Stickers", "💾 Export"])
P = {}

with tabs[0]:
    c1, c2 = st.columns(2)
    P["bright"] = c1.slider("Luminosité", 0.2, 2.0, 1.0, 0.05)
    P["contrast"] = c2.slider("Contraste", 0.2, 2.0, 1.0, 0.05)
    P["sat"] = c1.slider("Saturation", 0.0, 3.0, 1.0, 0.05)
    P["sharp"] = c2.slider("Netteté", 0.0, 4.0, 1.0, 0.1)
    P["gamma"] = c1.slider("Gamma", 0.4, 2.5, 1.0, 0.05)
    P["temp"] = c2.slider("Température (froid ↔ chaud)", -60, 60, 0)
    P["hue"] = c1.slider("Teinte (°)", 0, 360, 0)
    P["vignette"] = c2.slider("Vignettage", 0.0, 1.0, 0.0, 0.05)
    P["grain"] = c1.slider("Grain", 0, 40, 0)

with tabs[1]:
    P["filter"] = st.selectbox("Filtre", list(FILTERS.keys()))
    P["filter_n"] = st.slider("Intensité (flou / taille des pixels)", 1, 20, 4)

with tabs[2]:
    c1, c2 = st.columns(2)
    P["angle"] = c1.slider("Rotation (°)", -180, 180, 0)
    P["resize"] = c2.slider("Taille (%)", 10, 200, 100)
    P["flip_h"] = c1.checkbox("Miroir horizontal")
    P["flip_v"] = c2.checkbox("Miroir vertical")
    st.markdown("**Recadrage (%)**")
    c1, c2 = st.columns(2)
    P["crop_l"] = c1.slider("Gauche", 0, 90, 0)
    P["crop_r"] = c2.slider("Droite", 0, 90, 0)
    P["crop_t"] = c1.slider("Haut", 0, 90, 0)
    P["crop_b"] = c2.slider("Bas", 0, 90, 0)
    st.markdown("**Cadre**")
    c1, c2 = st.columns(2)
    P["border"] = c1.slider("Épaisseur (%)", 0.0, 15.0, 0.0, 0.5)
    P["border_color"] = c2.color_picker("Couleur du cadre", "#ffffff")

    try:
        from rembg import remove  # optionnel

        if st.button("🪄 Supprimer l'arrière-plan (IA)"):
            with st.spinner("Traitement..."):
                buf = io.BytesIO()
                src.save(buf, "PNG")
                out = remove(buf.getvalue())
                st.session_state.src = Image.open(io.BytesIO(out)).convert("RGBA")
            st.rerun()
    except Exception:
        st.caption("💡 Ajoute `rembg` et `onnxruntime` dans requirements.txt "
                   "pour activer la suppression d'arrière-plan.")

with tabs[3]:
    fonts = list(BUILTIN_FONTS.keys())
    ff = st.file_uploader("Importer une police (.ttf)", type=["ttf", "otf"])
    if ff:
        st.session_state.custom_font = ff.getvalue()
    if st.session_state.custom_font:
        fonts.append("Police importée")

    if st.button("➕ Ajouter un texte", use_container_width=True):
        st.session_state.texts.append({
            "id": uuid.uuid4().hex[:8], "text": "Ton texte", "font": fonts[0],
            "size": 10.0, "color": "#ffffff", "stroke": 4,
            "stroke_color": "#000000", "shadow": 0, "x": 50.0, "y": 50.0,
            "angle": 0, "opacity": 1.0})
        st.rerun()

    for i, t in enumerate(st.session_state.texts):
        k = t["id"]
        with st.expander(f"Texte {i + 1} : {t['text'][:20]}", expanded=(i == len(st.session_state.texts) - 1)):
            t["text"] = st.text_area("Texte", t["text"], key=f"t{k}")
            t["font"] = st.selectbox("Police", fonts,
                                     index=fonts.index(t["font"]) if t["font"] in fonts else 0,
                                     key=f"f{k}")
            c1, c2 = st.columns(2)
            t["size"] = c1.slider("Taille (% largeur)", 2.0, 40.0, float(t["size"]), 0.5, key=f"s{k}")
            t["angle"] = c2.slider("Rotation", -180, 180, int(t["angle"]), key=f"a{k}")
            t["x"] = c1.slider("Position X (%)", 0.0, 100.0, float(t["x"]), key=f"x{k}")
            t["y"] = c2.slider("Position Y (%)", 0.0, 100.0, float(t["y"]), key=f"y{k}")
            t["color"] = c1.color_picker("Couleur", t["color"], key=f"c{k}")
            t["stroke_color"] = c2.color_picker("Contour", t["stroke_color"], key=f"sc{k}")
            t["stroke"] = c1.slider("Épaisseur contour", 0, 20, int(t["stroke"]), key=f"sw{k}")
            t["shadow"] = c2.slider("Ombre", 0, 20, int(t["shadow"]), key=f"sh{k}")
            t["opacity"] = st.slider("Opacité", 0.0, 1.0, float(t["opacity"]), 0.05, key=f"o{k}")
            if st.button("🗑️ Supprimer", key=f"d{k}"):
                st.session_state.texts.pop(i)
                st.rerun()

with tabs[4]:
    sf = st.file_uploader("Ajouter un sticker / logo (PNG transparent conseillé)",
                          type=["png", "jpg", "jpeg", "webp"], key="stk")
    if sf and st.button("➕ Ajouter ce sticker", use_container_width=True):
        st.session_state.stickers.append({
            "id": uuid.uuid4().hex[:8], "data": sf.getvalue(), "scale": 25.0,
            "x": 50.0, "y": 50.0, "angle": 0, "opacity": 1.0, "flip": False})
        st.rerun()

    for i, s in enumerate(st.session_state.stickers):
        k = s["id"]
        with st.expander(f"Sticker {i + 1}", expanded=(i == len(st.session_state.stickers) - 1)):
            c1, c2 = st.columns(2)
            s["scale"] = c1.slider("Taille (% largeur)", 2.0, 100.0, float(s["scale"]), key=f"ss{k}")
            s["angle"] = c2.slider("Rotation", -180, 180, int(s["angle"]), key=f"sa{k}")
            s["x"] = c1.slider("Position X (%)", 0.0, 100.0, float(s["x"]), key=f"sx{k}")
            s["y"] = c2.slider("Position Y (%)", 0.0, 100.0, float(s["y"]), key=f"sy{k}")
            s["opacity"] = c1.slider("Opacité", 0.0, 1.0, float(s["opacity"]), 0.05, key=f"so{k}")
            s["flip"] = c2.checkbox("Miroir", s["flip"], key=f"sf{k}")
            if st.button("🗑️ Supprimer", key=f"sd{k}"):
                st.session_state.stickers.pop(i)
                st.rerun()

result = process(src, P)

with preview:
    st.image(result, use_container_width=True)

with tabs[5]:
    fmt = st.selectbox("Format", ["PNG", "JPEG", "WEBP"])
    quality = st.slider("Qualité", 50, 100, 92)
    buf = io.BytesIO()
    out = result if fmt != "JPEG" else result.convert("RGB")
    if fmt == "PNG":
        out.save(buf, "PNG")
    else:
        out.save(buf, fmt, quality=quality)
    st.download_button(f"⬇️ Télécharger en {fmt}", buf.getvalue(),
                       file_name=f"studio_pro.{fmt.lower()}",
                       mime=f"image/{fmt.lower()}", use_container_width=True)
    st.caption(f"Dimensions : {result.width} × {result.height} px")

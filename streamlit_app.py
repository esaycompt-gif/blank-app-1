import base64
import html
import io
import re

import streamlit as st

st.set_page_config(page_title="Carte de visite", page_icon="💼", layout="centered")

# ============================================================
#  VOS INFORMATIONS (modifiez ici pour les rendre permanentes)
# ============================================================
DATA = {
    "nom": "Votre Nom",
    "titre": "Votre métier",
    "entreprise": "Votre entreprise",
    "slogan": "Une phrase qui vous résume.",
    "telephone": "+000 000 000 000",
    "whatsapp": "",
    "email": "contact@exemple.com",
    "site": "",
    "ville": "Votre ville, pays",
    "facebook": "",
    "instagram": "",
    "linkedin": "",
    "tiktok": "",
    "youtube": "",
    "photo": "",
    "apropos": "Présentez-vous en deux ou trois phrases.",
    "services": "Service 1\nService 2\nService 3",
    "couleur": "#2563eb",
    "theme": "Sombre",
}

EDIT = st.query_params.get("edit") == "1" or DATA["nom"] == "Votre Nom"
d = dict(DATA)
photo_upload = None

# ------------------------------------------------------------ éditeur
if EDIT:
    with st.expander("✏️ Personnaliser ma carte", expanded=True):
        d["nom"] = st.text_input("Nom complet", d["nom"])
        d["titre"] = st.text_input("Métier / titre", d["titre"])
        d["entreprise"] = st.text_input("Entreprise / marque", d["entreprise"])
        d["slogan"] = st.text_input("Slogan", d["slogan"])
        d["telephone"] = st.text_input("Téléphone", d["telephone"])
        d["whatsapp"] = st.text_input("WhatsApp (si différent)", d["whatsapp"])
        d["email"] = st.text_input("E-mail", d["email"])
        d["site"] = st.text_input("Site web (https://...)", d["site"])
        d["ville"] = st.text_input("Ville, pays", d["ville"])
        d["apropos"] = st.text_area("À propos", d["apropos"])
        d["services"] = st.text_area("Services (un par ligne)", d["services"])
        st.markdown("**Réseaux sociaux** (liens complets)")
        for k, lab in [("facebook", "Facebook"), ("instagram", "Instagram"),
                       ("linkedin", "LinkedIn"), ("tiktok", "TikTok"),
                       ("youtube", "YouTube")]:
            d[k] = st.text_input(lab, d[k])
        d["photo"] = st.text_input("Lien d'une photo (URL)", d["photo"])
        photo_upload = st.file_uploader("…ou importer une photo",
                                        type=["png", "jpg", "jpeg", "webp"])
        c1, c2 = st.columns(2)
        d["couleur"] = c1.color_picker("Couleur principale", d["couleur"])
        d["theme"] = c2.selectbox("Thème", ["Sombre", "Clair", "Dégradé"],
                                  index=["Sombre", "Clair", "Dégradé"].index(d["theme"]))

# ------------------------------------------------------------ outils


def esc(x):
    return html.escape(str(x or ""))


def digits(x):
    return re.sub(r"\D", "", x or "")


def shade(hex_color, f):
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(v * f))) for v in (r, g, b))


def initials(nom):
    return "".join(w[0] for w in nom.split()[:2]).upper() or "?"


def vcard(x):
    nom = x["nom"].strip()
    prenom, _, fam = nom.partition(" ")
    L = ["BEGIN:VCARD", "VERSION:3.0", f"N:{fam};{prenom};;;", f"FN:{nom}"]
    if x["entreprise"]:
        L.append(f"ORG:{x['entreprise']}")
    if x["titre"]:
        L.append(f"TITLE:{x['titre']}")
    if x["telephone"]:
        L.append(f"TEL;TYPE=CELL:{x['telephone']}")
    if x["email"]:
        L.append(f"EMAIL:{x['email']}")
    if x["site"]:
        L.append(f"URL:{x['site']}")
    if x["ville"]:
        L.append(f"ADR;TYPE=WORK:;;{x['ville']};;;;")
    L.append("END:VCARD")
    return "\n".join(L)


def qr_png(text):
    try:
        import qrcode
    except ImportError:
        return None
    buf = io.BytesIO()
    qrcode.make(text).save(buf, format="PNG")
    return buf.getvalue()


# ------------------------------------------------------------ rendu
c1 = d["couleur"]
c2 = shade(c1, 0.55)
T = {
    "Sombre": dict(bg="#0b1220", card="#172036", text="#f1f5f9", muted="#9fb0c8", chip="rgba(255,255,255,.08)"),
    "Clair": dict(bg="#e9eef5", card="#ffffff", text="#0f172a", muted="#5b6b82", chip="rgba(15,23,42,.06)"),
    "Dégradé": dict(bg=f"linear-gradient(135deg,{c1},{c2})", card="rgba(255,255,255,.14)",
                    text="#ffffff", muted="rgba(255,255,255,.8)", chip="rgba(255,255,255,.18)"),
}[d["theme"]]

photo_src = d["photo"]
if photo_upload is not None:
    mime = photo_upload.type or "image/jpeg"
    photo_src = f"data:{mime};base64," + base64.b64encode(photo_upload.getvalue()).decode()

css = f"""<style>
header[data-testid="stHeader"], footer, #MainMenu {{display:none !important;}}
.stApp {{background:{T['bg']} !important;}}
.block-container {{padding-top:1.2rem !important; max-width:520px !important;}}
.vc {{background:{T['card']};color:{T['text']};border-radius:26px;overflow:hidden;box-shadow:0 20px 50px rgba(0,0,0,.35);font-family:system-ui,Segoe UI,Arial,sans-serif;margin:8px 0 18px}}
.vc .cover {{height:110px;background:linear-gradient(135deg,{c1},{c2})}}
.vc .av {{width:116px;height:116px;border-radius:50%;border:4px solid {c1};margin:-58px auto 0;background:{c1};color:#fff;font-size:40px;font-weight:700;display:flex;align-items:center;justify-content:center;overflow:hidden}}
.vc .av img {{width:100%;height:100%;object-fit:cover}}
.vc .bd {{padding:14px 22px 26px;text-align:center}}
.vc h1 {{margin:8px 0 2px;font-size:26px;color:{T['text']};padding:0}}
.vc .ti {{font-weight:600;color:{c1 if d['theme']!='Dégradé' else '#fff'};font-size:15px}}
.vc .en {{color:{T['muted']};font-size:14px;margin-top:2px}}
.vc .sl {{font-style:italic;color:{T['muted']};margin:12px 0 4px;font-size:14px}}
.vc .btns {{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:18px 0 6px}}
.vc .btn {{display:block;padding:12px 6px;border-radius:12px;background:{c1};color:#fff !important;text-decoration:none !important;font-weight:600;font-size:14px}}
.vc .alt {{background:transparent;border:1.5px solid {c1 if d['theme']!='Dégradé' else '#fff'};color:{T['text']} !important}}
.vc .info {{text-align:left;margin:16px 0 4px;font-size:14px;line-height:2;color:{T['text']}}}
.vc .info a {{color:{T['text']} !important;text-decoration:none !important}}
.vc h3 {{text-align:left;font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:{T['muted']};margin:20px 0 6px;padding:0}}
.vc p.ap {{text-align:left;font-size:14px;line-height:1.55;color:{T['text']};margin:0}}
.vc .chips {{text-align:left}}
.vc .chips span {{display:inline-block;margin:3px 6px 3px 0;padding:6px 12px;border-radius:999px;background:{T['chip']};font-size:13px}}
.vc .soc {{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin-top:18px}}
.vc .soc a {{padding:8px 14px;border-radius:999px;background:{T['chip']};color:{T['text']} !important;text-decoration:none !important;font-size:13px;font-weight:600}}
</style>"""

avatar = (f'<img src="{esc(photo_src)}">' if photo_src else esc(initials(d["nom"])))
wa = digits(d["whatsapp"] or d["telephone"])
btns = ""
if d["telephone"]:
    btns += f'<a class="btn" href="tel:{esc(d["telephone"])}">📞 Appeler</a>'
if wa:
    btns += f'<a class="btn" href="https://wa.me/{wa}" target="_blank" rel="noopener">💬 WhatsApp</a>'
if d["email"]:
    btns += f'<a class="btn alt" href="mailto:{esc(d["email"])}">✉️ E-mail</a>'
if d["site"]:
    btns += f'<a class="btn alt" href="{esc(d["site"])}" target="_blank" rel="noopener">🌐 Site web</a>'

info = ""
if d["telephone"]:
    info += f'📞 <a href="tel:{esc(d["telephone"])}">{esc(d["telephone"])}</a><br>'
if d["email"]:
    info += f'✉️ <a href="mailto:{esc(d["email"])}">{esc(d["email"])}</a><br>'
if d["site"]:
    info += f'🌐 <a href="{esc(d["site"])}" target="_blank" rel="noopener">{esc(d["site"])}</a><br>'
if d["ville"]:
    info += f'📍 {esc(d["ville"])}'

services = [s.strip() for s in d["services"].splitlines() if s.strip()]
chips = "".join(f"<span>{esc(s)}</span>" for s in services)

soc = ""
for k, lab in [("facebook", "Facebook"), ("instagram", "Instagram"), ("linkedin", "LinkedIn"),
               ("tiktok", "TikTok"), ("youtube", "YouTube")]:
    if d[k]:
        soc += f'<a href="{esc(d[k])}" target="_blank" rel="noopener">{lab}</a>'

card = (
    f'<div class="vc"><div class="cover"></div><div class="av">{avatar}</div><div class="bd">'
    f'<h1>{esc(d["nom"])}</h1><div class="ti">{esc(d["titre"])}</div>'
    f'<div class="en">{esc(d["entreprise"])}</div>'
    + (f'<div class="sl">« {esc(d["slogan"])} »</div>' if d["slogan"] else "")
    + f'<div class="btns">{btns}</div>'
    + (f'<div class="info">{info}</div>' if info else "")
    + (f'<h3>À propos</h3><p class="ap">{esc(d["apropos"])}</p>' if d["apropos"] else "")
    + (f'<h3>Services</h3><div class="chips">{chips}</div>' if chips else "")
    + (f'<div class="soc">{soc}</div>' if soc else "")
    + "</div></div>"
)
st.markdown(css + card, unsafe_allow_html=True)

# ------------------------------------------------------------ partage
vc = vcard(d)
st.download_button("📇 Enregistrer dans mes contacts", vc.encode("utf-8"),
                   file_name=f"{d['nom'].replace(' ', '_')}.vcf", mime="text/vcard",
                   use_container_width=True)
png = qr_png(vc)
if png:
    with st.expander("📲 QR code (scanner pour ajouter le contact)"):
        st.image(png, use_container_width=True)
        st.download_button("⬇️ Télécharger le QR code", png, file_name="qr_contact.png",
                           mime="image/png", use_container_width=True)

if EDIT:
    with st.expander("💾 Rendre ces informations permanentes"):
        st.caption("Copiez ce bloc, puis remplacez `DATA = {...}` dans streamlit_app.py sur GitHub. "
                   "Ensuite, ajoutez ?edit=1 à l'adresse de l'app pour rouvrir l'éditeur.")
        st.code("DATA = {\n" + "".join(f"    {k!r}: {v!r},\n" for k, v in d.items() if k != "photo")
                + f"    'photo': {d['photo']!r},\n}}", language="python")

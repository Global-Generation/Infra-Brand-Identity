"""Медиакит для партнёров: mediakit/index.html + mediakit/files/** (формат бренд-портала Lingo).

Запуск: uv run --with playwright python src/build_mediakit.py
Контент (цифры, тексты, письма) лежит в src/mediakit_content.py, ассеты берутся из assets/ и
assets/press (фото основателя и обложка из Web-Main-Site/source/public/media). Выкладка: src/deploy_mediakit.sh (только по «деплой» Лёва).
"""
import html
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import mediakit_content as C  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "mediakit"
FILES = OUT / "files"
ICONS = ROOT / "src" / "lucide-icons"

LOGO_NAVY = (ROOT / "assets/logo/global-logo-navy.svg").read_text()
LOGO_WHITE = (ROOT / "assets/logo/global-logo-white.svg").read_text()
MARK = (ROOT / "assets/logo/gg-mark.svg").read_text()
LOGO_W, LOGO_H = 777, 196
FONT = "Montserrat, Arial, sans-serif"
NAVY, BLUE, SKY, ICE, INK, MUTED = "#12284c", "#2f6bb0", "#4b8fd6", "#eaf6fc", "#12284c", "#5a6a85"
GRAD_STOPS = '<stop offset="0" stop-color="#1a2a4e"/><stop offset=".4" stop-color="#1a2a4e"/><stop offset=".78" stop-color="#2f6bb0"/><stop offset="1" stop-color="#4b8fd6"/>'


def esc(s):
    return html.escape(s, quote=True)


def t(ru, en=None):
    """Двуязычный текст: переключатель RU/EN прячет лишний язык."""
    if en is None or en == ru:
        return esc(ru)
    return f'<span class="ru">{esc(ru)}</span><span class="en">{esc(en)}</span>'


def icon(name, size=16):
    s = (ICONS / f"{name}.svg").read_text()
    s = re.sub(r'width="\d+"', f'width="{size}"', s, count=1)
    s = re.sub(r'height="\d+"', f'height="{size}"', s, count=1)
    return s.replace("<svg", '<svg aria-hidden="true" class="i"', 1)


def nest(svg, x, y, w, h):
    """Вставить готовый SVG (логотип, знак) внутрь другого SVG без перерисовки."""
    s = re.sub(r'\s(width|height)="[^"]*"', "", svg, count=2)
    return s.replace("<svg", f'<svg x="{x}" y="{y}" width="{w}" height="{h}"', 1)


def text(x, y, s, size, weight=700, fill="#fff", anchor="start", spacing=0, opacity=1):
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    op = f' fill-opacity="{opacity}"' if opacity != 1 else ""
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}"{op} text-anchor="{anchor}"{ls}>{esc(s)}</text>')


def svg_doc(w, h, body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f"<defs>{defs}</defs>{body}</svg>")


def navy_bg(w, h, gid="g"):
    defs = (f'<linearGradient id="{gid}" x1=".25" y1="0" x2=".75" y2="1">{GRAD_STOPS}</linearGradient>'
            f'<radialGradient id="{gid}r" cx=".85" cy=".1" r=".7"><stop offset="0" stop-color="#4b8fd6" stop-opacity=".45"/>'
            f'<stop offset="1" stop-color="#4b8fd6" stop-opacity="0"/></radialGradient>')
    body = f'<rect width="{w}" height="{h}" fill="url(#{gid})"/><rect width="{w}" height="{h}" fill="url(#{gid}r)"/>'
    return defs, body


def light_bg(w, h, gid="l"):
    defs = (f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fdfeff"/>'
            f'<stop offset=".55" stop-color="#f4f9fe"/><stop offset="1" stop-color="#e2edfb"/></linearGradient>'
            f'<radialGradient id="{gid}r" cx=".9" cy=".05" r=".6"><stop offset="0" stop-color="#4b8fd6" stop-opacity=".16"/>'
            f'<stop offset="1" stop-color="#4b8fd6" stop-opacity="0"/></radialGradient>')
    body = f'<rect width="{w}" height="{h}" fill="url(#{gid})"/><rect width="{w}" height="{h}" fill="url(#{gid}r)"/>'
    return defs, body


def logo_at(x, y, w, white=True):
    h = round(w * LOGO_H / LOGO_W, 2)
    return nest(LOGO_WHITE if white else LOGO_NAVY, x, y, w, h)


# ---------- генерируемые SVG ----------

TEMPL = {
    "ru": dict(title=("Заголовок поста", "в две строки"), sub="Одна мысль, одно предложение", cta="Подробнее",
               slide_title=("Заголовок слайда", "в одну-две строки"), slide_body="Текст слайда: коротко и по делу, до трёх строк.",
               og=("Заголовок страницы", "для превью ссылки"), partner="Логотип партнёра", badge=("ОФИЦИАЛЬНЫЙ ПАРТНЁР", "Global Generation")),
    "en": dict(title=("Your post headline", "in two lines"), sub="One idea, one sentence", cta="Learn more",
               slide_title=("Slide headline", "in one or two lines"), slide_body="Slide text: short and to the point, up to three lines.",
               og=("Page headline", "for the link preview"), partner="Partner logo", badge=("OFFICIAL PARTNER OF", "Global Generation")),
}


def gen_post(lang):
    d = TEMPL[lang]; w = h = 1080
    defs, bg = navy_bg(w, h)
    body = bg + logo_at(80, 84, 300) + text(80, 560, d["title"][0], 78, 800) + text(80, 652, d["title"][1], 78, 800)
    body += text(80, 730, d["sub"], 34, 500, opacity=.82) + text(80, 1000, "global-generations.com", 28, 600, opacity=.85)
    return svg_doc(w, h, body, defs), (w, h)


def gen_story(lang):
    d = TEMPL[lang]; w, h = 1080, 1920
    defs, bg = navy_bg(w, h)
    body = bg + logo_at(80, 140, 380) + text(80, 900, d["title"][0], 88, 800) + text(80, 1004, d["title"][1], 88, 800)
    body += text(80, 1092, d["sub"], 38, 500, opacity=.82)
    body += f'<rect x="80" y="1620" width="420" height="112" rx="56" fill="#fff"/>' + text(290, 1690, d["cta"], 38, 700, NAVY, "middle")
    return svg_doc(w, h, body, defs), (w, h)


def gen_slide(lang):
    d = TEMPL[lang]; w, h = 1920, 1080
    defs, bg = light_bg(w, h)
    body = bg + logo_at(120, 100, 360, white=False) + text(120, 480, d["slide_title"][0], 92, 800, NAVY) + text(120, 590, d["slide_title"][1], 92, 800, NAVY)
    body += text(120, 690, d["slide_body"], 38, 500, MUTED) + text(1800, 990, "global-generations.com", 28, 600, MUTED, "end")
    return svg_doc(w, h, body, defs), (w, h)


def gen_og(lang):
    d = TEMPL[lang]; w, h = 1200, 630
    defs, bg = navy_bg(w, h)
    body = bg + logo_at(64, 60, 260) + text(64, 330, d["og"][0], 64, 800) + text(64, 408, d["og"][1], 64, 800)
    body += text(64, 560, "global-generations.com", 26, 600, opacity=.85)
    return svg_doc(w, h, body, defs), (w, h)


def gen_bg(kind):
    w, h = 1920, 1080
    defs, bg = navy_bg(w, h) if kind == "navy" else light_bg(w, h)
    return svg_doc(w, h, bg, defs), (w, h)


def gen_lockup(lang, dark):
    d = TEMPL[lang]; w, h = 1240, 260
    lw = 713; line = "#ffffff" if dark else "#13445d"; lo = .35 if dark else .2
    ph_stroke = "#ffffff" if dark else "#9fb3c8"; ph_text = "#ffffff" if dark else "#7b8ca6"
    body = nest(LOGO_WHITE if dark else LOGO_NAVY, 40, 40, lw, 180)
    x = 40 + lw + 48
    body += f'<rect x="{x}" y="40" width="1.5" height="180" fill="{line}" fill-opacity="{lo}"/>'
    px = x + 48
    body += (f'<rect x="{px}" y="40" width="{w - px - 40}" height="180" rx="18" fill="none" stroke="{ph_stroke}" '
             f'stroke-opacity=".7" stroke-width="2" stroke-dasharray="10 8"/>')
    body += text(px + (w - px - 40) / 2, 142, d["partner"], 34, 600, ph_text, "middle", opacity=.85)
    return svg_doc(w, h, body), (w, h)


def gen_badge(lang, dark):
    d = TEMPL[lang]; w, h = 620, 160
    fill, stroke = (NAVY, NAVY) if dark else ("#ffffff", "#dbe5f1")
    small, big = ("#9cc4ee", "#ffffff") if dark else (BLUE, NAVY)
    body = f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{(h - 2) / 2}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
    body += nest(MARK, 26, 26, 108, 108)
    body += text(160, 70, d["badge"][0], 21, 700, small, spacing=2.2) + text(160, 116, d["badge"][1], 40, 800, big)
    return svg_doc(w, h, body), (w, h)


def write(rel, content):
    p = FILES / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content)
    return rel


def build_files():
    """Кладёт файлы для скачивания. Возвращает список ассетов: (раздел, rel_svg, w, h, rel_png, имя, тёмное превью)."""
    if FILES.exists():
        shutil.rmtree(FILES)
    reg = {}

    def add(group, rel, size, name, dark=False, png_scale=1):
        reg.setdefault(group, []).append(dict(svg=rel, w=size[0], h=size[1], name=name, dark=dark, scale=png_scale))

    # логотипы как есть, без перерисовки
    for src, rel, name, dark in [
        ("assets/logo/global-logo-navy.svg", "logo/global-generation-logo-navy.svg", ("Основной, navy", "Primary, navy"), False),
        ("assets/logo/global-logo-white.svg", "logo/global-generation-logo-white.svg", ("На тёмном, белый", "Knockout, white"), True),
        ("assets/logo/gg-mark.svg", "logo/global-generation-mark.svg", ("Знак", "Mark"), False),
    ]:
        write(rel, (ROOT / src).read_text())
        size = (LOGO_W, LOGO_H) if "logo-" in rel else (39, 39)
        add("logos", rel, size, name, dark, png_scale=(2000 / size[0]) if size[0] > 100 else (512 / 39))
    for name, size_px in [("root", 512), ("root", 180)]:
        pass
    shutil.copy(ROOT / "assets/favicons/png/root-512.png", (FILES / "logo").joinpath("global-generation-app-icon-512.png"))
    shutil.copy(ROOT / "assets/favicons/root.svg", (FILES / "logo").joinpath("global-generation-app-icon.svg"))
    add("icons", "logo/global-generation-app-icon.svg", (39, 39), ("Иконка приложения и фавикон", "App icon and favicon"), png_scale=512 / 39)

    for lang in ("ru", "en"):
        for dark in (False, True):
            s, size = gen_lockup(lang, dark)
            add("cobrand", write(f"cobrand/lockup-{lang}-{'dark' if dark else 'light'}.svg", s), size,
                (f"Локап с партнёром, {'на тёмном' if dark else 'на светлом'}, {lang.upper()}",
                 f"Partner lockup, {'dark' if dark else 'light'}, {lang.upper()}"), dark, 2)
            s, size = gen_badge(lang, dark)
            add("badges", write(f"cobrand/badge-{lang}-{'dark' if dark else 'light'}.svg", s), size,
                (f"Бейдж партнёра, {'тёмный' if dark else 'светлый'}, {lang.upper()}",
                 f"Partner badge, {'dark' if dark else 'light'}, {lang.upper()}"), dark, 2)
        for key, fn, name in [
            ("post", gen_post, ("Пост 1080×1080", "Post 1080×1080")),
            ("story", gen_story, ("Сторис 1080×1920", "Story 1080×1920")),
            ("slide", gen_slide, ("Слайд 1920×1080", "Slide 1920×1080")),
            ("og", gen_og, ("Превью ссылки 1200×630", "Link preview 1200×630")),
        ]:
            s, size = fn(lang)
            add("templates", write(f"templates/{key}-{lang}.svg", s), size, (f"{name[0]}, {lang.upper()}", f"{name[1]}, {lang.upper()}"))
    for kind, name in [("navy", ("Фон navy-градиент", "Navy gradient background")), ("light", ("Светлый фон", "Light background"))]:
        s, size = gen_bg(kind)
        add("backgrounds", write(f"graphics/background-{kind}.svg", s), size, name, False)

    # растровые файлы (Джи-джи, фото основателя, обложка пресс-кита)
    (FILES / "graphics").mkdir(parents=True, exist_ok=True)
    shutil.copy(ROOT / "assets/gigi/gigi-mascot.png", FILES / "graphics/gigi-mascot.png")
    (FILES / "press").mkdir(parents=True, exist_ok=True)
    photos = []
    for f in sorted((ROOT / "assets/press").glob("*.jpg")):
        shutil.copy(f, FILES / "press" / f.name)
        photos.append(f.name)
    # шрифт страницы (самохост)
    (FILES / "fonts").mkdir(parents=True, exist_ok=True)
    for f in (ROOT / "gg-id/fonts").glob("montserrat-*.woff2"):
        shutil.copy(f, FILES / "fonts" / f.name)
    # тексты о компании и письма одним файлом
    (FILES / "texts").mkdir(parents=True, exist_ok=True)
    md = [f"# Global Generation: тексты и цифры для партнёров ({C.UPDATED})\n",
          "## О компании (RU)\n", C.ABOUT_SHORT[0], "", C.ABOUT_LONG[0], "", C.FOUNDER[0], "",
          "## About (EN)\n", C.ABOUT_SHORT[1], "", C.ABOUT_LONG[1], "", C.FOUNDER[1], "",
          "## Цифры / Key figures\n"]
    md += [f"- {v}: {ru} / {en}" for v, ru, en in C.FIGURES]
    md += [""] + [f"- {ru} / {en}" for ru, en in C.RECOGNITION] + ["", "## Письма партнёрам / Partner emails\n"]
    for key, lang, date, tru, ten, *_rest, body in C.LETTERS:
        md += [f"### {tru} / {ten} ({lang}, {date})\n", body, ""]
    (FILES / "texts/global-generation-about.md").write_text("\n".join(md))
    return reg, photos


# ---------- растровые PNG через Playwright ----------

def rasterize(reg):
    from playwright.sync_api import sync_playwright
    fonts = "".join(
        f"@font-face{{font-family:Montserrat;src:url('file://{f}') format('woff2');font-weight:100 900;unicode-range:{rng}}}"
        for f, rng in [(FILES / "fonts/montserrat-latin.woff2", "U+0000-00FF,U+2000-206F,U+20AC,U+2122,U+2212,U+00D7"),
                       (FILES / "fonts/montserrat-latin-ext.woff2", "U+0100-024F,U+1E00-1EFF"),
                       (FILES / "fonts/montserrat-cyrillic.woff2", "U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116")])
    with sync_playwright() as p:
        b = p.chromium.launch()
        for items in reg.values():
            for a in items:
                svg = (FILES / a["svg"]).read_text()
                scale = a["scale"]
                pg = b.new_page(viewport={"width": a["w"], "height": a["h"]}, device_scale_factor=scale)
                pg.set_content(f"<html><head><style>{fonts}html,body{{margin:0;background:transparent}}svg{{display:block}}</style></head>"
                               f"<body>{svg}</body></html>")
                pg.evaluate("document.fonts.ready")
                pg.wait_for_timeout(150)
                png = a["svg"].rsplit(".", 1)[0] + ".png"
                pg.locator("svg").first.screenshot(path=str(FILES / png), omit_background=True)
                a["png"] = png
                a["pw"], a["ph"] = round(a["w"] * scale), round(a["h"] * scale)
                pg.close()
        b.close()


# ---------- страница ----------

NAV = [
    ("about", ("О компании", "About"), [("who", ("Кто мы", "Who we are")), ("figures", ("Цифры", "Key figures")), ("letters", ("Письма партнёрам", "Partner emails"))]),
    ("brand", ("Бренд", "Brand"), [("logos", ("Логотип", "Logo")), ("space", ("Поле и размер", "Clear space")), ("colors", ("Цвета", "Colors")), ("type", ("Шрифт", "Typography")), ("misuse", ("Так нельзя", "Don'ts"))]),
    ("graphics", ("Графика", "Graphics"), [("icons", ("Иконка", "App icon")), ("gigi", ("Джи-джи", "Gigi")), ("backgrounds", ("Фоны", "Backgrounds"))]),
    ("cobranding", ("Ко-брендинг", "Co-branding"), [("lockups", ("Локап с партнёром", "Partner lockup")), ("badges", ("Бейдж партнёра", "Partner badge")), ("corules", ("Правила", "Rules"))]),
    ("templatesg", ("Шаблоны", "Templates"), [("templates", ("Соцсети и слайды", "Social and slides"))]),
    ("press", ("Пресса", "Press"), [("pubs", ("Публикации", "Publications")), ("quotes", ("Цитаты", "Quotes")), ("photos", ("Фото основателя", "Founder photos")), ("contact", ("Контакт", "Contact"))]),
    ("voiceg", ("Голос бренда", "Brand voice"), [("voice", ("Как мы пишем", "How we write"))]),
]

COLORS = [
    ("#12284c", "Navy", ("Главный: заголовки, текст, кнопки", "Primary: headlines, text, buttons")),
    ("#13445d", "Logo navy", ("Цвет логотипа", "Logo colour")),
    ("#2f6bb0", "Blue", ("Акценты, ссылки, градиенты", "Accents, links, gradients")),
    ("#4b8fd6", "Sky", ("Светлый край градиента", "Light end of gradients")),
    ("#009cdc", "Bright blue", ("Кнопки в письмах", "Email buttons")),
    ("#eaf6fc", "Ice", ("Светлые фоны секций", "Light section backgrounds")),
    ("#5a6a85", "Slate", ("Основной текст", "Body text")),
    ("#ffffff", "White", ("Карточки и логотип на тёмном", "Cards and knockout logo")),
]


def card(a, group_label):
    name_ru, name_en = a["name"]
    sm = ' class="sm"' if a["w"] < 100 else ""
    prev = f'<img{sm} src="files/{a["svg"]}" alt="{esc(name_ru)}" loading="lazy">'
    meta = f'SVG • {a["w"]}×{a["h"]}'
    dl = (f'<a class="dl" href="files/{a["svg"]}" download>{icon("download", 14)}SVG</a>'
          f'<a class="dl" href="files/{a["png"]}" download>{icon("download", 14)}PNG</a>')
    return (f'<figure class="card" data-q="{esc((name_ru + " " + name_en + " " + group_label).lower())}">'
            f'<div class="pv{" dark" if a["dark"] else ""}">{prev}</div>'
            f'<figcaption><div class="nm">{t(name_ru, name_en)}</div><div class="mt">{meta}</div><div class="dls">{dl}</div></figcaption></figure>')


def raster_card(rel, name, meta, dark=False, contain=True):
    return (f'<figure class="card" data-q="{esc((name[0] + " " + name[1]).lower())}">'
            f'<div class="pv{" dark" if dark else ""}{" cover" if not contain else ""}"><img src="files/{rel}" alt="{esc(name[0])}" loading="lazy"></div>'
            f'<figcaption><div class="nm">{t(*name)}</div><div class="mt">{meta}</div>'
            f'<div class="dls"><a class="dl" href="files/{rel}" download>{icon("download", 14)}{rel.rsplit(".", 1)[1].upper()}</a></div></figcaption></figure>')


def copy_block(ru, en, cid):
    return (f'<div class="txt"><p class="ru" id="{cid}-ru">{esc(ru)}</p><p class="en" id="{cid}-en">{esc(en)}</p>'
            f'<button class="cp" data-copy="{cid}">{icon("copy", 14)}{t("Скопировать", "Copy")}</button></div>')


def sec(id_, title, lead=""):
    return (f'<section class="s" id="{id_}"><h2>{title}</h2>' + (f'<p class="lead">{lead}</p>' if lead else ""))


def page(reg, photos):
    misuse_logo_red = LOGO_NAVY.replace('fill="#13445d"', 'fill="#d9480f"')
    H = []
    # Кто мы
    H.append(f'<div class="grp" id="about"><div class="eyebrow">{t("О компании", "About")}</div>')
    H.append(sec("who", t("Кто мы", "Who we are"), t("Готовые тексты о компании. Берите как есть, цифры только из раздела «Цифры».",
                                                     "Ready-to-use company descriptions. Use as is; take figures only from Key figures.")))
    H.append(f'<h3>{t("В одну строку", "One line")}</h3>' + copy_block(*C.ABOUT_SHORT, "short"))
    H.append(f'<h3>{t("Абзац для публикаций и писем", "Paragraph for articles and emails")}</h3>' + copy_block(*C.ABOUT_LONG, "long"))
    H.append(f'<h3>{t("Основатель", "Founder")}</h3>' + copy_block(*C.FOUNDER, "founder") + "</section>")
    # Цифры
    H.append(sec("figures", t("Цифры", "Key figures"), t(f"Официальные цифры на {C.UPDATED}. Другие цифры о Global Generation в публикациях не используем.",
                                                         f"Official figures as of {C.UPDATED}. Please do not publish other figures about Global Generation.")))
    H.append('<div class="figs">' + "".join(
        f'<div class="fig" data-q="{esc((v + " " + ru + " " + en).lower())}"><div class="fv">{esc(v)}</div><div class="fl">{t(ru, en)}</div></div>'
        for v, ru, en in C.FIGURES) + "</div>")
    H.append('<ul class="rec">' + "".join(f'<li>{icon("circle-check", 18)}<span>{t(ru, en)}</span></li>' for ru, en in C.RECOGNITION) + "</ul></section>")
    # Письма
    H.append(sec("letters", t("Письма партнёрам", "Partner emails"), t("Как Лев Авдошин представлял Global Generation партнёрам на русском и английском. Шаблоны для своих писем: имена и названия в квадратных скобках.",
                                                                     "How Lev Avdoshin introduced Global Generation to partners in English and Russian. Use as templates; replace names in square brackets.")))
    H.append('<div class="letters">')
    for key, lang, date, tru, ten, wru, wen, nru, nen, body in C.LETTERS:
        arch = " arch" if "Архив" in nru else ""
        H.append(f'<details class="letter" data-q="{esc((tru + " " + ten + " " + wru + " " + lang).lower())}"><summary>'
                 f'<span class="lg">{lang}</span><span class="lt"><b>{t(tru, ten)}</b><small>{t(wru, wen)} · {date}</small></span>'
                 f'<span class="tag{arch}">{t(nru, nen)}</span>{icon("chevron-down", 18)}</summary>'
                 f'<pre id="letter-{key}">{esc(body)}</pre><button class="cp" data-copy="letter-{key}">{icon("copy", 14)}{t("Скопировать письмо", "Copy email")}</button></details>')
    H.append(f'<a class="dlbig" href="files/texts/global-generation-about.md" download>{icon("download", 16)}{t("Все тексты и цифры одним файлом (.md)", "All texts and figures in one file (.md)")}</a>')
    H.append("</div></section></div>")

    # Бренд
    H.append(f'<div class="grp" id="brand"><div class="eyebrow">{t("Бренд", "Brand")}</div>')
    H.append(sec("logos", t("Логотип", "Logo"), t("Логотип один: знак и надпись GLOBAL GENERATION. Navy на светлом, белый на тёмном. Других цветов и своих версий нет.",
                                                 "One logo: the mark and the GLOBAL GENERATION wordmark. Navy on light, white on dark. No other colours or versions.")))
    H.append('<div class="grid">' + "".join(card(a, "logo логотип") for a in reg["logos"]) + "</div></section>")
    # Поле и размер
    lw = 420; lh = round(lw * LOGO_H / LOGO_W); pad = round(lh / 2)
    H.append(sec("space", t("Поле и минимальный размер", "Clear space and minimum size"),
                 t("Вокруг логотипа держим свободное поле не меньше половины высоты знака. Ничего не ставим ближе: текст, фото, края макета.",
                   "Keep clear space of at least half the mark height around the logo. Nothing goes closer: text, photos or the edge of the layout.")))
    H.append(f'<div class="space"><div class="spbox" style="padding:{pad}px"><div class="spin">{nest(LOGO_NAVY, 0, 0, lw, lh)}</div>'
             f'<span class="x x1">x/2</span><span class="x x2">x/2</span></div>'
             f'<ul class="rules"><li><b>{t("Экран", "Screen")}</b>{t("горизонтальный логотип от 120 px по ширине, знак от 24 px", "horizontal logo from 120 px wide, mark from 24 px")}</li>'
             f'<li><b>{t("Печать", "Print")}</b>{t("логотип от 30 мм по ширине, знак от 8 мм", "logo from 30 mm wide, mark from 8 mm")}</li>'
             f'<li><b>{t("Фон", "Background")}</b>{t("белый, светлый или navy-градиент; на фото только на спокойном тёмном участке белым", "white, light or navy gradient; on photos only white on a calm dark area")}</li></ul></div></section>')
    # Цвета
    H.append(sec("colors", t("Цвета", "Colors"), t("Navy и сине-голубые градиенты. Нажмите на цвет, чтобы скопировать код.", "Navy and blue gradients. Click a swatch to copy its code.")))
    H.append('<div class="sw">' + "".join(
        f'<button class="swc" data-hex="{hx}" data-q="{esc((nm + " " + hx + " " + r + " " + e).lower())}"><span class="chip" style="background:{hx}"></span>'
        f'<span class="swt"><b>{nm}</b><code>{hx.upper()}</code><small>{t(r, e)}</small></span></button>' for hx, nm, (r, e) in COLORS) + "</div>")
    H.append(f'<h3>{t("Градиенты", "Gradients")}</h3><div class="grads">'
             f'<div class="gr" style="background:linear-gradient(162deg,#1a2a4e 0%,#1a2a4e 40%,#2f6bb0 78%,#4b8fd6 100%)"><span>Navy</span><code>#1A2A4E → #2F6BB0 → #4B8FD6</code></div>'
             f'<div class="gr light" style="background:linear-gradient(180deg,#fdfeff 0%,#f4f9fe 55%,#e2edfb 100%)"><span>Light</span><code>#FDFEFF → #F4F9FE → #E2EDFB</code></div>'
             f'<div class="gr" style="background:linear-gradient(135deg,#009cdc 0%,#0077a8 100%)"><span>CTA</span><code>#009CDC → #0077A8</code></div></div>'
             f'<p class="note">{icon("circle-alert", 16)}{t("Не используем фиолетовый и сиреневый, неоновые и «больничные» пастельные цвета.", "Never use purple or lilac, neon or washed-out pastel colours.")}</p></section>')
    # Шрифт
    H.append(sec("type", t("Шрифт", "Typography"), t("Montserrat во всех материалах: заголовки жирные (700-900), текст 400-500. Шрифт бесплатный, лицензия OFL.",
                                                    "Montserrat everywhere: bold headlines (700-900), body 400-500. Free font, OFL licence.")))
    H.append('<div class="typo"><div class="tA">Aa</div><div class="tS">'
             '<div class="w9">Global Generation</div><div class="w7">Поступление за рубеж с ментором</div>'
             '<div class="w5">Montserrat Regular / Medium / Bold / Black · Кириллица и латиница</div>'
             '<div class="abc">АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЭЮЯ<br>ABCDEFGHIJKLMNOPQRSTUVWXYZ 0123456789</div></div></div>')
    H.append(f'<a class="dlbig" href="https://fonts.google.com/specimen/Montserrat" target="_blank" rel="noopener">{icon("external-link", 16)}{t("Скачать Montserrat (Google Fonts)", "Get Montserrat (Google Fonts)")}</a></section>')
    # Так нельзя
    tiles = [
        (f'<div style="transform:scale(1.2,.62)">{LOGO_NAVY}</div>', ("Растягивать и сжимать", "Stretch or squash")),
        (misuse_logo_red, ("Перекрашивать", "Recolour")),
        (f'<div style="filter:drop-shadow(6px 6px 0 #4b8fd6)">{LOGO_NAVY}</div>', ("Добавлять тени и эффекты", "Add shadows or effects")),
        (f'<div style="transform:rotate(-14deg)">{LOGO_NAVY}</div>', ("Поворачивать", "Rotate")),
        (f'<div class="busy">{LOGO_NAVY}</div>', ("Ставить на пёстрый фон", "Place on busy backgrounds")),
        (f'<div class="rebuild"><span class="mk">{MARK}</span><span>Global Generation</span></div>', ("Пересобирать и менять шрифт", "Rebuild or change the font")),
    ]
    H.append(sec("misuse", t("Так нельзя", "Don'ts"), t("Логотип берём только файлами из раздела «Логотип».", "Use only the files from the Logo section.")))
    H.append('<div class="grid mis">' + "".join(
        f'<figure class="card"><div class="pv mpv">{v}</div><figcaption><div class="nm no">{icon("circle-x", 16)}{t(*n)}</div></figcaption></figure>' for v, n in tiles) + "</div></section></div>")

    # Графика
    H.append(f'<div class="grp" id="graphics"><div class="eyebrow">{t("Графика", "Graphics")}</div>')
    H.append(sec("icons", t("Иконка", "App icon"), t("Знак на фирменном фоне: аватар соцсетей, фавикон, иконка приложения.", "The mark on the brand background: social avatar, favicon, app icon.")))
    H.append('<div class="grid">' + "".join(card(a, "icon иконка") for a in reg["icons"]) +
             raster_card("logo/global-generation-app-icon-512.png", ("Иконка 512×512", "Icon 512×512"), "PNG • 512×512") + "</div></section>")
    H.append(sec("gigi", t("Джи-джи", "Gigi"), t("Маскот и помощник Global Generation. Используем только этот файл как есть: не перекрашиваем, не обрезаем, не кладём в плитки.",
                                               "Global Generation mascot and assistant. Use this file as is: no recolouring, cropping or tiles.")))
    H.append('<div class="grid">' + raster_card("graphics/gigi-mascot.png", ("Джи-джи", "Gigi"), "PNG • 1024×1024") + "</div></section>")
    H.append(sec("backgrounds", t("Фоны", "Backgrounds"), t("Фирменные градиенты 1920×1080 для слайдов, обложек и экранов.", "Brand gradients 1920×1080 for slides, covers and screens.")))
    H.append('<div class="grid">' + "".join(card(a, "background фон") for a in reg["backgrounds"]) + "</div></section></div>")

    # Ко-брендинг
    H.append(f'<div class="grp" id="cobranding"><div class="eyebrow">{t("Ко-брендинг", "Co-branding")}</div>')
    H.append(sec("lockups", t("Локап с партнёром", "Partner lockup"), t("Логотип Global Generation слева, логотип партнёра справа, между ними тонкая линия во всю высоту. Оба логотипа одной высоты.",
                                                                       "Global Generation logo on the left, partner logo on the right, a thin full-height line between them. Both logos the same height.")))
    H.append('<div class="grid wide">' + "".join(card(a, "lockup локап партнёр") for a in reg["cobrand"]) + "</div></section>")
    H.append(sec("badges", t("Бейдж партнёра", "Partner badge"), t("Для сайта, презентаций и писем партнёра: показывает, что вы работаете с Global Generation официально.",
                                                                  "For partner websites, decks and emails: shows you work with Global Generation officially.")))
    H.append('<div class="grid wide">' + "".join(card(a, "badge бейдж партнёр") for a in reg["badges"]) + "</div></section>")
    corules = [
        ("Согласуйте макет", "Перед публикацией пришлите макет на info@global-generations.com, ответим в течение двух рабочих дней.",
         "Get the layout approved", "Send the layout to info@global-generations.com before publishing; we reply within two working days."),
        ("Пишите, кто мы друг другу", "«Официальный партнёр Global Generation» только при действующем договоре. Без договора: «при участии» или «совместно с».",
         "Say what we are to each other", "Use 'Official partner of Global Generation' only under a signed agreement. Otherwise: 'in collaboration with'."),
        ("Не смешивайте логотипы", "Не объединяйте наш знак с вашим в один значок и не ставьте наш логотип мельче вашего.",
         "Keep logos apart", "Do not merge our mark with yours into one symbol and do not make our logo smaller than yours."),
        ("Пароль только для своих", "Не публикуйте ссылку на медиакит и пароль. Новым коллегам доступ даём по запросу.",
         "Keep the password private", "Do not share the media kit link or password publicly. We give access to new colleagues on request."),
    ]
    H.append(sec("corules", t("Правила", "Rules")) + '<div class="cards2">' + "".join(
        f'<div class="rule"><b>{t(a, c)}</b><p>{t(b, d)}</p></div>' for a, b, c, d in corules) + "</div></section></div>")

    # Шаблоны
    H.append(f'<div class="grp" id="templatesg"><div class="eyebrow">{t("Шаблоны", "Templates")}</div>')
    H.append(sec("templates", t("Соцсети и слайды", "Social and slides"), t("Откройте SVG в Figma или Illustrator и замените текст. Шрифт Montserrat.",
                                                                            "Open the SVG in Figma or Illustrator and replace the text. Font: Montserrat.")))
    H.append('<div class="grid">' + "".join(card(a, "template шаблон") for a in reg["templates"]) + "</div></section></div>")

    # Пресса
    H.append(f'<div class="grp" id="press"><div class="eyebrow">{t("Пресса", "Press")}</div>')
    H.append(sec("pubs", t("Публикации", "Publications")) + '<div class="cards2">' + "".join(
        f'<a class="pub" href="{u}" target="_blank" rel="noopener"><small>Forbes Education · {d}</small><b>{esc(ti)}</b><span>{esc(n)}</span>{icon("external-link", 16)}</a>'
        for u, d, ti, n in C.PUBLICATIONS) + "</div></section>")
    H.append(sec("quotes", t("Цитаты Льва Авдошина", "Quotes by Lev Avdoshin"), t("Можно использовать в публикации со ссылкой на автора.", "May be used in publications with attribution.")))
    H.append('<div class="quotes">' + "".join(
        f'<figure class="q" data-q="{esc((tp + " " + qq).lower())}"><figcaption>{esc(tp)}</figcaption><blockquote id="q{i}">{esc(qq)}</blockquote>'
        f'<button class="cp" data-copy="q{i}">{icon("copy", 14)}{t("Скопировать", "Copy")}</button></figure>' for i, (tp, qq) in enumerate(C.QUOTES)) + "</div></section>")
    H.append(sec("photos", t("Фото основателя", "Founder photos"), t(C.FOUNDER[0], C.FOUNDER[1])))
    H.append('<div class="grid">' + raster_card("press/lev-avdoshin-library.jpg", ("Лев Авдошин, библиотека", "Lev Avdoshin, library"), "JPG • 720×720", contain=False)
             + raster_card("press/lev-avdoshin-portrait.jpg", ("Лев Авдошин, портрет", "Lev Avdoshin, portrait"), "JPG • 700×700", contain=False)
             + raster_card("press/global-generation-press-cover.jpg", ("Обложка пресс-кита", "Press kit cover"), "JPG • 1200×630", contain=False) + "</div></section>")
    H.append(sec("contact", t("Контакт", "Contact")) +
             f'<div class="contact"><div><b>{t("Пресса и партнёрства", "Press and partnerships")}</b><p>{t("Комментарий, интервью, совместный проект или согласование макета: напишите с темой и сроком.", "Comments, interviews, joint projects or layout approval: write with the topic and deadline.")}</p></div>'
             f'<a class="btn" href="mailto:{C.CONTACT}">{icon("mail", 16)}{C.CONTACT}</a></div></section></div>')

    # Голос
    H.append(f'<div class="grp" id="voiceg"><div class="eyebrow">{t("Голос бренда", "Brand voice")}</div>')
    H.append(sec("voice", t("Как мы пишем", "How we write")) + '<div class="cards2">' + "".join(
        f'<div class="rule" data-q="{esc((a + " " + b + " " + c).lower())}"><b>{t(a, c)}</b><p>{t(b, d)}</p></div>' for a, b, c, d in C.VOICE) + "</div></section></div>")

    nav = "".join(
        f'<div class="ng"><a class="ngt" href="#{gid}">{t(*gt)}</a>' + "".join(f'<a class="ni" href="#{iid}">{t(*it)}</a>' for iid, it in items) + "</div>"
        for gid, gt, items in NAV)
    return TEMPLATE.replace("{{NAV}}", nav).replace("{{BODY}}", "\n".join(H)).replace("{{LOGO}}", nest(LOGO_NAVY, 0, 0, 119, 30)) \
        .replace("{{UPDATED}}", C.UPDATED).replace("{{ICON_SEARCH}}", icon("search", 16)).replace("{{ICON_DL}}", icon("download", 16)) \
        .replace("{{ICON_CHECK}}", icon("check", 16)).replace("{{CONTACT}}", C.CONTACT)


TEMPLATE = (ROOT / "src" / "mediakit_template.html").read_text()


def build_zip():
    z = FILES / "global-generation-mediakit.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(FILES.rglob("*")):
            if f.is_file() and f != z and "fonts" not in f.parts:
                zf.write(f, "global-generation-mediakit/" + str(f.relative_to(FILES)))
    return z


def main():
    reg, photos = build_files()
    rasterize(reg)
    (OUT / "index.html").write_text(page(reg, photos))
    z = build_zip()
    (OUT / "manifest.json").write_text(json.dumps(
        {"updated": C.UPDATED, "assets": {k: [{"svg": a["svg"], "png": a["png"]} for a in v] for k, v in reg.items()}}, ensure_ascii=False, indent=1))
    n = sum(1 for f in FILES.rglob("*") if f.is_file())
    print(f"mediakit: {OUT / 'index.html'} · файлов {n} · zip {z.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()

"""Медиакит для партнёров: mediakit/index.html + mediakit/files/** (структура бренд-портала Lingo, вид = дизайн-код index.html).

Запуск: uv run --with playwright python src/build_mediakit.py
Контент (цифры, тексты, письма) в src/mediakit_content.py. Логотипы, фавиконы, GG ID и токены берутся как есть из assets/ и gg-id/,
снимки продуктов и форматов из assets/mediakit (обновляет src/mediakit_shots.py). Шаблоны соцсетей повторяют карточки Маяка:
белая карточка, плоская navy-панель с цифрой, плашка темы, логотип в углу. Своих градиентов нет: только четыре из дизайн-кода.
Выкладка: src/deploy_mediakit.sh (только по «деплой» Лёва).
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
SHOTS = ROOT / "assets/mediakit"

LOGO_NAVY = (ROOT / "assets/logo/global-logo-navy.svg").read_text()
LOGO_WHITE = (ROOT / "assets/logo/global-logo-white.svg").read_text()
MARK = (ROOT / "assets/logo/gg-mark.svg").read_text()
LOGO_W, LOGO_H = 777, 196
FONT = "Montserrat, Arial, sans-serif"
# токены дизайн-кода (assets/tokens/gg-tokens.css)
NAVY, SKY_INK, SKY_SOFT, PAGE = "#13445d", "#0077a8", "#e6f5fc", "#eef3f9"
SFG, MFG, BORDER = "#334155", "#64748b", "#e2e8f0"

# короткое имя сервиса рядом с логотипом (ключи = assets/favicons/manifest.json)
SVC_SHORT = {
    "akb": "АКБ", "pulse": "Пульс", "cabinet": "Кабинет ментора", "portal": "Студенческий портал", "apply": "Анкета",
    "deck": "Презентация", "notetaker": "Слоты", "careers": "Вакансии", "covers": "Конкурс обложек", "merch": "Мерч",
    "task": "Тестовое задание", "legal": "Юротдел", "accounting": "Бухгалтерия", "onboarding": "Онбординг",
    "reporter": "Репортер", "levauth": "Сервисы", "strategy": "Стратегия", "llm": "LLM-расходы", "production": "Продакшн",
    "studio": "Студия", "scripts": "Horizontal Scripts", "youtube": "YouTube-трекер", "infracost": "Инфра-косты",
    "paid": "Paid", "publisher": "YT Publisher", "guide": "Руководство", "crmchats": "CRM-чаты", "team": "Структура команды",
}
# контуры сервисов (дизайн-код, раздел «Сервисы»)
CONTOURS = [
    ("#13445d", "Менторский", "АКБ, Пульс, Кабинет ментора, Качество менторства"),
    ("#009CDC", "Студенческий", "Студенческий портал, порталы стран, Маяк, Джи-джи"),
    ("#0077a8", "Операционный", "Юротдел, Бухгалтерия, Репортер, Онбординг"),
    ("#1e293b", "Ядро", "GG ID, Сервисы, Стратегия, LLM-расходы"),
]
# продукты и страницы: снимок assets/mediakit/products/<key>.jpg
PRODUCTS = [
    ("site", "Сайт Global Generation", "Global Generation website", "global-generations.com", ("Сайт", "Website"),
     ("Главная: услуги, менторы, кейсы и бесплатная консультация", "Home: services, mentors, cases and a free consultation")),
    ("usa", "Поступление в США", "Admissions to the USA", "global-generations.com/usa", ("Лендинг", "Landing"),
     ("Бакалавриат, магистратура и PhD в США с финансированием", "Bachelor's, master's and PhD in the USA with funding")),
    ("premium", "Premium", "Premium", "global-generations.com/premium", ("Лендинг", "Landing"),
     ("Личная команда менторов до оффера", "A personal mentor team until the offer")),
    ("strany", "18 стран", "18 countries", "global-generations.com/strany", ("Лендинг", "Landing"),
     ("Подбор страны и вуза под профиль, бюджет и цели", "Country and university matching by profile, budget and goals")),
    ("universities", "Вузы и рейтинги", "Universities and rankings", "global-generations.com/universities", ("Каталог", "Catalogue"),
     ("Карточки вузов и рейтинги QS, THE и ARWU по странам", "University profiles and QS, THE and ARWU rankings by country")),
    ("blog", "Блог", "Blog", "global-generations.com/blog", ("Контент", "Content"),
     ("Статьи о поступлении, экзаменах, стипендиях и странах", "Articles on admissions, exams, scholarships and countries")),
    ("students", "Портал студента", "Student portal", "students.global-generations-edu.com", ("Продукт", "Product"),
     ("Карта студента: задания ментора, сроки, вузы и материалы", "Student map: mentor tasks, deadlines, universities and materials")),
    ("japan", "Порталы стран", "Country portals", "japan.global-generations-edu.com и ещё 15", ("Продукт", "Product"),
     ("16 порталов: Япония, Великобритания, Канада, Франция, Германия и другие", "16 portals: Japan, UK, Canada, France, Germany and more")),
    ("slots", "Запись к ментору", "Mentor booking", "slots.global-generations.com", ("Продукт", "Product"),
     ("Студенты записываются к своему ментору", "Students book sessions with their mentor")),
    ("apply", "Анкета перед встречей", "Pre-meeting form", "apply.global-generations-edu.com", ("Продукт", "Product"),
     ("Анкета, чтобы ментор пришёл на первую встречу с готовым планом", "A form so the mentor comes to the first call with a plan")),
    ("careers", "Вакансии", "Careers", "global-generations.com/careers", ("Команда", "Team"),
     ("Открытые вакансии и тестовые задания", "Open roles and test tasks")),
    ("merch", "Мерч", "Merch", "global-generations.com/merch", ("Магазин", "Store"),
     ("Одежда, аксессуары и подарочные наборы с монограммой GG", "Clothing, accessories and gift sets with the GG monogram")),
]


def esc(s):
    return html.escape(s, quote=True)


def t(ru, en=None):
    """Двуязычный текст: переключатель RU/EN прячет лишний язык."""
    if en is None or en == ru:
        return esc(ru)
    return f'<span class="ru">{esc(ru)}</span><span class="en">{esc(en)}</span>'


def icon(name, size=16):
    s = (ICONS / f"{name}.svg").read_text()
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S).strip()
    s = re.sub(r'width="\d+"', f'width="{size}"', s, count=1)
    s = re.sub(r'height="\d+"', f'height="{size}"', s, count=1)
    return s.replace("<svg", '<svg aria-hidden="true" class="i"', 1)


def nest(svg, x, y, w, h):
    """Вставить готовый SVG (логотип, знак) внутрь другого SVG без перерисовки."""
    s = re.sub(r"<\?xml.*?\?>", "", svg)
    s = re.sub(r'\s(width|height)="[^"]*"', "", s, count=2)
    return s.replace("<svg", f'<svg x="{x}" y="{y}" width="{w}" height="{h}"', 1)


def text(x, y, s, size, weight=700, fill="#fff", anchor="start", spacing=0):
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    return (f'<text x="{round(x, 1)}" y="{round(y, 1)}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}"{ls}>{esc(s)}</text>')


def svg_doc(w, h, body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f"<defs>{defs}</defs>{body}</svg>")


def logo_at(x, y, w, white=False):
    h = round(w * LOGO_H / LOGO_W, 2)
    return nest(LOGO_WHITE if white else LOGO_NAVY, round(x, 1), round(y, 1), w, h)


# ---------- шрифт и замер текста (ширина локапов и плашек) ----------

FONT_CSS = ""


def font_css(base, inline=False):
    """inline: шрифт в data:, иначе about:blank в Playwright не грузит file://."""
    import base64

    def src(f):
        return "data:font/woff2;base64," + base64.b64encode((FILES / "fonts" / f).read_bytes()).decode() if inline else f"{base}/{f}"
    return "".join(
        f"@font-face{{font-family:Montserrat;src:url('{src(f)}') format('woff2');font-weight:100 900;font-display:swap;unicode-range:{rng}}}"
        for f, rng in [("montserrat-latin.woff2", "U+0000-00FF,U+2000-206F,U+20AC,U+20BD,U+2122,U+2212,U+00D7"),
                       ("montserrat-latin-ext.woff2", "U+0100-024F,U+1E00-1EFF"),
                       ("montserrat-cyrillic.woff2", "U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116")])


def measure(items):
    """items: [(текст, размер, вес, разрядка)] -> ширины в px."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        pg.set_content(f"<style>{FONT_CSS}</style><body></body>")
        widths = pg.evaluate("""async (items) => {
            for (const w of [500, 600, 700]) await document.fonts.load(w + ' 20px Montserrat', 'Аа Aa');
            await document.fonts.ready;
            return items.map(([s, size, w, ls]) => { const e = document.createElement('span');
              e.style.cssText = `font:${w} ${size}px Montserrat;letter-spacing:${ls}px;white-space:nowrap;position:absolute`;
              e.textContent = s; document.body.appendChild(e); const r = e.getBoundingClientRect().width; e.remove(); return r; });
        }""", items)
        b.close()
    return widths


# ---------- генерируемые SVG ----------

TEMPL = {
    "ru": dict(num="18", cap="стран", pill="ТЕМА · РАЗДЕЛ", h=("Заголовок в одну", "или две строки"), body="Одна мысль, одно предложение.",
               call="Дальше: следующий шаг и срок", partner="Логотип партнёра", badge=("ОФИЦИАЛЬНЫЙ ПАРТНЁР", "Global Generation")),
    # превью ссылки global-generations.com/mediakit (в Web-Main-Site как media/img/og-mediakit.jpg)
    "og": dict(num="30+", cap="стран", pill="ДЛЯ ПАРТНЁРОВ", h=("Медиакит", "Global Generation"), body="Логотип, продукты, сервисы и цифры",
               call="Вход по паролю партнёра"),
    "en": dict(num="18", cap="countries", pill="TOPIC · SECTION", h=("Your headline in one", "or two lines"), body="One idea, one sentence.",
               call="Next: the next step and the date", partner="Partner logo", badge=("OFFICIAL PARTNER OF", "Global Generation")),
}
SHADOW = '<filter id="sh" x="-10%" y="-10%" width="120%" height="135%"><feDropShadow dx="0" dy="16" stdDeviation="22" flood-color="#13445d" flood-opacity=".14"/></filter>'
PILL_W = {}  # (lang, size) -> ширина текста плашки


def pill(x, y, s, size, lang):
    tw = PILL_W[(lang, size)]
    h = round(size * 2.4)
    pad = round(size * 1.1)
    return (f'<rect x="{round(x, 1)}" y="{round(y, 1)}" width="{round(tw + pad * 2)}" height="{h}" rx="{h / 2}" fill="{NAVY}"/>'
            + text(x + pad, y + h / 2 + size * .36, s, size, 700, "#fff", spacing=round(size * .1, 1)))


def card_frame(w, h, inset, r, panel):
    """Фон страницы, белая карточка с тенью, плоская navy-панель внутри по клипу карточки."""
    cx, cy, cw, ch = inset, inset, w - 2 * inset, h - 2 * inset
    defs = SHADOW + f'<clipPath id="cc"><rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="{r}"/></clipPath>'
    px, py, pw, ph = panel
    body = (f'<rect width="{w}" height="{h}" fill="{PAGE}"/>'
            f'<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="{r}" fill="#fff" filter="url(#sh)"/>'
            f'<g clip-path="url(#cc)"><rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="{NAVY}"/></g>')
    return defs, body


def gen_wide(lang, w, h, k, d=None):
    """Слайд 1920×1080 и превью ссылки 1200×630: navy-панель слева, текст справа (как карточки Маяка)."""
    d = d or TEMPL[lang]
    ins, pw = round(60 * k), round(640 * k)
    defs, body = card_frame(w, h, ins, round(40 * k), (ins, ins, pw, h - 2 * ins))
    mx = ins + pw / 2
    body += text(mx, h / 2 + 50 * k, d["num"], round(260 * k), 700, "#fff", "middle", -round(8 * k))
    body += text(mx, h / 2 + 140 * k, d["cap"], round(44 * k), 700, "#fff", "middle")
    x = ins + pw + round(100 * k)
    y0 = h / 2 - 250 * k
    body += pill(x, y0, d["pill"], round(24 * k) if k == 1 else 16, lang)
    body += text(x, y0 + 170 * k, d["h"][0], round(76 * k), 700, NAVY, spacing=-round(1.5 * k, 1))
    body += text(x, y0 + 262 * k, d["h"][1], round(76 * k), 700, NAVY, spacing=-round(1.5 * k, 1))
    body += text(x, y0 + 340 * k, d["body"], round(36 * k), 500, SFG)
    cw = w - ins - x - round(80 * k)
    body += f'<rect x="{x}" y="{round(y0 + 390 * k, 1)}" width="{cw}" height="{round(96 * k)}" rx="{round(20 * k)}" fill="{SKY_SOFT}"/>'
    body += text(x + 34 * k, y0 + 450 * k, d["call"], round(32 * k), 600, NAVY)
    lw = round(240 * k)
    body += logo_at(w - ins - round(48 * k) - lw, h - ins - round(44 * k) - lw * LOGO_H / LOGO_W, lw)
    return svg_doc(w, h, body, defs), (w, h)


def gen_tall(lang, w, h, panel_h, k):
    """Пост 1080×1080 и сторис 1080×1920: navy-панель сверху, текст снизу."""
    d = TEMPL[lang]
    ins = 48
    defs, body = card_frame(w, h, ins, 44, (ins, ins, w - 2 * ins, panel_h))
    my = ins + panel_h / 2
    body += text(w / 2, my + 70 * k, d["num"], round(280 * k), 700, "#fff", "middle", -round(8 * k))
    body += text(w / 2, my + 150 * k, d["cap"], round(46 * k), 700, "#fff", "middle")
    x = ins + 64
    y0 = ins + panel_h + round(64 * k)
    body += pill(x, y0, d["pill"], 24, lang)
    body += text(x, y0 + 150 * k, d["h"][0], round(64 * k), 700, NAVY, spacing=-1.4)
    body += text(x, y0 + 230 * k, d["h"][1], round(64 * k), 700, NAVY, spacing=-1.4)
    body += text(x, y0 + 300 * k, d["body"], round(34 * k), 500, SFG)
    lw = 230
    body += logo_at(w - ins - 56 - lw, h - ins - 48 - lw * LOGO_H / LOGO_W, lw)
    return svg_doc(w, h, body, defs), (w, h)


def gen_lockup_service(name, white, tw):
    """Логотип + тонкая линия во всю высоту + название сервиса semibold (дизайн-код, «Один логотип на всё»)."""
    lh, pad, gap, size = 120, 24, 44, 64
    lw = round(lh * LOGO_W / LOGO_H, 2)
    lx = round(pad + lw + gap, 1)
    w, h = round(lx + gap + tw + pad), lh + 2 * pad
    col = "#ffffff" if white else NAVY
    body = nest(LOGO_WHITE if white else LOGO_NAVY, pad, pad, lw, lh)
    body += f'<rect x="{lx}" y="{pad}" width="2" height="{lh}" fill="{col}" fill-opacity="{.35 if white else .2}"/>'
    body += text(lx + gap, pad + lh / 2 + size * .36, name, size, 600, col)
    return svg_doc(w, h, body), (w, h)


def gen_lockup_partner(lang, dark):
    d = TEMPL[lang]; w, h = 1240, 260
    lw = 713; line = "#ffffff" if dark else NAVY
    ph = "#ffffff" if dark else MFG
    body = nest(LOGO_WHITE if dark else LOGO_NAVY, 40, 40, lw, 180)
    x = 40 + lw + 48
    body += f'<rect x="{x}" y="40" width="2" height="180" fill="{line}" fill-opacity="{.35 if dark else .2}"/>'
    px = x + 48
    body += (f'<rect x="{px}" y="40" width="{w - px - 40}" height="180" rx="20" fill="none" stroke="{ph}" '
             f'stroke-opacity=".6" stroke-width="2" stroke-dasharray="10 8"/>')
    body += text(px + (w - px - 40) / 2, 140, d["partner"], 28, 600, ph, "middle")
    return svg_doc(w, h, body), (w, h)


def gen_badge(lang, dark):
    d = TEMPL[lang]; w, h = 620, 160
    fill, stroke = (NAVY, NAVY) if dark else ("#ffffff", BORDER)
    small, big = ("#8fd3f0", "#ffffff") if dark else (SKY_INK, NAVY)
    mark = MARK.replace(NAVY, "#ffffff") if dark else MARK
    body = f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{(h - 2) / 2}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
    body += nest(mark, 26, 26, 108, 108)
    body += text(160, 70, d["badge"][0], 21, 700, small, spacing=2.2) + text(160, 116, d["badge"][1], 40, 700, big)
    return svg_doc(w, h, body), (w, h)


def write(rel, content):
    p = FILES / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content)
    return rel


def copy(src, rel):
    p = FILES / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(src, p)
    return rel


def build_files(manifest):
    """Кладёт файлы для скачивания. Возвращает реестр SVG для растеризации и список фавиконов."""
    global FONT_CSS
    if FILES.exists():
        shutil.rmtree(FILES)
    for f in (ROOT / "gg-id/fonts").glob("montserrat-*.woff2"):
        copy(f, f"fonts/{f.name}")
    FONT_CSS = font_css("", inline=True)
    reg = {}

    def add(group, rel, size, name, dark=False, png_scale=1):
        reg.setdefault(group, []).append(dict(svg=rel, w=size[0], h=size[1], name=name, dark=dark, scale=png_scale))

    # логотип как есть, без перерисовки
    for src, rel, name, dark in [
        ("assets/logo/global-logo-navy.svg", "logo/global-generation-logo-navy.svg", ("Основной, navy", "Primary, navy"), False),
        ("assets/logo/global-logo-white.svg", "logo/global-generation-logo-white.svg", ("На тёмном, белый", "Knockout, white"), True),
        ("assets/logo/gg-mark.svg", "logo/global-generation-mark.svg", ("Знак", "Mark"), False),
    ]:
        copy(ROOT / src, rel)
        size = (LOGO_W, LOGO_H) if "logo-" in rel else (39, 39)
        add("logos", rel, size, name, dark, png_scale=(2000 / size[0]) if size[0] > 100 else (512 / 39))
    copy(ROOT / "assets/favicons/root.svg", "logo/global-generation-app-icon.svg")
    add("logos", "logo/global-generation-app-icon.svg", (39, 39), ("Иконка и фавикон", "App icon and favicon"), png_scale=512 / 39)

    # сервисы: локапы «логотип | название» и фавиконы (SVG, PNG 32-512, ICO)
    keys = {m["key"] for m in manifest}
    names = [(k, v) for k, v in SVC_SHORT.items() if k in keys]
    pills = [(l, s) for l in ("ru", "en") for s in (24, 16)] + [("og", 16)]
    widths = measure([(v, 64, 600, 0) for _, v in names] + [(TEMPL[l]["pill"], s, 700, round(s * .1, 1)) for l, s in pills])
    for (k, v), tw in zip(names, widths):
        for white in (False, True):
            s, size = gen_lockup_service(v, white, tw)
            add("lockups", write(f"services/lockups/{k}-{'white' if white else 'navy'}.svg", s), size, (v, v), white, 2)
    for key, tw in zip(pills, widths[len(names):]):
        PILL_W[key] = tw
    favs = []
    for m in manifest:
        k = m["key"]
        if k == "gg-id":  # в манифесте он среди внутренних, в медиаките рядом с сайтом
            m = dict(m, name="GG ID: вход во все сервисы", host="id.global-generations-edu.com", family="core")
        if k == "root":
            m = dict(m, host="global-generations.com")
        e = dict(key=k, name=m["name"], host=m["host"], family=m["family"], svg=copy(ROOT / m["favicon"], f"services/favicons/{k}.svg"))
        e["png"] = copy(ROOT / m["png"]["512"], f"services/favicons/png/{k}-512.png")
        for sz in ("32", "180"):
            copy(ROOT / m["png"][sz], f"services/favicons/png/{k}-{sz}.png")
        e["ico"] = copy(ROOT / m["ico"], f"services/favicons/ico/{k}.ico") if m.get("ico") else None
        favs.append(e)

    # GG ID: знак-пилюля, иконки, экраны
    for src, rel, name, dark, size in [
        ("assets/logo/gg-id-pill.svg", "gg-id/gg-id-pill.svg", ("GG ID, navy", "GG ID, navy"), False, (361, 156)),
        ("assets/logo/gg-id-pill-dark.svg", "gg-id/gg-id-pill-dark.svg", ("GG ID на тёмном", "GG ID on dark"), True, (361, 156)),
        ("assets/logo/gg-id-pill-icon.svg", "gg-id/gg-id-icon.svg", ("Иконка входа", "Sign-in icon"), False, (100, 100)),
        ("assets/logo/gg-id-pill-app-icon.svg", "gg-id/gg-id-app-icon.svg", ("Иконка приложения", "App icon"), False, (100, 100)),
    ]:
        copy(ROOT / src, rel)
        add("ggid", rel, size, name, dark, png_scale=(1200 / size[0]) if size[0] > 200 else 5.12)
    for f in (SHOTS / "ggid").iterdir():
        copy(f, f"gg-id/screens/{f.name}")

    # продукты, форматы, токены
    for f in (SHOTS / "products").glob("*.jpg"):
        copy(f, f"products/{f.name}")
    for f in (SHOTS / "formats").iterdir():
        copy(f, f"formats/{f.name}")
    copy(ROOT / "assets/tokens/gg-tokens.css", "tokens/gg-tokens.css")

    # ко-брендинг и шаблоны (RU/EN)
    for lang in ("ru", "en"):
        for dark in (False, True):
            s, size = gen_lockup_partner(lang, dark)
            add("cobrand", write(f"cobrand/lockup-{lang}-{'dark' if dark else 'light'}.svg", s), size,
                (f"Локап с партнёром, {'на тёмном' if dark else 'на светлом'}, {lang.upper()}",
                 f"Partner lockup, {'dark' if dark else 'light'}, {lang.upper()}"), dark, 2)
            s, size = gen_badge(lang, dark)
            add("badges", write(f"cobrand/badge-{lang}-{'dark' if dark else 'light'}.svg", s), size,
                (f"Бейдж партнёра, {'navy' if dark else 'белый'}, {lang.upper()}",
                 f"Partner badge, {'navy' if dark else 'white'}, {lang.upper()}"), dark, 2)
        for key, gen, name in [
            ("post", lambda l: gen_tall(l, 1080, 1080, 430, 1), ("Пост 1080×1080", "Post 1080×1080")),
            ("story", lambda l: gen_tall(l, 1080, 1920, 900, 1.15), ("Сторис 1080×1920", "Story 1080×1920")),
            ("slide", lambda l: gen_wide(l, 1920, 1080, 1), ("Слайд 1920×1080", "Slide 1920×1080")),
            ("og", lambda l: gen_wide(l, 1200, 630, .6), ("Превью ссылки 1200×630", "Link preview 1200×630")),
        ]:
            s, size = gen(lang)
            add("templates", write(f"templates/{key}-{lang}.svg", s), size, (f"{name[0]}, {lang.upper()}", f"{name[1]}, {lang.upper()}"))

    s, size = gen_wide("og", 1200, 630, .6, TEMPL["og"])
    add("og", write("press/og-mediakit.svg", s), size, ("Превью ссылки на медиакит", "Media kit link preview"))
    copy(ROOT / "assets/gigi/gigi-mascot.png", "graphics/gigi-mascot.png")
    for f in sorted((ROOT / "assets/press").glob("lev-avdoshin-*.jpg")):  # старая обложка пресс-кита не по дизайн-коду
        copy(f, f"press/{f.name}")
    md = [f"# Global Generation: тексты и цифры для партнёров ({C.UPDATED})\n",
          "## О компании (RU)\n", C.ABOUT_SHORT[0], "", C.ABOUT_LONG[0], "", C.FOUNDER[0], "",
          "## About (EN)\n", C.ABOUT_SHORT[1], "", C.ABOUT_LONG[1], "", C.FOUNDER[1], "",
          "## Цифры / Key figures\n"]
    md += [f"- {v}: {ru} / {en}" for v, ru, en in C.FIGURES]
    md += [""] + [f"- {ru} / {en}" for ru, en in C.RECOGNITION] + ["", "## Письма партнёрам / Partner emails\n"]
    for key, lang, date, tru, ten, *_rest, body in C.LETTERS:
        md += [f"### {tru} / {ten} ({lang}, {date})\n", body, ""]
    write("texts/global-generation-about.md", "\n".join(md))
    return reg, favs


# ---------- растровые PNG через Playwright ----------

def rasterize(reg):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        for items in reg.values():
            for a in items:
                svg = re.sub(r"<\?xml.*?\?>", "", (FILES / a["svg"]).read_text())
                pg = b.new_page(viewport={"width": a["w"], "height": a["h"]}, device_scale_factor=a["scale"])
                pg.set_content(f"<html><head><style>{FONT_CSS}html,body{{margin:0;background:transparent}}"
                               f"svg{{display:block;width:{a['w']}px;height:{a['h']}px}}</style></head><body>{svg}</body></html>")
                pg.evaluate("document.fonts.ready")
                pg.wait_for_timeout(120)
                png = a["svg"].rsplit(".", 1)[0] + ".png"
                pg.locator("svg").first.screenshot(path=str(FILES / png), omit_background=True)
                a["png"] = png
                pg.close()
        b.close()


# ---------- страница ----------

NAV = [
    ("company", ("Компания", "Company"), [("who", ("Кто мы", "Who we are")), ("figures", ("Цифры", "Key figures")),
                                           ("products", ("Продукты и страницы", "Products and pages")), ("letters", ("Письма партнёрам", "Partner emails"))]),
    ("logo", ("Логотип", "Logo"), [("logos", ("Файлы логотипа", "Logo files")), ("space", ("Поле и размер", "Clear space")), ("misuse", ("Так нельзя", "Don'ts"))]),
    ("services", ("Сервисы", "Services"), [("lockups", ("Логотип и название", "Logo and name")), ("contours", ("Контуры", "Contours")),
                                            ("favicons", ("Фавиконы", "Favicons"))]),
    ("ggid", ("GG ID", "GG ID"), [("ggidmark", ("Знак GG ID", "GG ID mark")), ("ggidscreens", ("Вход и карточка", "Sign-in and card"))]),
    ("style", ("Стиль", "Style"), [("colors", ("Цвет", "Colour")), ("gradients", ("Градиенты", "Gradients")), ("type", ("Шрифт", "Typography")),
                                    ("shape", ("Сетка и углы", "Grid and radii")), ("motion", ("Движение", "Motion")), ("components", ("Компоненты", "Components")),
                                    ("gigi", ("Джи-джи", "Gigi"))]),
    ("formats", ("Форматы", "Formats"), [("cards", ("Карточки студентам", "Student cards")), ("docs", ("README, разборы, письма", "README, reports, emails")),
                                          ("onescreen", ("Главная в один экран", "One-screen home")), ("templates", ("Шаблоны соцсетей", "Social templates"))]),
    ("cobranding", ("Ко-брендинг", "Co-branding"), [("plockups", ("Локап с партнёром", "Partner lockup")), ("badges", ("Бейдж партнёра", "Partner badge")),
                                                     ("corules", ("Правила", "Rules"))]),
    ("voiceg", ("Голос", "Voice"), [("voice", ("Два регистра", "Two registers")), ("lexicon", ("Словарь и числа", "Words and numbers")),
                                     ("rules", ("Как мы пишем", "How we write"))]),
    ("press", ("Пресса", "Press"), [("pubs", ("Публикации", "Publications")), ("quotes", ("Цитаты", "Quotes")), ("photos", ("Фото", "Photos")),
                                     ("contact", ("Контакт", "Contact"))]),
]

COLORS = [
    ("#13445d", "Navy", ("Главный: логотип, заголовки, кнопки", "Primary: logo, headlines, buttons")),
    ("#1a5a7a", "Navy hi", ("Наведение на кнопку", "Button hover")),
    ("#0d2f42", "Navy deep", ("Тёмные блоки и подвал", "Dark blocks and footer")),
    ("#009CDC", "Sky", ("Единственный акцент", "The only accent")),
    ("#0077a8", "Sky ink", ("Ссылки и голубой текст", "Links and blue text")),
    ("#e6f5fc", "Sky soft", ("Плашки-подсказки", "Callouts")),
    ("#eef3f9", "Page", ("Фон страницы", "Page background")),
    ("#ffffff", "Card", ("Карточки", "Cards")),
    ("#0f172a", "Text", ("Основной текст", "Body text")),
    ("#334155", "Text 2", ("Вторичный текст", "Secondary text")),
    ("#64748b", "Muted", ("Подписи", "Captions")),
    ("#e2e8f0", "Border", ("Линии и рамки", "Lines and borders")),
]
STATUS = [("#16a34a", "Success", ("Оплачено, готово", "Paid, done")), ("#f59e0b", "Warning", ("Ждёт, застряло", "Waiting, stuck")),
          ("#ef4444", "Danger", ("Ошибка, ушёл", "Error, churned"))]
GRADIENTS = [
    ("--grad-navy", "linear-gradient(150deg,#1a5a7a 0%,#0d2f42 90%)", "#1A5A7A → #0D2F42", ("Тёмные блоки, вход, подвал", "Dark blocks, sign-in, footer"), True),
    ("--grad-sky", "linear-gradient(150deg,#5cc3ec 0%,#009CDC 55%,#0077a8 100%)", "#5CC3EC → #009CDC → #0077A8", ("Графики, акценты", "Charts, accents"), True),
    ("--grad-page", "linear-gradient(180deg,#e7eff8 0%,#eef3f9 100%)", "#E7EFF8 → #EEF3F9", ("Фон страницы", "Page background"), False),
    ("--grad-tile", "linear-gradient(150deg,#8FBADD 0%,#4B8FD6 100%)", "#8FBADD → #4B8FD6", ("Плитка иконки сервиса", "Service icon tile"), True),
]
TYPE_SCALE = [
    ("Display", "44 / 700 / -0.035em", "font-size:44px;font-weight:700;letter-spacing:-.035em;line-height:1.08", "Медиакит"),
    ("H1", "30 / 700 / -0.028em", "font-size:30px;font-weight:700;letter-spacing:-.028em", "Поступление с ментором"),
    ("H2", "20 / 700", "font-size:20px;font-weight:700;letter-spacing:-.02em", "Требуют внимания"),
    ("H3", "15 / 700", "font-size:15px;font-weight:700", "Карточка студента"),
    ("Текст", "14 / 500 / 1.55", "font-size:14px;font-weight:500;line-height:1.55;color:#334155",
     "Ментор помогает выбрать вузы, собрать документы и написать эссе."),
    ("Интерфейс", "13.5 / 600", "font-size:13.5px;font-weight:600", "Засчитать месяц"),
    ("Подпись", "12 / 500", "font-size:12px;font-weight:500;color:#64748b", "Обновлено 30 ноября"),
    ("Метка", "11 / 700 / капс .08em", "font-size:11px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#64748b", "Итоги месяца"),
    ("Цифры", "22 / 700 / табличные", "font-size:22px;font-weight:700;font-variant-numeric:tabular-nums", "4 791 215 ₽"),
]


def dl(rel, label):
    return f'<a class="dlb" href="files/{rel}" download>{icon("download", 13)}{label}</a>'


def card(a, q):
    name_ru, name_en = a["name"]
    sm = ' class="sm"' if a["w"] <= 100 else ""
    return (f'<figure class="card asset" data-q="{esc((name_ru + " " + name_en + " " + q).lower())}">'
            f'<div class="pv{" dark" if a["dark"] else ""}"><img{sm} src="files/{a["svg"]}" alt="{esc(name_ru)}" loading="lazy"></div>'
            f'<figcaption><div class="nm">{t(name_ru, name_en)}</div><div class="mt">SVG · {a["w"]}×{a["h"]}</div>'
            f'<div class="dls">{dl(a["svg"], "SVG")}{dl(a["png"], "PNG")}</div></figcaption></figure>')


def shot(rel, title, meta, q="", cls="", dlabel="PNG"):
    plain = title[0]
    return (f'<figure class="card shot {cls}" data-q="{esc((plain + " " + title[1] + " " + q).lower())}"><div class="ph"><img src="files/{rel}" alt="{esc(plain)}" loading="lazy"></div>'
            f'<figcaption><div class="nm">{t(*title)}</div><div class="mt">{meta}</div><div class="dls">{dl(rel, dlabel)}</div></figcaption></figure>')


def copy_block(ru, en, cid):
    return (f'<div class="card txt"><p class="ru" id="{cid}-ru">{esc(ru)}</p><p class="en" id="{cid}-en">{esc(en)}</p>'
            f'<button class="cpb" data-copy="{cid}">{icon("copy", 14)}{t("Скопировать", "Copy")}</button></div>')


def sec(id_, title, lead=""):
    return f'<section class="s" id="{id_}"><h2 class="stit">{title}</h2>' + (f'<p class="sint">{lead}</p>' if lead else "")


def grp(id_, n, title):
    return f'<div class="grp" id="{id_}"><div class="lead">{n:02d} · {title}</div>'


def lockup_html(name, dark=False, size=""):
    return (f'<span class="logo{" l-" + size if size else ""}{" on-dark" if dark else ""}"><svg class="gl" viewBox="0 0 777 196" aria-hidden="true"><use href="#gg-logo"/></svg>'
            f'<span class="svcname">{esc(name)}</span></span>')


def page(reg, favs):
    H = []
    lk = {a["svg"].split("/")[-1].rsplit("-", 1)[0]: a for a in reg["lockups"] if not a["dark"]}
    lk_w = {a["svg"].split("/")[-1].rsplit("-", 1)[0]: a for a in reg["lockups"] if a["dark"]}

    # ===== 01 Компания =====
    H.append(grp("company", 1, t("Компания", "Company")))
    H.append(sec("who", t("Кто мы", "Who we are"), t("Готовые тексты о компании. Берите как есть, цифры только из раздела «Цифры».",
                                                     "Ready-to-use company descriptions. Use as is; take figures only from Key figures.")))
    H.append(f'<h3>{t("В одну строку", "One line")}</h3>' + copy_block(*C.ABOUT_SHORT, "short"))
    H.append(f'<h3>{t("Абзац для публикаций и писем", "Paragraph for articles and emails")}</h3>' + copy_block(*C.ABOUT_LONG, "long"))
    H.append(f'<h3>{t("Основатель", "Founder")}</h3>' + copy_block(*C.FOUNDER, "founder") + "</section>")
    H.append(sec("figures", t("Цифры", "Key figures"), t(f"Официальные цифры на {C.UPDATED}. Другие цифры о Global Generation в публикациях не используем.",
                                                         f"Official figures as of {C.UPDATED}. Please do not publish other figures about Global Generation.")))
    H.append('<div class="figs">' + "".join(
        f'<div class="card fig" data-q="{esc((v + " " + ru + " " + en).lower())}"><div class="fv tnum">{esc(v)}</div><div class="fl">{t(ru, en)}</div></div>'
        for v, ru, en in C.FIGURES) + "</div>")
    H.append('<ul class="rec">' + "".join(f'<li>{icon("circle-check", 16)}<span>{t(ru, en)}</span></li>' for ru, en in C.RECOGNITION) + "</ul></section>")
    H.append(sec("products", t("Продукты и страницы", "Products and pages"),
                 t("Всё, что видят студенты, родители и партнёры: сайт, лендинги, каталог вузов, порталы и запись к ментору. Первый экран каждой страницы, ноябрь 2026.",
                   "Everything students, parents and partners see: website, landings, university catalogue, portals and mentor booking. First screen of each page, November 2026.")))
    H.append('<div class="prods">' + "".join(
        f'<figure class="card prod" data-q="{esc((nr + " " + ne + " " + host + " " + dr).lower())}">'
        f'<a class="ph" href="https://{host.split(" ")[0]}" target="_blank" rel="noopener"><img src="files/products/{k}.jpg" alt="{esc(nr)}" loading="lazy"></a>'
        f'<figcaption><div class="row1"><b>{t(nr, ne)}</b><span class="kind">{t(*kind)}</span></div>'
        f'<div class="host">{esc(host)}</div><p>{t(dr, de)}</p></figcaption></figure>'
        for k, nr, ne, host, kind, (dr, de) in PRODUCTS) + "</div></section>")
    H.append(sec("letters", t("Письма партнёрам", "Partner emails"), t("Как Лев Авдошин представлял Global Generation партнёрам на русском и английском. Шаблоны для своих писем: имена и названия в квадратных скобках.",
                                                                     "How Lev Avdoshin introduced Global Generation to partners in English and Russian. Use as templates; replace names in square brackets.")))
    H.append('<div class="letters">')
    for key, lang, date, tru, ten, wru, wen, nru, nen, body in C.LETTERS:
        arch = " arch" if "Архив" in nru else ""
        H.append(f'<details class="card letter" data-q="{esc((tru + " " + ten + " " + wru + " " + lang).lower())}"><summary>'
                 f'<span class="lg">{lang}</span><span class="lt"><b>{t(tru, ten)}</b><small>{t(wru, wen)} · {date}</small></span>'
                 f'<span class="tag{arch}">{t(nru, nen)}</span>{icon("chevron-down", 18)}</summary>'
                 f'<pre id="letter-{key}">{esc(body)}</pre><button class="cpb" data-copy="letter-{key}">{icon("copy", 14)}{t("Скопировать письмо", "Copy email")}</button></details>')
    H.append(f'</div><a class="dlbig" href="files/texts/global-generation-about.md" download>{icon("download", 16)}{t("Все тексты и цифры одним файлом (.md)", "All texts and figures in one file (.md)")}</a>')
    H.append("</section></div>")

    # ===== 02 Логотип =====
    H.append(grp("logo", 2, t("Логотип", "Logo")))
    H.append(sec("logos", t("Один логотип на всё", "One logo for everything"),
                 t("Знак GG и надпись GLOBAL GENERATION. Navy на светлом, белый на тёмном. Один и тот же файл на сайте, во входе, в письмах, счетах и PDF.",
                   "The GG mark and the GLOBAL GENERATION wordmark. Navy on light, white on dark. The same file on the website, sign-in, emails, invoices and PDFs.")))
    H.append('<div class="grid g4">' + "".join(card(a, "logo логотип") for a in reg["logos"]) + "</div></section>")
    lw = 420; lh = round(lw * LOGO_H / LOGO_W); pad = round(lh / 2)
    H.append(sec("space", t("Поле и минимальный размер", "Clear space and minimum size"),
                 t("Вокруг логотипа свободное поле не меньше половины высоты знака: текст, фото и края макета не ближе.",
                   "Keep clear space of at least half the mark height around the logo: no text, photos or layout edges closer.")))
    H.append(f'<div class="card spacecard"><div class="spbox" style="padding:{pad}px"><div class="spin">{nest(LOGO_NAVY, 0, 0, lw, lh)}</div>'
             f'<i class="x1">x/2</i><i class="x2">x/2</i></div>'
             f'<ul class="sprules"><li><b>{t("Экран", "Screen")}</b>{t("логотип от 120 px по ширине, знак от 24 px", "logo from 120 px wide, mark from 24 px")}</li>'
             f'<li><b>{t("Печать", "Print")}</b>{t("логотип от 30 мм, знак от 8 мм", "logo from 30 mm, mark from 8 mm")}</li>'
             f'<li><b>{t("Фон", "Background")}</b>{t("белый, светлый #EEF3F9 или navy; на фото только белым на спокойном тёмном участке", "white, light #EEF3F9 or navy; on photos only white on a calm dark area")}</li></ul></div></section>')
    misuse_red = LOGO_NAVY.replace('fill="#13445d"', 'fill="#d9480f"')
    tiles = [
        (f'<div style="transform:scale(1.2,.62)">{LOGO_NAVY}</div>', ("Растягивать и сжимать", "Stretch or squash")),
        (misuse_red, ("Перекрашивать", "Recolour")),
        (f'<div style="filter:drop-shadow(6px 6px 0 #5cc3ec)">{LOGO_NAVY}</div>', ("Добавлять тени и эффекты", "Add shadows or effects")),
        (f'<div style="transform:rotate(-14deg)">{LOGO_NAVY}</div>', ("Поворачивать", "Rotate")),
        (f'<div class="busy">{LOGO_NAVY}</div>', ("Ставить на пёстрый фон", "Place on busy backgrounds")),
        (f'<div class="rebuild"><span class="mk">{MARK}</span><span>Global Generation</span></div>', ("Пересобирать и менять шрифт", "Rebuild or change the font")),
    ]
    H.append(sec("misuse", t("Так нельзя", "Don'ts"), t("Логотип берём только файлами выше.", "Use only the files above.")))
    H.append('<div class="grid g3">' + "".join(
        f'<figure class="card asset"><div class="pv mpv">{v}</div><figcaption><div class="nm no">{icon("circle-x", 16)}{t(*n)}</div></figcaption></figure>'
        for v, n in tiles) + "</div></section></div>")

    # ===== 03 Сервисы =====
    H.append(grp("services", 3, t("Сервисы", "Services")))
    H.append(sec("lockups", t("Логотип и название сервиса", "Logo and service name"),
                 t("У сервиса нет своего логотипа. Рядом с логотипом Global Generation через тонкую линию во всю высоту стоит название: Montserrat 600, navy на светлом, белым на тёмном.",
                   "Services have no logos of their own. The service name sits next to the Global Generation logo after a thin full-height line: Montserrat 600, navy on light, white on dark.")))
    H.append('<div class="logolab"><div class="lightbox">' + "".join(lockup_html(n, size="lg") for n in ("АКБ", "Студенческий портал", "Юротдел"))
             + '</div><div class="darkbox">' + "".join(lockup_html(n, True, "lg") for n in ("Пульс", "Кабинет ментора", "Сервисы")) + "</div></div>")
    H.append(f'<h3>{t("Готовые файлы", "Ready-made files")} <span class="cnt">{len(lk)}</span></h3><div class="lockrows">' + "".join(
        f'<div class="card lockrow" data-q="{esc((SVC_SHORT[k] + " " + k + " локап lockup").lower())}"><div class="lki"><img src="files/{a["svg"]}" alt="{esc(SVC_SHORT[k])}" loading="lazy"></div>'
        f'<div class="dls">{dl(a["svg"], "SVG")}{dl(a["png"], "PNG")}{dl(lk_w[k]["png"], t("Белый", "White"))}</div></div>'
        for k, a in lk.items()) + "</div></section>")
    H.append(sec("contours", t("Четыре контура", "Four contours"),
                 t("Сервисы на одном костяке. Различаются только цветом контура: активная вкладка, точка в переключателе, график.",
                   "All services share one chassis. They differ only in the contour colour: the active tab, the switcher dot, charts.")))
    H.append('<div class="grid g4">' + "".join(
        f'<div class="card contour"><span class="sw" style="background:{c}"></span><div><h4>{n}</h4><div class="hx">{c.upper()}</div><p>{esc(s)}</p></div></div>'
        for c, n, s in CONTOURS) + "</div></section>")
    fam = {}
    for f in favs:
        fam.setdefault(f["family"], []).append(f)

    def favcard(f):
        dls = dl(f["svg"], "SVG") + dl(f["png"], "PNG") + (dl(f["ico"], "ICO") if f["ico"] else "")
        return (f'<div class="card svc" data-q="{esc((f["name"] + " " + f["host"] + " " + f["key"] + " фавикон favicon").lower())}"><img src="files/{f["svg"]}" alt="" loading="lazy">'
                f'<div class="tx"><div class="n">{esc(f["name"])}</div><div class="d">{esc(f["host"])}</div><div class="dls">{dls}</div></div></div>')
    tabs = fam["root"] + fam["core"] + fam["client"][:1] + fam["internal"][:2]
    H.append(sec("favicons", t("Фавиконы", "Favicons"),
                 t("Сайт: знак GG на navy. Клиентский сервис: фавикон сайта на своём голубом фоне. Внутренний: один светлый фон и крупная белая иконка сервиса. В наборе SVG, PNG 32-512 и ICO.",
                   "Website: the GG mark on navy. Client-facing service: the site favicon on its own blue background. Internal: one light background with a large white service icon. Each set has SVG, PNG 32-512 and ICO.")))
    H.append('<div class="browser">' + "".join(f'<div class="btab{" on" if i == 0 else ""}"><img src="files/{f["svg"]}" alt=""><span>{esc(f["name"].split(":")[0].split(" (")[0])}</span></div>'
                                                for i, f in enumerate(tabs[:5])) + "</div>")
    for k, title in [("root", ("Сайт и GG ID", "Website and GG ID")), ("client", ("Клиентские сервисы", "Client-facing services")),
                     ("internal", ("Внутренние сервисы команды", "Internal team services"))]:
        items = fam["root"] + fam["core"] if k == "root" else fam[k]
        H.append(f'<h3>{t(*title)} <span class="cnt">{len(items)}</span></h3><div class="grid g3">' + "".join(favcard(f) for f in items) + "</div>")
    H.append(f'<a class="dlbig" href="files/tokens/gg-tokens.css" download>{icon("download", 16)}{t("Токены дизайн-кода для разработчиков (gg-tokens.css)", "Design tokens for developers (gg-tokens.css)")}</a></section></div>')

    # ===== 04 GG ID =====
    H.append(grp("ggid", 4, "GG ID"))
    H.append(sec("ggidmark", t("Один вход во все сервисы", "One sign-in for every service"),
                 t("GG ID: единый вход команды Global Generation по Face ID, Touch ID или паролю. Знак-пилюля, кнопка «Войти через GG ID» и карточка сотрудника одинаковые во всех сервисах.",
                   "GG ID is the single sign-in for the Global Generation team: Face ID, Touch ID or password. The pill mark, the Sign in with GG ID button and the staff card look the same in every service.")))
    H.append('<div class="grid g4">' + "".join(card(a, "gg id вход") for a in reg["ggid"]) + "</div></section>")
    H.append(sec("ggidscreens", t("Вход, кнопка и карточка", "Sign-in, button and card")))
    H.append('<div class="grid g2 ggs">'
             + shot("gg-id/screens/login.jpg", ("Экран входа", "Sign-in screen"), "id.global-generations-edu.com", "gg id login вход", "", "JPG")
             + shot("gg-id/screens/button.png", ("Кнопка «Войти через GG ID»", "Sign in with GG ID button"), t("Три размера, на тёмном, с резервным входом", "Three sizes, on dark, with fallback"), "кнопка button", "contain")
             + shot("gg-id/screens/card-light-dark.png", ("Карточка GG ID", "GG ID card"), t("Светлая и тёмная, как пропуск", "Light and dark, like a badge"), "карточка card", "contain")
             + shot("gg-id/screens/email-light.png", ("Карточка в письме", "Card in email"), t("Письмо-приглашение в GG ID", "GG ID invitation email"), "письмо email", "contain")
             + "</div></section></div>")

    # ===== 05 Стиль =====
    H.append(grp("style", 5, t("Стиль", "Style")))
    H.append(sec("colors", t("Navy, белый и холодные серые", "Navy, white and cool greys"),
                 t("Светлый серо-голубой фон, белые карточки, тонкие холодные линии и navy как главный цвет действия. Голубой акцент один. Нажмите на цвет, чтобы скопировать код.",
                   "Light blue-grey page, white cards, thin cool lines and navy as the main action colour. One blue accent. Click a swatch to copy its code.")))

    def sw(hx, nm, r, e):
        ln = " ln" if hx.lower() in ("#ffffff", "#eef3f9", "#e6f5fc", "#e2e8f0") else ""
        return (f'<button class="swatch" data-hex="{hx}" data-q="{esc((nm + " " + hx + " " + r + " " + e).lower())}"><span class="chip{ln}" style="background:{hx}"></span>'
                f'<span class="meta"><b>{nm}</b><code>{hx.upper()}</code><small>{t(r, e)}</small></span></button>')
    H.append('<div class="grid g4">' + "".join(sw(hx, nm, r, e) for hx, nm, (r, e) in COLORS) + "</div>")
    H.append(f'<h3>{t("Статусы: только для смысла", "Status colours: meaning only")}</h3><div class="grid g4">' + "".join(sw(hx, nm, r, e) for hx, nm, (r, e) in STATUS) + "</div>")
    H.append(f'<p class="note">{icon("circle-alert", 16)}{t("Нет фиолетового и сиреневого, неона, «больничных» пастелей, декоративных полос сверху и цветных полосок слева.", "No purple or lilac, neon, washed-out pastels, decorative top bars or coloured left stripes.")}</p></section>')
    H.append(sec("gradients", t("Только сине-голубые градиенты", "Blue gradients only"),
                 t("Четыре градиента из палитры, других нет. Плоский navy или фото всегда можно вместо градиента.",
                   "Four gradients from the palette and no others. Flat navy or a photo can always replace a gradient.")))
    H.append('<div class="grid g4">' + "".join(
        f'<div class="gradcard"><div class="bar" style="background:{css};color:{"#fff" if light else NAVY}">{nm}</div><div class="meta"><b>{t(*use)}</b>{stops}</div></div>'
        for nm, css, stops, use, light in GRADIENTS) + "</div>")
    H.append(f'<div class="card gtline"><span class="gt">Global Generation</span><span class="cap">{t("Заливка больших заголовков .gt: #0D2F42 → #13445D → #3A86AD, только для крупного Display", "Large headline fill .gt: #0D2F42 → #13445D → #3A86AD, large Display only")}</span></div></section>')
    H.append(sec("type", t("Montserrat, четыре веса", "Montserrat, four weights"),
                 t("Один шрифт на всё: 400, 500, 600, 700. На страницах сервисов самохостом. Лицензия OFL, бесплатно.",
                   "One typeface for everything: 400, 500, 600, 700. Self-hosted on service pages. OFL licence, free.")))
    H.append('<div class="typegrid"><div class="card specimen"><div class="aa">Aa</div><div class="fam">Montserrat<span>Regular 400 · Medium 500 · SemiBold 600 · Bold 700</span></div>'
             '<div class="wts">' + "".join(f'<div><b style="font-weight:{w}">Аа</b><small>{w}</small></div>' for w in (400, 500, 600, 700)) + '</div>'
             '<div class="glyphs">АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЭЮЯ<br>ABCDEFGHIJKLMNOPQRSTUVWXYZ<br>0123456789 ₽ $ € % +</div></div>'
             '<div class="card scale">' + "".join(f'<div class="tr"><div class="k"><b>{k}</b>{esc(sp)}</div><div class="v" style="{st}">{esc(sample)}</div></div>'
                                                  for k, sp, st, sample in TYPE_SCALE) + "</div></div>")
    H.append(f'<a class="dlbig" href="https://fonts.google.com/specimen/Montserrat" target="_blank" rel="noopener">{icon("external-link", 16)}{t("Скачать Montserrat", "Get Montserrat")}</a></section>')
    spacing = [(4, "точка и текст в бейдже"), (8, "между кнопками, иконка и текст"), (12, "между полями формы"), (16, "между карточками в сетке"),
               (24, "внутри карточки, отступ страницы"), (32, "между группами на экране"), (48, "между секциями"), (64, "воздух над заголовком экрана")]
    radii = [(6, "бейдж"), (8, "кнопка"), (10, "чип, поле"), (12, "карточка"), (14, "большая карточка"), (20, "модалка, письмо"), ("22%", "плитка сервиса"), (999, "пилюля")]
    H.append(sec("shape", t("Шаг 4 px, мягкие углы", "4 px step, soft corners"),
                 t("Отступы кратны 4. Контролы 34-38 px высотой. Радиусы растут с размером элемента. Тени холодные, с оттенком navy.",
                   "Spacing in multiples of 4. Controls are 34-38 px tall. Radii grow with element size. Shadows are cool, tinted navy.")))
    H.append('<div class="grid g2"><div class="card sp">' + "".join(
        f'<div class="spr"><span class="tnum">{n}</span><i style="width:{n}px"></i><em>{d}</em></div>' for n, d in spacing) + '</div>'
             '<div class="card rad"><div class="radg">' + "".join(
        f'<div class="rd"><span style="border-radius:{r if isinstance(r, str) else str(r) + "px"}"></span><b>{r}</b><small>{d}</small></div>' for r, d in radii) + '</div>'
             '<div class="shs"><div style="box-shadow:var(--sh-sm)">sm</div><div style="box-shadow:var(--sh-md)">md</div><div style="box-shadow:var(--sh-lg)">lg</div></div></div></div></section>')
    H.append(sec("motion", t("Движение: коротко и мягко", "Motion: short and soft"),
                 t("Появление снизу 0.3 с, всплытие 0.22 с с лёгкой пружиной. Без вращений и долгих анимаций. При «уменьшить движение» всё стоит.",
                   "Fade up 0.3 s, pop 0.22 s with a soft spring. No spinning, no long animations. With reduced motion everything stays still.")))
    H.append('<div class="grid g2"><div class="card mot"><div class="demo-fade"><span class="mchip">fade-up · 0.3s · ease-out</span></div></div>'
             '<div class="card mot"><div class="demo-pop"><span class="mchip sky">pop · 0.22s · ease-pop</span></div></div></div></section>')
    H.append(sec("components", t("Компоненты", "Components"), t("Кнопки, статусы и поля из интерфейса АКБ: одинаковые во всех сервисах.",
                                                               "Buttons, statuses and fields from the AKB interface: the same in every service.")))
    H.append('<div class="grid g2"><div class="card comp"><h4>' + t("Кнопки", "Buttons") + '</h4><div class="row">'
             '<span class="gg-btn gg-btn--primary">Засчитать месяц</span><span class="gg-btn gg-btn--secondary">Открыть карточку</span>'
             '<span class="gg-btn gg-btn--accent">Записаться</span><span class="gg-btn gg-btn--ghost">Отмена</span><span class="gg-btn gg-btn--danger">Удалить</span></div>'
             '<h4 class="mt16">' + t("Статусы", "Statuses") + '</h4><div class="row"><span class="badge b-paid">Оплачено</span><span class="badge b-adv">Продвинулся</span>'
             '<span class="badge b-wait">Ждёт</span><span class="badge b-stuck">Застрял</span><span class="badge b-gone">Ушёл</span><span class="badge b-new">Новый</span></div></div>'
             '<div class="card comp"><h4>' + t("Поля и подсказки", "Fields and callouts") + '</h4><div class="fld"><label>Email</label><span class="inp">ivan@global-generations.com</span></div>'
             '<div class="fld mt12"><label>Причина</label><span class="inp focus">Укажите причину ухода клиента</span><span class="hint">Видно только команде</span></div>'
             '<div class="attn mt12"><span class="ic">' + icon("sparkles", 16) + '</span><div><div class="tt">Требуют внимания</div><div class="ds">Онлайн-платёж ждёт зачёта</div></div></div></div></div></section>')
    H.append(sec("gigi", t("Джи-джи", "Gigi"), t("Маскот и помощник студента. Только этот файл как есть: не перекрашиваем, не обрезаем, не кладём в плитки. В текстах «Джи-джи», не «ИИ».",
                                               "The student's mascot and assistant. Use this file as is: no recolouring, cropping or tiles. In texts: Gigi, never AI.")))
    H.append('<div class="grid g4">' + shot("graphics/gigi-mascot.png", ("Джи-джи", "Gigi"), "PNG · 1024×1024", "gigi джи-джи маскот", "contain") + "</div></section></div>")

    # ===== 06 Форматы =====
    H.append(grp("formats", 6, t("Форматы", "Formats")))
    H.append(sec("cards", t("Карточки студентам", "Student cards"),
                 t("Так Global Generation говорит со студентом в Telegram и в портале: белая карточка, плоская navy-панель с одной большой цифрой, плашка темы, следующий шаг в голубой подсказке, логотип в углу. 1120×680.",
                   "How Global Generation talks to students in Telegram and the portal: a white card, a flat navy panel with one big number, a topic pill, the next step in a light-blue callout, the logo in the corner. 1120×680.")))
    H.append('<div class="grid g2">' + "".join(
        shot(f"formats/mayak-{k}.png", n, "PNG · 1120×680", "маяк карточка card", "contain") for k, n in [
            ("monthly_report", ("Итоги месяца", "Monthly summary")), ("insight_roadmap", ("Дорожная карта", "Roadmap")),
            ("insight_streak", ("Серия дней", "Streak")), ("uni_week", ("Вуз недели", "University of the week"))]) + "</div></section>")
    H.append(sec("docs", t("README, разборы, письма", "README, reports, emails"),
                 t("Стандарты текстов и документов команды. Один строгий вид везде: без цветных шапок, плашек и бейджей ради украшения.",
                   "Standards for team texts and documents. One strict look everywhere: no coloured headers, panels or decorative badges.")))
    H.append('<div class="grid g3">'
             + shot("formats/readme.png", ("README репозитория", "Repository README"), t("Логотип по центру, название, строка о сервисе, бейджи стека и прода, навигация", "Centred logo, title, one-line description, stack and prod badges, navigation"), "readme github", "contain")
             + shot("formats/razbor.jpg", ("Разбор и аналитика", "Report and analysis"), t("Оглавление, «Коротко», пометки, графики; PDF в том же строгом шаблоне", "Contents, summary, notes, charts; PDFs in the same strict template"), "разбор отчёт report", "contain", "JPG")
             + shot("gg-id/screens/email-light.png", ("Письмо", "Email"), t("Белая карточка 20 px, логотип navy сверху, одна кнопка", "White 20 px card, navy logo on top, one button"), "письмо email", "contain")
             + "</div></section>")
    H.append(sec("onescreen", t("Главная в один экран", "One-screen home"),
                 t("Главная любого кабинета целиком в одном экране десктопа: сетка равных карточек на высоту окна, без прокрутки и обрезанных строк. Не влезло: строка убирается целиком, дальше «ещё N». Листается только телефон.",
                   "Every dashboard home fits one desktop screen: a grid of equal cards filling the window, no scrolling, no cut-off rows. If it does not fit, the row goes and «N more» appears. Only phones scroll.")))
    H.append('<div class="card onescreen"><div class="osbar">' + lockup_html("Портал Японии", size="sm") + '<span class="osu">ИО</span></div><div class="osg">'
             + "".join(f'<div class="osc"><b>{a}</b><span>{b}</span>{"<em>ещё 3</em>" if i == 2 else ""}</div>' for i, (a, b) in enumerate(
                 [("Задания ментора", "2 на этой неделе"), ("Дедлайны", "Waseda · 1 декабря"), ("Мои вузы", "5 в списке"), ("Дорожная карта", "52% пройдено"),
                  ("Встречи", "Четверг, 18:00"), ("Материалы", "Эссе и рекомендации")]))
             + '</div><div class="oscap">1280×720 · 1366×768 · 1440×900 · 1920×1080 · 2560×1440</div></div></section>')
    H.append(sec("templates", t("Шаблоны соцсетей и слайдов", "Social and slide templates"),
                 t("Тот же язык, что у карточек студентам: белая карточка, navy-панель с цифрой, плашка, текст. Откройте SVG в Figma и замените текст. Шрифт Montserrat.",
                   "The same language as the student cards: white card, navy panel with a number, pill, text. Open the SVG in Figma and replace the text. Font: Montserrat.")))
    H.append('<div class="grid g4 tpl">' + "".join(card(a, "template шаблон") for a in reg["templates"]) + "</div></section></div>")

    # ===== 07 Ко-брендинг =====
    H.append(grp("cobranding", 7, t("Ко-брендинг", "Co-branding")))
    H.append(sec("plockups", t("Локап с партнёром", "Partner lockup"), t("Логотип Global Generation слева, логотип партнёра справа, между ними тонкая линия во всю высоту. Оба логотипа одной высоты.",
                                                                        "Global Generation logo on the left, partner logo on the right, a thin full-height line between them. Both logos the same height.")))
    H.append('<div class="grid g2 wide">' + "".join(card(a, "lockup локап партнёр") for a in reg["cobrand"]) + "</div></section>")
    H.append(sec("badges", t("Бейдж партнёра", "Partner badge"), t("Для сайта, презентаций и писем партнёра: показывает, что вы работаете с Global Generation официально.",
                                                                  "For partner websites, decks and emails: shows you work with Global Generation officially.")))
    H.append('<div class="grid g4 wide">' + "".join(card(a, "badge бейдж партнёр") for a in reg["badges"]) + "</div></section>")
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
    H.append(sec("corules", t("Правила", "Rules")) + '<div class="grid g2">' + "".join(
        f'<div class="card rule"><b>{t(a, c)}</b><p>{t(b, d)}</p></div>' for a, b, c, d in corules) + "</div></section></div>")

    # ===== 08 Голос =====
    H.append(grp("voiceg", 8, t("Голос", "Voice")))
    H.append(sec("voice", t("Стаффу чётко, студенту тепло", "Clear for staff, warm for students"),
                 t("Два регистра. В инструментах команды коротко и по-деловому, глагол в кнопке. Студенту от Джи-джи тепло и поддерживающе, как Duolingo: без давления, с понятным следующим шагом. Строки ниже настоящие, из АКБ и Маяка.",
                   "Two registers. Team tools: short and businesslike, a verb on the button. To students from Gigi: warm and supportive like Duolingo, no pressure, a clear next step. The lines below are real, from AKB and Mayak.")))
    staff = [("Кнопка", "Засчитать месяц"), ("Блок", "Требуют внимания"), ("Причина", "Онлайн-платёж ждёт зачёта"), ("Подсказка", "Студент уже оплатил, напоминания не нужны"),
             ("Тост", "Клиент создан · Задача выполнена"), ("Проверка", "Укажите причину ухода клиента")]
    H.append('<div class="grid g2"><div class="card voice"><h3>' + icon("briefcase-business", 18) + 'Команда: АКБ, Пульс, кабинеты<span class="vtag">чётко</span></h3>'
             + "".join(f'<div class="say"><span>{a}</span><b>{b}</b></div>' for a, b in staff)
             + '<div class="redo"><div class="was"><span>Было</span>Ошибка: undefined</div><div class="now"><span>Стало</span>Не удалось выгрузить Excel: нет связи с сервером. Повторите через минуту.</div></div></div>'
             '<div class="card voice"><h3>' + icon("graduation-cap", 18) + 'Студенту: Джи-джи и портал<span class="vtag sky">тепло</span></h3><div class="tg">'
             '<div class="msg"><img src="files/graphics/gigi-mascot.png" alt=""><div class="bub"><div class="who">Джи-джи</div>Привет! Вам добавили новое домашнее задание: эссе «Why this college». Срок: до 3 октября. Если нужно больше времени, просто напишите ментору, разберёмся вместе.<div class="btns"><span>Открыть в карте студента</span></div></div></div>'
             '<div class="msg"><img src="files/graphics/gigi-mascot.png" alt=""><div class="bub"><div class="who">Джи-джи</div>Сделай одну задачу сегодня, дальше пойдёт само. Я рядом, если что.<div class="btns"><span>Да, давай</span><span>Не сейчас</span></div></div></div>'
             "</div></div></div></section>")
    lex = [("ментор", "наставник, куратор", "везде"), ("Джи-джи", "ИИ, нейросеть, бот", "всё, что пишет студенту ассистент"), ("клиент", "лид, юзер", "интерфейсы команды"),
           ("студент", "клиент", "тексты студенту и порталы"), ("Global Generation", "GG, Глобал Дженерейшн", "тексты для внешней аудитории"), ("дефис -", "длинное тире", "везде, включая письма и бота")]
    nums = [("Рубли", "4 791 215 ₽", "пробелы по три знака и перед ₽"), ("Доллары", "$1 250", "знак слева, без копеек"), ("Дата", "28 сентября", "год только если не текущий"),
            ("Время", "10:00 МСК", "24 часа, зона для студентов"), ("Диапазон", "1-3 октября", "дефис без пробелов"), ("Проценты", "+12,5%", "запятая, знак роста явно")]
    H.append(sec("lexicon", t("Словарь и числа", "Words and numbers")) + '<div class="grid g2"><div class="card voice"><table class="lex"><thead><tr><th>Говорим</th><th>Не говорим</th><th>Где</th></tr></thead><tbody>'
             + "".join(f'<tr><td>{esc(a)}</td><td class="no">{esc(b)}</td><td class="why">{esc(c)}</td></tr>' for a, b, c in lex)
             + '</tbody></table></div><div class="card voice"><table class="lex"><thead><tr><th>Что</th><th>Как</th><th>Правило</th></tr></thead><tbody>'
             + "".join(f'<tr><td>{esc(a)}</td><td class="tnum nb">{esc(b).replace(" ", "&nbsp;")}</td><td class="why">{esc(c)}</td></tr>' for a, b, c in nums)
             + "</tbody></table></div></div></section>")
    H.append(sec("rules", t("Как мы пишем", "How we write")) + '<div class="grid g3">' + "".join(
        f'<div class="card rule" data-q="{esc((a + " " + b + " " + c).lower())}"><b>{t(a, c)}</b><p>{t(b, d)}</p></div>' for a, b, c, d in C.VOICE) + "</div></section></div>")

    # ===== 09 Пресса =====
    H.append(grp("press", 9, t("Пресса", "Press")))
    H.append(sec("pubs", t("Публикации", "Publications")) + '<div class="grid g2">' + "".join(
        f'<a class="card pub" href="{u}" target="_blank" rel="noopener"><small>Forbes Education · {d}</small><b>{esc(ti)}</b><span>{esc(n)}</span>{icon("external-link", 16)}</a>'
        for u, d, ti, n in C.PUBLICATIONS) + "</div></section>")
    H.append(sec("quotes", t("Цитаты Льва Авдошина", "Quotes by Lev Avdoshin"), t("Можно использовать в публикации со ссылкой на автора.", "May be used in publications with attribution.")))
    H.append('<div class="grid g3">' + "".join(
        f'<figure class="card q" data-q="{esc((tp + " " + qq).lower())}"><figcaption>{esc(tp)}</figcaption><blockquote id="q{i}">{esc(qq)}</blockquote>'
        f'<button class="cpb" data-copy="q{i}">{icon("copy", 14)}{t("Скопировать", "Copy")}</button></figure>' for i, (tp, qq) in enumerate(C.QUOTES)) + "</div></section>")
    H.append(sec("photos", t("Фото основателя", "Founder photos"), t(C.FOUNDER[0], C.FOUNDER[1])))
    H.append('<div class="grid g3">' + shot("press/lev-avdoshin-library.jpg", ("Лев Авдошин, библиотека", "Lev Avdoshin, library"), "JPG · 720×720", "фото photo", "cover", "JPG")
             + shot("press/lev-avdoshin-portrait.jpg", ("Лев Авдошин, портрет", "Lev Avdoshin, portrait"), "JPG · 700×700", "фото photo", "cover", "JPG")
             + shot("press/og-mediakit.png", ("Превью ссылки на медиакит", "Media kit link preview"), "PNG · 1200×630", "og превью preview", "contain")
             + "</div></section>")
    H.append(sec("contact", t("Контакт", "Contact")) +
             f'<div class="card contact"><div><b>{t("Пресса и партнёрства", "Press and partnerships")}</b><p>{t("Комментарий, интервью, совместный проект или согласование макета: напишите с темой и сроком.", "Comments, interviews, joint projects or layout approval: write with the topic and deadline.")}</p></div>'
             f'<a class="gg-btn gg-btn--primary big" href="mailto:{C.CONTACT}">{icon("mail", 16)}{C.CONTACT}</a></div></section></div>')

    nav = "".join(
        f'<div class="ng"><a class="ngt" href="#{gid}"><span class="n">{i + 1:02d}</span>{t(*gt)}</a>' + "".join(f'<a class="ni" href="#{iid}">{t(*it)}</a>' for iid, it in items) + "</div>"
        for i, (gid, gt, items) in enumerate(NAV))

    def tile(a, src, n, kind):
        if kind == "colors":
            art = '<span class="tcol">' + "".join(f'<i style="background:{c}"></i>' for c in ("#13445d", "#009CDC", "#0077a8", "#e6f5fc")) + '</span><span class="taa">Aa</span>'
        elif kind == "figs":
            art = f'<span class="tfig">{esc(C.FIGURES[0][0])}</span>'
        else:
            art = f'<img src="{src}" alt="" class="t-{kind}">'
        return f'<a class="tile" href="#{a}"><span class="tart k-{kind}">{art}</span><b>{t(*n)}</b></a>'
    tiles_html = "".join(tile(*x) for x in [
        ("logos", "files/logo/global-generation-logo-navy.svg", ("Логотип", "Logo"), "logo"),
        ("products", "files/products/site.jpg", ("Продукты", "Products"), "photo"),
        ("lockups", "files/services/lockups/akb-navy.svg", ("Сервисы", "Services"), "logo"),
        ("ggidmark", "files/gg-id/gg-id-pill.svg", ("GG ID", "GG ID"), "pill"),
        ("colors", "", ("Цвет и шрифт", "Colour and type"), "colors"),
        ("cards", "files/formats/mayak-insight_roadmap.png", ("Форматы", "Formats"), "photo"),
        ("templates", "files/templates/slide-ru.png", ("Шаблоны", "Templates"), "photo"),
        ("who", "", ("Тексты и цифры", "Texts and figures"), "figs")])
    logo_sym = re.sub(r"^.*?<svg[^>]*>|</svg>\s*$", "", LOGO_NAVY, flags=re.S).replace('fill="#13445d"', 'fill="currentColor"')
    return (TEMPLATE.replace("{{NAV}}", nav).replace("{{TILES}}", tiles_html).replace("{{BODY}}", "\n".join(H))
            .replace("{{LOGO_SYMBOL}}", logo_sym).replace("{{FONTS}}", font_css("files/fonts"))
            .replace("{{UPDATED}}", C.UPDATED).replace("{{ICON_SEARCH}}", icon("search", 16)).replace("{{ICON_DL}}", icon("download", 16))
            .replace("{{ICON_CHECK}}", icon("check", 16)).replace("{{CONTACT}}", C.CONTACT))


TEMPLATE = (ROOT / "src" / "mediakit_template.html").read_text()


def build_zip():
    z = FILES / "global-generation-mediakit.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(FILES.rglob("*")):
            if f.is_file() and f != z and "fonts" not in f.parts:
                zf.write(f, "global-generation-mediakit/" + str(f.relative_to(FILES)))
    return z


def main():
    # без разовых дек и демо; Маяк (Джи-джи) не фавикон-набор, показан в «Джи-джи»
    manifest = [m for m in json.loads((ROOT / "assets/favicons/manifest.json").read_text())
                if "png" in m and m["key"] not in ("anel", "demoitaly", "preview")]
    reg, favs = build_files(manifest)
    rasterize(reg)
    (OUT / "index.html").write_text(page(reg, favs))
    z = build_zip()
    (OUT / "manifest.json").write_text(json.dumps(
        {"updated": C.UPDATED, "assets": {k: [{"svg": a["svg"], "png": a["png"]} for a in v] for k, v in reg.items()}}, ensure_ascii=False, indent=1))
    n = sum(1 for f in FILES.rglob("*") if f.is_file())
    print(f"mediakit: {OUT / 'index.html'} · файлов {n} · zip {z.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()

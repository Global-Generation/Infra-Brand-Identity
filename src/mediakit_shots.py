"""Снимки для медиакита: живые страницы продуктов, экраны GG ID и примеры форматов -> assets/mediakit/.

Запуск (раз в месяц или когда сайт заметно поменялся): uv run --with playwright --with pillow python src/mediakit_shots.py
Сборка медиакита (src/build_mediakit.py) берёт готовые файлы отсюда и сеть не трогает.
"""
import io
import re
import shutil
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/mediakit"
MAYAK = Path.home() / "Global-Generation/GG-Product-Mentorship-Mayak/app/examples"
RAZBOR = Path.home() / ".claude/skills/lev-meeting-recap/razbor/base.html"

# ключ, адрес (первый экран 1440x900)
PAGES = [
    ("site", "https://global-generations.com/"),
    ("usa", "https://global-generations.com/usa"),
    ("premium", "https://global-generations.com/premium"),
    ("strany", "https://global-generations.com/strany"),
    ("universities", "https://global-generations.com/universities"),
    ("blog", "https://global-generations.com/blog"),
    ("careers", "https://global-generations.com/careers"),
    ("merch", "https://global-generations.com/merch"),
    ("slots", "https://slots.global-generations.com/"),
    ("apply", "https://apply.global-generations-edu.com/"),
    ("students", "https://students.global-generations-edu.com/"),
    ("japan", "https://japan.global-generations-edu.com/"),
]
MAYAK_CARDS = ["monthly_report", "insight_roadmap", "insight_streak", "uni_week"]

README_FRAME = """<html><head><style>
body{margin:0;background:#fff;font:14px/1.5 -apple-system,'Segoe UI',Helvetica,Arial,sans-serif;color:#1f2328}
.f{margin:24px;border:1px solid #d1d9e0;border-radius:6px;overflow:hidden}
.bar{padding:10px 16px;background:#f6f8fa;border-bottom:1px solid #d1d9e0;font-weight:600;font-size:13px}
.b{padding:28px 32px 30px}h1{font-size:30px;margin:12px 0 8px;border:0}p{margin:10px 0}a{color:#0969da;text-decoration:none}
img{vertical-align:middle}</style></head><body><div class="f"><div class="bar">README.md</div><div class="b">@BODY@</div></div></body></html>"""


def jpg(png_bytes, path, width=1200, quality=82):
    im = Image.open(io.BytesIO(png_bytes)).convert("RGB")
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, "JPEG", quality=quality, optimize=True, progressive=True)


def main():
    (OUT / "products").mkdir(parents=True, exist_ok=True)
    (OUT / "ggid").mkdir(parents=True, exist_ok=True)
    (OUT / "formats").mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1440, "height": 900})
        for key, url in PAGES:
            pg.goto(url, timeout=90000, wait_until="load")
            pg.wait_for_timeout(3500)
            jpg(pg.screenshot(), OUT / f"products/{key}.jpg")
            print("product", key)
        # GG ID: экран входа и кнопка «Войти через GG ID» из канона gg-id.html
        pg.goto((ROOT / "gg-id/screens/login.html").as_uri())
        pg.wait_for_timeout(1500)
        jpg(pg.screenshot(), OUT / "ggid/login.jpg")
        pg.goto((ROOT / "gg-id.html").as_uri())
        pg.wait_for_timeout(1500)
        card = pg.get_by_text("Кнопка «Войти через GG ID»", exact=True).first.locator("xpath=..")
        Image.open(io.BytesIO(card.screenshot())).save(OUT / "ggid/button.png", optimize=True)
        # разбор (эталон 02.11) и шапка README по стандарту readme-kit
        pg.goto(RAZBOR.as_uri())
        pg.wait_for_timeout(1500)
        jpg(pg.screenshot(), OUT / "formats/razbor.jpg")
        readme = (ROOT / "README.md").read_text()
        head = re.search(r"<!-- gg-readme-header:start -->(.*?)<!-- gg-readme-header:end -->", readme, re.S).group(1)
        head = head.replace(".github/assets/", (ROOT / ".github/assets").as_uri() + "/")
        pg.set_viewport_size({"width": 1000, "height": 520})
        pg.set_content(README_FRAME.replace("@BODY@", head))
        pg.wait_for_timeout(2500)
        Image.open(io.BytesIO(pg.locator(".f").screenshot())).save(OUT / "formats/readme.png", optimize=True)
        b.close()
    for f in ["card-light-dark.png", "email-light.png"]:
        shutil.copy(ROOT / "gg-id/preview" / f, OUT / "ggid" / f)
    for k in MAYAK_CARDS:
        shutil.copy(MAYAK / k / "1.png", OUT / f"formats/mayak-{k}.png")
    print("ok", OUT)


if __name__ == "__main__":
    main()

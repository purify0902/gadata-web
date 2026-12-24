"""index.html(시안)을 검색에 잡히는 실제 사이트로 바꿉니다.

사용법:  pip install beautifulsoup4
        python build.py https://우리도메인
결과:    site 폴더와 site.zip (이 zip을 그대로 올리면 됩니다)

문구는 ../index.html에서만 고치고 이 파일을 다시 실행합니다. site 폴더는 직접 고치지 않습니다.
페이지 제목과 설명은 아래 PAGES에 있습니다.
"""
import html
import json
import re
import shutil
import sys
from datetime import date
from pathlib import Path

from bs4 import BeautifulSoup

HERE = Path(__file__).resolve().parent
SRC = HERE.parent
OUT = HERE / "site"
DOMAIN = (sys.argv[1] if len(sys.argv) > 1 else "https://example.com").rstrip("/")

# 시안의 화면 id, 주소, 언어별 제목과 설명
PAGES = [
    dict(id="home-view", path="/",
         ko=("가닿다 | 홈페이지, 소개 영상, 소개 글, 인쇄물 디자인",
             "가닿다(Gadata)는 개인과 단체의 홈페이지, 소개 영상, 소개 글, 인쇄물 디자인을 만듭니다. 한국 제품을 대신 사서 해외로 보내 드리는 구매 대행도 합니다."),
         en=("Gadata | Websites, videos, writing and print design in Korea",
             "Gadata makes websites, videos, writing and print design for people and organizations. We also buy Korean products for you and send them abroad.")),
    dict(id="guide", path="/guide/",
         ko=("홈페이지 제작 순서와 결제 안내 | 가닿다",
             "홈페이지 제작은 상담, 범위 확인, 시안, 제작, 납품 순서로 진행합니다. 네이버와 구글 검색 등록, 검색 설정(SEO, GEO), 30일 무료 관리가 들어갑니다."),
         en=("How we work: steps and payment | Gadata",
             "Our steps from first talk to delivery. Every website includes Naver and Google registration, search setup (SEO and GEO) and 30 days of free care.")),
    dict(id="made", path="/work/",
         ko=("함께한 일: 홈페이지, 콘텐츠, 인쇄물 디자인 | 가닿다",
             "가닿다가 만든 홈페이지, 유튜브 콘텐츠, 인쇄물 디자인입니다. 불교영적돌봄협회와 대한불교조계종 병원전법단의 작업을 볼 수 있습니다."),
         en=("Our work: websites, content and print design | Gadata",
             "Websites, YouTube content and print design made by Gadata, including work for the Korea Buddhist Spiritual Care Association.")),
    dict(id="seminar-view", path="/work/seminar/",
         ko=("한국불교 영적돌봄 세미나 인쇄물 디자인 | 가닿다",
             "2026년 12월 세미나의 포스터, 엑스배너, 외부와 내부 현수막, 자료집 표지를 같은 분위기로 디자인했습니다."),
         en=("Seminar print design: poster, banners and booklet | Gadata",
             "Poster, X-banner, outdoor and indoor banners and a booklet cover designed in one matching style for a seminar in December 2026.")),
    dict(id="send", path="/send/",
         ko=("한국 제품 해외 구매 대행, 맡기는 순서와 비용 | 가닿다",
             "한국 화장품과 문구를 대신 사서 EMS로 해외에 보내 드립니다. 맡기는 순서, 비용, 관세, 보내기 어려운 물건을 안내합니다."),
         en=("Buy from Korea: we buy and ship Korean products | Gadata",
             "Korean proxy buying service for skincare, cosmetics and stationery. We buy it in Korea, ship it by EMS and send you the tracking number.")),
]
LINKS = {"#home": "/", "#guide": "/guide/", "#made": "/work/", "#websites": "/work/#websites",
         "#content": "/work/#content", "#print": "/work/#print", "#seminar": "/work/seminar/", "#send": "/send/"}
ALT_EN = {
    "불교영적돌봄협회 홈페이지 첫 화면": "Home page of the Korea Buddhist Spiritual Care Association website",
    "불교영적돌봄협회 소개 영상 화면": "Introduction video of the Korea Buddhist Spiritual Care Association",
    "세미나 포스터, 엑스배너, 현수막, 자료집 표지": "Seminar poster, X-banner, banner and booklet cover",
    "병원전법단 홈페이지 첫 화면": "Home page of the Hospital Ministry website",
    "검은 바탕에 석불 옆얼굴과 흰 제목을 넣은 세미나 포스터": "Seminar poster with a stone Buddha in profile and a white title on black",
    "남색 바탕에 석불 사진과 제목을 넣은 세로 배너": "Tall navy banner with a stone Buddha photo and the title",
    "밝은 바탕에 연꽃과 초록 곡선을 넣은 가로 현수막": "Wide light banner with a lotus and green curves",
    "한 줄 제목을 넣은 길고 얇은 가로 현수막": "Long thin banner with a one-line title",
    "석불 사진과 초록 띠를 넣은 자료집 앞뒤 표지": "Booklet front and back cover with a stone Buddha photo and a green band",
}
SERVICES = {
    "ko": ["홈페이지 제작", "소개 영상 제작", "소개 글 작성", "인쇄물 디자인", "검색 등록과 검색 설정(SEO, GEO)", "한국 제품 해외 구매 대행"],
    "en": ["Website design and build", "Video production", "Writing", "Print design", "Search registration and setup (SEO, GEO)", "Buying and shipping Korean products"],
}

source = (SRC / "index.html").read_text(encoding="utf-8")
css = re.search(r"<style>(.*?)</style>", source, re.S).group(1)
chat_url = re.search(r'CHANNEL_TALK_URL = "(.*?)"', source).group(1)


def url(path, lang):
    return DOMAIN + ("/en" if lang == "en" else "") + path


def json_ld(page, lang):
    """검색엔진과 AI가 읽는 회사와 서비스 정보. 화면에 있는 사실만 적습니다."""
    title, text = page[lang]
    org = {"@type": "Organization", "@id": DOMAIN + "/#org", "name": "가닿다" if lang == "ko" else "Gadata",
           "alternateName": ["가:닿다", "가닿다", "Gadata", "GADATA"], "url": DOMAIN + "/", "logo": DOMAIN + "/icon.png",
           "description": PAGES[0][lang][1], "taxID": "183-74-00422",
           "knowsLanguage": ["ko", "en"],
           "makesOffer": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": s}} for s in SERVICES[lang]]}
    site = {"@type": "WebSite", "@id": DOMAIN + "/#site", "name": org["name"], "alternateName": org["alternateName"],
            "url": DOMAIN + "/", "publisher": {"@id": org["@id"]}, "inLanguage": ["ko", "en"]}
    here = {"@type": "WebPage", "@id": url(page["path"], lang), "url": url(page["path"], lang), "name": title,
            "description": text, "inLanguage": lang, "isPartOf": {"@id": site["@id"]}, "about": {"@id": org["@id"]}}
    graph = [org, site, here]
    if page["path"] != "/":
        names = {p["path"]: p[lang][0].split(" | ")[0] for p in PAGES}
        names["/"] = org["name"]
        trail = ["/"] + (["/work/"] if page["path"] == "/work/seminar/" else []) + [page["path"]]
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": names[p], "item": url(p, lang)} for i, p in enumerate(trail, 1)]})
    if page["id"] in ("guide", "send"):
        names = SERVICES[lang][:5] if page["id"] == "guide" else SERVICES[lang][5:]
        graph += [{"@type": "Service", "name": n, "provider": {"@id": org["@id"]}, "url": here["url"]} for n in names]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)


def head(page, lang):
    title, text = (html.escape(t) for t in page[lang])
    here, other = url(page["path"], lang), "en_US" if lang == "ko" else "ko_KR"
    return f"""<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{text}">
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">
<link rel="canonical" href="{here}">
<link rel="alternate" hreflang="ko" href="{url(page['path'], 'ko')}">
<link rel="alternate" hreflang="en" href="{url(page['path'], 'en')}">
<link rel="alternate" hreflang="x-default" href="{url(page['path'], 'ko')}">
<meta property="og:type" content="website"><meta property="og:site_name" content="{'가:닿다' if lang == 'ko' else 'Gadata'}">
<meta property="og:title" content="{'가:닿다' if page['path'] == '/' and lang == 'ko' else title}">
<meta property="og:description" content="{'멀리 있는 마음까지 닿는 일. 홈페이지, 영상, 글, 인쇄물을 만듭니다.' if page['path'] == '/' and lang == 'ko' else text}">
<meta property="og:url" content="{here}"><meta property="og:image" content="{DOMAIN}/og-{lang}.png">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:locale" content="{'ko_KR' if lang == 'ko' else 'en_US'}"><meta property="og:locale:alternate" content="{other}">
<meta name="twitter:card" content="summary_large_image">
<!-- 네이버 서치어드바이저와 구글 서치콘솔의 확인 태그는 이 줄 아래에 넣습니다. -->
<link rel="icon" href="/icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/icon.png">
<link rel="preload" href="/fonts/GowunBatang-700.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/style.css">
<script type="application/ld+json">{json_ld(page, lang)}</script>"""


def link(href, lang):
    target = LINKS[href]
    return "/en" + target if lang == "en" else target


def build(page, lang):
    doc = BeautifulSoup(source, "html.parser")
    doc.html["lang"] = lang
    doc.head.clear()
    doc.head.append(BeautifulSoup(head(page, lang), "html.parser"))
    for main in doc.find_all("main"):
        if main["id"] == page["id"]:
            main.attrs.pop("hidden", None)
        else:
            main.decompose()
    for script in doc.body.find_all("script"):
        script.decompose()
    for tag in doc.select("[data-en]"):
        text = tag.attrs.pop("data-en")
        if lang == "en":
            tag.clear()
            tag.append(BeautifulSoup(text, "html.parser"))
    if lang == "en":
        for img in doc.find_all("img"):
            img["alt"] = ALT_EN[img["alt"]]
        doc.select_one("header a")["aria-label"] = "Gadata home"
        for button, name in (("#to-top", "Back to top"), ("#talk-float", "Chat with us")):
            doc.select_one(button)["title"] = doc.select_one(button)["aria-label"] = name
    menu = "/work/" if page["path"].startswith("/work/") else page["path"]
    for a in doc.select('a[href^="#"]'):
        if a.find_parent("header") and a.find_parent("nav") and LINKS[a["href"]] == menu:
            a["aria-current"] = "page"
        if a.find_parent(class_="tabs"):
            continue
        a["href"] = link(a["href"], lang)
    # 검색엔진이 다른 탭의 작업도 읽도록 모두 열어 두고, 화면에서는 site.js가 고른 탭만 보여 줍니다.
    for tab in doc.select("[data-tab]"):
        tab.attrs.pop("hidden", None)
    for img in doc.find_all("img"):
        img["src"] = "/" + img["src"]
    button = doc.select_one("#lang")
    button.name = "a"
    button.attrs = {"id": "lang", "href": ("" if lang == "en" else "/en") + page["path"],
                    "hreflang": "ko" if lang == "en" else "en", "lang": "ko" if lang == "en" else "en"}
    button.string = "한국어" if lang == "en" else "English"
    doc.body.append(BeautifulSoup('<script src="/site.js" defer></script>', "html.parser"))
    folder = OUT / ("en" if lang == "en" else "") / page["path"].strip("/")
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "index.html").write_text(str(doc), encoding="utf-8")


shutil.rmtree(OUT, ignore_errors=True)
OUT.mkdir()
for page in PAGES:
    for lang in ("ko", "en"):
        build(page, lang)

fonts = "".join(
    f"@font-face{{font-family:'{family}';font-weight:{w};font-display:swap;src:url(/fonts/{family.replace(' ', '')}-{w}.woff2) format('woff2')}}\n"
    for family, w in [("Gowun Batang", 400), ("Gowun Batang", 700), ("Pretendard", 500), ("Pretendard", 600), ("Pretendard", 700)])
(OUT / "style.css").write_text(fonts + css + "\n#lang{display:flex;align-items:center}\n", encoding="utf-8")
(OUT / "site.js").write_text((HERE / "site.js").read_text(encoding="utf-8").replace("__CHAT__", chat_url), encoding="utf-8")
shutil.copytree(SRC / "img", OUT / "img")
shutil.copytree(SRC / "fonts", OUT / "fonts")
for f in (HERE / "공통").iterdir():
    shutil.copy(f, OUT / f.name)

today = date.today().isoformat()
rows = "".join(
    f"<url><loc>{url(p['path'], lang)}</loc><lastmod>{today}</lastmod>"
    + "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{url(p["path"], l)}"/>' for l in ("ko", "en")) + "</url>\n"
    for p in PAGES for lang in ("ko", "en"))
(OUT / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
    f'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n{rows}</urlset>\n', encoding="utf-8")
# 네이버(Yeti), 구글, AI 검색 로봇을 모두 받습니다.
(OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n", encoding="utf-8")
shutil.make_archive(str(HERE / "site"), "zip", OUT)

print(f"{len(PAGES) * 2}개 페이지를 만들었습니다: {OUT}")
if DOMAIN == "https://example.com":
    print("주의: 도메인을 넣지 않았습니다. 올리기 전에 python build.py https://우리도메인 으로 다시 만드세요.")
if not chat_url:
    print("주의: 채널톡 주소가 비어 있어 상담 버튼이 열리지 않습니다.")
if "준비 중" in source:
    print("주의: 회사 정보에 '준비 중'이 남아 있습니다.")

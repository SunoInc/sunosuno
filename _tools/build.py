#!/usr/bin/env python3
"""Builds the app pages: fish/ and himeji/ (one folder per language, Japanese at the top).

Run from anywhere: python3 _tools/build.py
Edit the text in _tools/text/*.json and the layout in _tools/*.html, never the built index.html files.
Once an app is on sale, set its number in APP_ID to show the App Store link.
"""
import json
from html import escape as e
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://sunosuno.jp/sunosuno/"
APP_ID = {"fish": "6852492329", "himeji": "6853162241"}

CURRENT = ' aria-current="page"'
LANGS = {"ja": "日本語", "en": "English", "ko": "한국어", "zh-Hans": "简体中文", "zh-Hant": "繁體中文",
         "de": "Deutsch", "es": "Español", "fr": "Français"}
# store, screens, privacy, terms, contact
UI = {
    "ja": ["App Storeで見る", "ゲームの画面", "プライバシーポリシー", "利用規約", "お問い合わせ"],
    "en": ["View on the App Store", "Scenes from the game", "Privacy Policy", "Terms of Use", "Contact"],
    "ko": ["App Store에서 보기", "게임 화면", "개인정보 처리방침", "이용약관", "문의"],
    "zh-Hans": ["在 App Store 查看", "游戏画面", "隐私政策", "使用条款", "联系我们"],
    "zh-Hant": ["在 App Store 查看", "遊戲畫面", "隱私權政策", "使用條款", "聯絡我們"],
    "de": ["Im App Store ansehen", "Szenen aus dem Spiel", "Datenschutz", "Nutzungsbedingungen", "Kontakt"],
    "es": ["Ver en el App Store", "Escenas del juego", "Política de privacidad", "Condiciones de uso", "Contacto"],
    "fr": ["Voir sur l’App Store", "Scènes du jeu", "Confidentialité", "Conditions d’utilisation", "Contact"],
}


def path(app, lang):
    return f"{app}/" if lang == "ja" else f"{app}/{lang}/"


def head(app, lang, langs, title, desc):
    alt = "\n".join(f'  <link rel="alternate" hreflang="{l}" href="{SITE}{path(app, l)}" />' for l in langs)
    return f"""<title>{e(title)}</title>
  <meta name="description" content="{e(desc)}" />
  <link rel="canonical" href="{SITE}{path(app, lang)}" />
{alt}
  <meta property="og:type" content="website" />
  <meta property="og:title" content="{e(title)}" />
  <meta property="og:description" content="{e(desc)}" />
  <meta property="og:url" content="{SITE}{path(app, lang)}" />
  <meta property="og:image" content="{SITE}{app}/assets/og.jpg" />
  <meta name="twitter:card" content="summary_large_image" />"""


def lang_links(lang, langs):
    up = "./" if lang == "ja" else "../"
    return "\n".join(
        f'<a href="{up if l == "ja" else up + l + "/"}" lang="{l}" hreflang="{l}"'
        f'{CURRENT if l == lang else ""}>{LANGS[l]}</a>' for l in langs)


def store(app, label):
    return (f'<a class="store" href="https://apps.apple.com/app/id{APP_ID[app]}">{e(label)}</a>'
            if APP_ID[app] else "")


def items(values):
    return "".join(f"<li>{e(v)}</li>" for v in values)


def build(app, values):
    template = (ROOT / "_tools" / f"{app}.html").read_text()
    for lang, v in values.items():
        out = template
        v |= {"lang": lang, "up": "" if lang == "ja" else "../",
              "legal": "#ja" if lang == "ja" else "#en",
              "langs": lang_links(lang, list(values))}
        for key, value in v.items():
            out = out.replace("{{" + key + "}}", value)
        assert "{{" not in out, out[out.index("{{"):][:40]
        file = ROOT / path(app, lang) / "index.html"
        file.parent.mkdir(exist_ok=True)
        file.write_text(out)


def fish():
    text = json.loads((ROOT / "_tools/text/fish.json").read_text())
    pages = {}
    for lang, t in text.items():
        v = {}
        for key, value in t.items():
            if isinstance(value, list):
                v |= {f"{key}{i}": e(x) for i, x in enumerate(value)}
            else:
                v[key] = e(value)
        v |= {"head": head("fish", lang, list(text), t["title"], t["desc"]), "store": store("fish", t["store"])}
        pages[lang] = v
    build("fish", pages)


def himeji():
    text = json.loads((ROOT / "_tools/text/himeji.json").read_text())
    pages = {}
    for lang, t in text.items():
        ui = UI[lang]
        pages[lang] = {
            "head": head("himeji", lang, list(text), f'{t["name"]} | {t["subtitle"]}', t["promo"]),
            "name": e(t["name"]), "subtitle": e(t["subtitle"]), "board": e(t["board"]),
            "story0": e(t["story"][0]), "story1": e(t["story"][1]), "goal": e(t["goal"]),
            "featuresTitle": e(t["features"][0]), "features": items(t["features"][1]),
            "howTitle": e(t["how"][0]), "how": items(t["how"][1]),
            "free": e(t["free"]), "note": e(t["note"]), "store": store("himeji", ui[0]),
            "screens": e(ui[1]), "privacy": e(ui[2]), "terms": e(ui[3]), "contact": e(ui[4]),
        }
    build("himeji", pages)


fish()
himeji()

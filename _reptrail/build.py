"""Run from site root with the path to RepTrail/Subscription.json from the paired iOS checkout."""
import json
import sys
from html import escape
from pathlib import Path

# Language name, support title, introduction
copy = {
    'en': ('English', 'Support',
           'For help or feedback, email info@netralis.ca with your RepTrail and iOS versions, what you tried and what happened.'),
    'fr-CA': ('Français (Canada)', 'Assistance',
              'Pour obtenir de l’aide ou nous faire part de vos commentaires, écrivez à info@netralis.ca. Indiquez les versions de RepTrail et d’iOS, les étapes suivies et le résultat.'),
    'zh-Hans': ('简体中文', '支持',
                '需要帮助或想反馈建议，请发邮件至 info@netralis.ca，注明 RepTrail 和 iOS 版本、操作步骤及实际结果。'),
    'zh-Hant': ('繁體中文', '支援',
                '需要協助或想提供建議，請寄信至 info@netralis.ca，註明 RepTrail 和 iOS 版本、操作步驟及實際結果。'),
    'ja': ('日本語', 'サポート',
           'お問い合わせやご意見は info@netralis.ca までお寄せください。RepTrail と iOS のバージョン、操作手順、実際の結果をお知らせください。'),
    'ko': ('한국어', '지원',
           '도움이 필요하거나 의견이 있으면 info@netralis.ca 로 RepTrail 및 iOS 버전, 진행한 단계와 결과를 알려 주세요.'),
}
mail = 'info@netralis.ca'
contact = f'<a href="mailto:{mail}">{mail}</a>'


def url(lang, page):
    prefix = '' if lang == 'en' else lang + '/'
    return f'/reptrail/{prefix}{page}/'


def render(lang, page, docs, notice):
    doc = docs[page]
    title = escape(doc['title'])
    languages = []
    for code, (name, *_) in copy.items():
        current = ' aria-current="true"' if code == lang else ''
        languages.append(f'<a href="{url(code, page)}" lang="{code}" hreflang="{code}"{current}>{name}</a>')
    nav = []
    for key, item in docs.items():
        current = ' aria-current="page"' if key == page else ''
        nav.append(f'<a href="{url(lang, key)}"{current}>{escape(item["title"])}</a>')
    body = []
    for heading, *paragraphs in doc['sections']:
        body.append(f'<h2>{escape(heading)}</h2>')
        for paragraph in paragraphs:
            body.append(f'<p>{escape(paragraph)}</p>')
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · RepTrail · Netralis Inc.</title>
<link rel="icon" href="/logo.svg">
<link rel="stylesheet" href="/styles.css">
<link rel="stylesheet" href="/reptrail/docs.css">
</head>
<body>
<header><a href="/"><img src="/logo.svg" alt="Netralis" width="40" height="40"> RepTrail</a>
<div>{' '.join(languages)}</div>
<nav>{' '.join(nav)}</nav></header>
<main>
<h1>{title}</h1>
<aside>{escape(notice)}</aside>
<p>{escape(doc['summary'])}</p>
{chr(10).join(body)}
</main>
<footer>Netralis Inc. · {mail}</footer>
</body>
</html>
""".replace(mail, contact)


support_keys = json.loads(Path(__file__).with_name('support.json').read_text())


def support_sections(data, language):
    keys = support_keys[language]

    def section(document, key):
        matches = [row for row in data[document]['sections'] if row[0] == keys[key]]
        if len(matches) != 1:
            raise ValueError(f'{language}: expected one {key} section')
        return matches[0]

    contact_info = section('privacy', 'support')[:3]
    if keys['warning'] not in contact_info:
        raise ValueError(f'{language}: missing or changed support privacy warning')
    return [contact_info, section('terms', 'trial'), section('terms', 'restore'),
            section('terms', 'billing'), section('privacy', 'share'),
            section('privacy', 'retention')[:3]]


def generate(source):
    pages = {}
    for lang, (_, support, intro) in copy.items():
        language = lang.split('-CA')[0]
        data = source[language]
        docs = {
            'support': dict(title=support, summary=intro, sections=support_sections(data, language)),
            'privacy': data['privacy'],
            'terms': data['terms'],
            'health': data['health'],
        }
        for page in docs:
            path = Path(url(lang, page)[1:]) / 'index.html'
            pages[path] = render(lang, page, docs, data['words']['effectiveDate'])
    return pages


if __name__ == '__main__':
    for path, text in generate(json.loads(Path(sys.argv[1]).read_text())).items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

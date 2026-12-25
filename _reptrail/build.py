"""Run from site root with the path to RepTrail/Subscription.json at 9eb444f5fd76401902af81d08e46119fbe3958b7."""
import json
import sys
from html import escape
from pathlib import Path

source = json.loads(Path(sys.argv[1]).read_text())
# Language name, support title, introduction, export instructions, review notice
copy = {
    'en': ('English', 'Support',
           'For help or feedback, email info@netralis.ca with your RepTrail and iOS versions, what you tried and what happened.',
           'Open an earned badge in Progress and preview the image before saving or sharing it. This exports an image only. There is no full data export or import. Save important details separately before clearing data.',
           'This document takes effect when the final version is first published on this website.'),
    'fr-CA': ('Français (Canada)', 'Assistance',
              'Pour obtenir de l’aide ou nous faire part de vos commentaires, écrivez à info@netralis.ca. Indiquez les versions de RepTrail et d’iOS, les étapes suivies et le résultat.',
              'Dans la section de suivi de vos progrès, ouvrez un badge obtenu et vérifiez l’aperçu avant d’enregistrer ou de partager l’image. Seule l’image est exportée. L’app ne permet pas d’exporter ni d’importer toutes les données. Conservez les renseignements importants ailleurs avant de les effacer.',
              'Ce document prendra effet dès la première publication de sa version définitive sur ce site.'),
    'zh-Hans': ('简体中文', '支持',
                '需要帮助或想反馈建议，请发邮件至 info@netralis.ca，注明 RepTrail 和 iOS 版本、操作步骤及实际结果。',
                '在进度页打开已获得的勋章，预览后可保存或分享图片。只能导出图片，暂不支持整库导出或导入。清空前请另行保存重要记录。',
                '本文件自正式版首次在本网站公布之日起生效。'),
    'zh-Hant': ('繁體中文', '支援',
                '需要協助或想提供建議，請寄信至 info@netralis.ca，註明 RepTrail 和 iOS 版本、操作步驟及實際結果。',
                '在進度頁面開啟已獲得的勳章，預覽後即可儲存或分享圖片。只能匯出圖片，無法匯出或匯入整份資料庫。清除前請另行儲存重要紀錄。',
                '本文件自正式版首次在本網站公布之日起生效。'),
    'ja': ('日本語', 'サポート',
           'お問い合わせやご意見は info@netralis.ca までお寄せください。RepTrail と iOS のバージョン、操作手順、実際の結果をお知らせください。',
           '進捗画面で獲得済みのバッジを開き、プレビューを確認してから画像を保存または共有できます。書き出せるのは画像のみです。全データの書き出しや読み込みはできません。削除する前に大切な記録を別途保存してください。',
           '本書は、正式版がこのサイトで初めて公開された日に発効します。'),
    'ko': ('한국어', '지원',
           '도움이 필요하거나 의견이 있으면 info@netralis.ca 로 RepTrail 및 iOS 버전, 진행한 단계와 결과를 알려 주세요.',
           '진행 상황 화면에서 획득한 배지를 열고 미리 보기를 확인한 후 이미지를 저장하거나 공유하세요. 이미지만 내보낼 수 있습니다. 전체 데이터 내보내기와 가져오기는 지원하지 않습니다. 삭제하기 전에 중요한 기록은 따로 보관하세요.',
           '이 문서는 최종본을 이 웹사이트에 처음 게시한 날부터 적용됩니다.'),
}
# Keep the operational retention target internal. Provider recovery windows vary.
support_safety = {
    'en': 'Please do not email health details or measurements. If a screenshot is necessary, hide names, health information and other identifying details before sending it.',
    'fr-CA': 'N’envoyez ni renseignements de santé ni mesures corporelles par courriel. Si une capture d’écran est nécessaire, masquez les noms, les données de santé et tout autre renseignement permettant de vous identifier.',
    'zh-Hans': '请勿通过邮件发送健康资料或身体测量值。如需截图，请先遮挡姓名、健康信息和其他可识别身份的内容。',
    'zh-Hant': '請勿透過電子郵件傳送健康資料或身體測量值。如需附上截圖，請先遮住姓名、健康資訊及其他可識別身分的內容。',
    'ja': '健康情報や身体の測定値はメールで送らないでください。画面の画像が必要な場合は、氏名、健康情報など個人を特定できる情報を隠してからお送りください。',
    'ko': '건강 정보나 신체 측정값을 이메일로 보내지 마세요. 화면 캡처가 필요하다면 이름, 건강 정보 등 개인을 식별할 수 있는 내용을 먼저 가려 주세요.',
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


for lang, (_, support, intro, export, pending) in copy.items():
    data = source[lang.split('-CA')[0]]
    privacy = data['privacy']['sections']
    terms = data['terms']['sections']
    privacy[2].append(export)
    privacy[4].insert(1, support_safety[lang])
    docs = {
        'support': dict(title=support, summary=intro, sections=[
            privacy[4][:3], terms[1], terms[3], terms[2], privacy[2], privacy[6][:3]]),
        'privacy': data['privacy'],
        'terms': data['terms'],
        'health': data['health'],
    }
    for page in docs:
        folder = Path(url(lang, page)[1:])
        folder.mkdir(parents=True, exist_ok=True)
        (folder / 'index.html').write_text(render(lang, page, docs, data['words']['draft'] + ' · ' + pending))

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Single Static Site Generator for Dr. Eng. Abdulmajeed Albatati Portfolio
Generates at repository root:
- index.html (homepage, identical to HEAD:index.html minus admin & with direct contact actions)
- articles/<id>/index.html
- opinions/<id>/index.html
- books/<id>/index.html
- 404.html
- sitemap.xml
- llms.txt
- llms-full.txt
"""

import html
import json
from pathlib import Path
import re
import shutil
import urllib.parse

REPO_ROOT = Path(__file__).resolve().parent
DB_PATH = REPO_ROOT / 'data' / 'database.json'
SITE_ORIGIN = 'https://asalbatati.com'
SITE_URL = 'https://asalbatati.com/'
FALLBACK_IMAGE = f"{SITE_ORIGIN}/extracted_data/brand_assets/home_1.JPG"

SECTION_CONFIG = {
    'articles': {
        'collection': 'articles',
        'type': 'article',
        'name': 'المقالات',
        'anchor': '#articles',
        'badge': 'مقالة رأي',
        'schemaType': 'Article',
        'dir_name': 'articles'
    },
    'opinions': {
        'collection': 'subjects',
        'type': 'opinion',
        'name': 'مواضيع رأي',
        'anchor': '#subjects',
        'badge': 'موضوع رأي',
        'schemaType': 'Article',
        'dir_name': 'opinions'
    },
    'books': {
        'collection': 'books',
        'type': 'book',
        'name': 'الأبحاث والكتب',
        'anchor': '#books',
        'badge': 'بحث / كتاب',
        'schemaType': 'CreativeWork',
        'dir_name': 'books'
    }
}


def e(s):
    if s is None:
        return ''
    return html.escape(str(s))


def escape_html(s):
    if s is None:
        return ''
    return html.escape(str(s), quote=True)


def escape_xml(s):
    if s is None:
        return ''
    return (str(s)
            .replace('&', '&amp;')
            .replace('<', '&lt;')
            .replace('>', '&gt;')
            .replace('"', '&quot;')
            .replace("'", '&apos;'))


def collapse_whitespace(s):
    return re.sub(r'\s+', ' ', str(s or '')).strip()


def make_excerpt(text, limit=300):
    if not text:
        return ''
    trimmed = str(text).strip()
    if len(trimmed) <= limit:
        return trimmed
    cut = trimmed[:limit]
    last_space = cut.rfind(' ')
    if last_space != -1:
        cut = cut[:last_space]
    return cut + '…'


def get_meta_description(text, fallback=''):
    raw = text or fallback
    collapsed = collapse_whitespace(raw)
    if not collapsed:
        return ''
    if len(collapsed) <= 155:
        return collapsed
    cut = collapsed[:155]
    last_space = cut.rfind(' ')
    return (cut[:last_space] if last_space != -1 else cut) + '...'


def parse_date_to_iso(date_str):
    if not date_str or not isinstance(date_str, str):
        return None
    match = re.match(r'^(\d{1,2})/(\d{1,2})/(\d{4})$', date_str.strip())
    if not match:
        return None
    day = match.group(1).zfill(2)
    month = match.group(2).zfill(2)
    year = match.group(3)
    return f"{year}-{month}-{day}"


def to_clean_path(p):
    if not p:
        return ''
    if p.startswith('http://') or p.startswith('https://'):
        return urllib.parse.quote(p, safe='/:')
    clean = p if p.startswith('/') else '/' + p
    return urllib.parse.quote(clean, safe='/:')


def to_absolute_url(p, fallback=''):
    target = p or fallback
    if not target:
        return ''
    if target.startswith('http://') or target.startswith('https://'):
        return urllib.parse.quote(target, safe='/:')
    clean = target if target.startswith('/') else '/' + target
    return f"{SITE_ORIGIN}{urllib.parse.quote(clean, safe='/:')}"


def render_layout(title, head_extra='', body=''):
    return f'''<!DOCTYPE html>
<html lang="ar" dir="rtl" class="scroll-smooth">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{escape_html(title)}</title>
  {head_extra}
  <!-- Tailwind CSS -->
  <script src="https://cdn.tailwindcss.com"></script>
  
  <!-- Google Fonts: Readex Pro & Plus Jakarta Sans -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700&family=Readex+Pro:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
  
  <link rel="stylesheet" href="/css/styles.css">

  <script>
    tailwind.config = {{
      theme: {{
        screens: {{
          'xs': '480px',
          'sm': '640px',
          'md': '768px',
          'lg': '1024px',
          'xl': '1280px',
          '2xl': '1536px',
        }},
        extend: {{
          fontFamily: {{
            sans: ['Readex Pro', 'sans-serif'],
          }},
          colors: {{
            brand: {{
              50: '#ecfdf5',
              100: '#d1fae5',
              500: '#10b981',
              600: '#059669',
              700: '#047857',
              800: '#065f46',
              900: '#064e3b',
            }}
          }}
        }}
      }}
    }};
  </script>
</head>
<body class="text-slate-800 antialiased p-2.5 sm:p-4 lg:p-6 bg-slate-50 min-h-screen selection:bg-emerald-500 selection:text-white overflow-x-hidden w-full max-w-full flex flex-col justify-between">

  <div class="max-w-4xl mx-auto space-y-4 sm:space-y-6 w-full flex-1">
    <!-- Top Navigation Bar -->
    <header class="bg-white/80 backdrop-blur border border-slate-200/80 rounded-2xl p-3 sm:p-4 shadow-xs flex items-center justify-between gap-3">
      <a href="{SITE_ORIGIN}/" class="flex items-center gap-2.5 text-slate-900 hover:text-emerald-700 transition">
        <img src="/extracted_data/brand_assets/home_1.JPG" alt="د. م. عبدالمجيد البطاطي" class="w-8 h-8 rounded-full object-cover border border-emerald-500">
        <span class="font-bold text-xs sm:text-sm">د. م. عبدالمجيد البطاطي</span>
      </a>
      <a href="{SITE_ORIGIN}/" class="text-xs font-semibold text-emerald-800 bg-emerald-50 hover:bg-emerald-100 px-3 py-1.5 rounded-xl transition flex items-center gap-1.5">
        <span>الصفحة الرئيسية</span>
        <span>←</span>
      </a>
    </header>

    {body}

    <!-- Footer -->
    <footer class="py-6 text-center text-xs text-slate-400 border-t border-slate-200">
      جميع الحقوق محفوظة © د. م. عبدالمجيد البطاطي - <a href="{SITE_ORIGIN}/" class="hover:underline text-slate-500">الموقع الرسمي</a>
    </footer>
  </div>

</body>
</html>'''


def render_not_found_html():
    head_extra = '<meta name="robots" content="noindex, follow">'
    body = f'''
  <main class="max-w-2xl mx-auto w-full my-auto text-center py-12">
    <div class="bg-white/95 border border-slate-200/90 rounded-3xl p-6 sm:p-12 shadow-sm space-y-5">
      <div class="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-emerald-50 text-emerald-700 font-mono text-2xl font-bold shadow-inner">
        404
      </div>
      <h1 class="text-2xl sm:text-3xl font-extrabold text-slate-900 leading-tight">الصفحة غير موجودة</h1>
      <p class="text-xs sm:text-sm text-slate-600 leading-relaxed max-w-md mx-auto">
        عذراً، الرابط أو الصفحة التي تبحث عنها غير متوفرة أو ربما تم تغيير مسارها. يمكنك دائماً العودة إلى الموقع الرئيسي وتصفح المحتوى.
      </p>
      <div class="pt-3">
        <a href="{SITE_ORIGIN}/" class="inline-flex items-center gap-2 py-3 px-6 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs sm:text-sm transition shadow-sm active:scale-95">
          <span>العودة إلى الصفحة الرئيسية</span>
          <span>←</span>
        </a>
      </div>
    </div>
  </main>'''
    return render_layout(title='الصفحة غير موجودة (404) | د. م. عبدالمجيد البطاطي', head_extra=head_extra, body=body)


def render_item_page(config, item, db):
    clean_title = collapse_whitespace(item.get('title'))
    page_title = f"{clean_title} | د. م. عبدالمجيد البطاطي"
    route_prefix = config['dir_name']
    canonical_url = f"{SITE_ORIGIN}/{route_prefix}/{item['id']}/"
    section_url = f"{SITE_ORIGIN}/{config['anchor']}"

    raw_text = item.get('content') or item.get('description') or ''
    fallback_bio = db.get('settings', {}).get('hero_bio') or 'الموقع الرسمي للدكتور المهندس عبدالمجيد بن سعيد البطاطي'
    meta_description = get_meta_description(raw_text, f"{clean_title} - {fallback_bio}")

    raw_image = item.get('image') or item.get('cover_image') or ''
    item_image_url = to_absolute_url(raw_image, FALLBACK_IMAGE)
    clean_image_src = to_clean_path(raw_image) if raw_image else ''

    profile = db.get('profile', {})
    settings = db.get('settings', {})

    author_name = profile.get('name', {}).get('honorific_ar') or 'د. م. عبدالمجيد البطاطي'
    if profile.get('name', {}).get('arabic'):
        author_heading = f"د. م. {profile['name']['arabic']}"
    else:
        author_heading = author_name
    author_badge = settings.get('hero_tagline', '')
    author_bio = settings.get('hero_bio', '')

    # JSON-LD
    item_node = {
        '@type': config['schemaType'],
        '@id': canonical_url,
        'headline': clean_title,
        'name': clean_title,
        'description': meta_description,
        'url': canonical_url,
        'image': item_image_url,
        'inLanguage': 'ar',
        'author': {
            '@id': f"{SITE_ORIGIN}/#person",
            'name': author_name
        },
        'mainEntityOfPage': canonical_url
    }

    iso_date = parse_date_to_iso(item.get('date'))
    if iso_date:
        item_node['datePublished'] = iso_date

    if config['type'] == 'book' and item.get('pdf_file'):
        item_node['associatedMedia'] = {
            '@type': 'MediaObject',
            'contentUrl': to_absolute_url(item['pdf_file']),
            'encodingFormat': 'application/pdf'
        }

    breadcrumb_node = {
        '@type': 'BreadcrumbList',
        'itemListElement': [
            {
                '@type': 'ListItem',
                'position': 1,
                'name': 'الرئيسية',
                'item': f"{SITE_ORIGIN}/"
            },
            {
                '@type': 'ListItem',
                'position': 2,
                'name': config['name'],
                'item': section_url
            },
            {
                '@type': 'ListItem',
                'position': 3,
                'name': clean_title,
                'item': canonical_url
            }
        ]
    }

    json_ld_graph = {
        '@context': 'https://schema.org',
        '@graph': [item_node, breadcrumb_node]
    }
    json_ld_string = json.dumps(json_ld_graph, ensure_ascii=False).replace('<', '\\u003c')

    head_extra = f'''
  <meta name="title" content="{escape_html(page_title)}">
  <meta name="description" content="{escape_html(meta_description)}">
  <meta name="author" content="{escape_html(author_name)}">
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
  <link rel="canonical" href="{escape_html(canonical_url)}">

  <!-- Open Graph / Social -->
  <meta property="og:type" content="article">
  <meta property="og:url" content="{escape_html(canonical_url)}">
  <meta property="og:title" content="{escape_html(page_title)}">
  <meta property="og:description" content="{escape_html(meta_description)}">
  <meta property="og:image" content="{escape_html(item_image_url)}">
  <meta property="og:site_name" content="منصة د. م. عبدالمجيد البطاطي">
  <meta property="og:locale" content="ar_SA">

  <!-- Twitter Cards -->
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:url" content="{escape_html(canonical_url)}">
  <meta name="twitter:title" content="{escape_html(page_title)}">
  <meta name="twitter:description" content="{escape_html(meta_description)}">
  <meta name="twitter:image" content="{escape_html(item_image_url)}">

  <!-- JSON-LD -->
  <script type="application/ld+json">
  {json_ld_string}
  </script>'''

    # Subtitle
    subtitle_html = ''
    if item.get('subtitle'):
        subtitle_html = f'''<h2 class="text-sm sm:text-base font-semibold text-emerald-700 leading-snug break-words-safe">{escape_html(item['subtitle'])}</h2>'''

    # Featured Media
    media_html = ''
    if clean_image_src:
        if config['type'] == 'book':
            media_html = f'''
      <div class="h-64 sm:h-80 rounded-2xl overflow-hidden bg-slate-50 flex items-center justify-center p-3 border border-slate-100 shadow-inner">
        <img src="{escape_html(clean_image_src)}" alt="{escape_html(clean_title)}" class="max-h-full object-contain" onerror="this.parentElement.style.display='none'">
      </div>'''
        else:
            media_html = f'''
      <div class="max-h-96 rounded-2xl overflow-hidden bg-slate-100 border border-slate-100 shadow-inner">
        <img src="{escape_html(clean_image_src)}" alt="{escape_html(clean_title)}" class="w-full h-full object-cover" onerror="this.parentElement.style.display='none'">
      </div>'''

    # Book PDF Link
    book_pdf_html = ''
    if config['type'] == 'book' and item.get('pdf_file'):
        pdf_url = to_clean_path(item['pdf_file'])
        book_pdf_html = f'''
      <div class="pt-2">
        <a href="{escape_html(pdf_url)}" target="_blank" download class="inline-flex items-center gap-2 py-3 px-6 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs sm:text-sm transition shadow-sm active:scale-95 whitespace-nowrap">
          <span>تحميل البحث (PDF)</span>
          <svg class="w-4 h-4 rotate-180 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M19 14l-7 7m0 0l-7-7m7 7V3"></path></svg>
        </a>
      </div>'''

    # Other items from the same section
    collection = db.get(config['collection'], [])
    other_items = [it for it in collection if it.get('id') != item.get('id')]
    more_items_html = ''
    if other_items:
        items_list = []
        for other in other_items:
            other_title = collapse_whitespace(other.get('title'))
            other_href = f"/{route_prefix}/{other['id']}/"
            other_date = escape_html(other.get('date', ''))
            items_list.append(f'''
        <a href="{escape_html(other_href)}" class="p-3.5 sm:p-4 rounded-xl bg-white/70 border border-slate-200/80 hover:border-emerald-500 hover:bg-white transition shadow-xs flex flex-col justify-between space-y-2 group">
          <div class="space-y-1">
            <div class="flex items-center justify-between text-[11px] text-slate-500 font-mono">
              <span>📅 {other_date}</span>
              <span class="text-emerald-700 font-semibold group-hover:underline">عرض</span>
            </div>
            <h4 class="text-xs sm:text-sm font-bold text-slate-900 group-hover:text-emerald-800 transition leading-snug line-clamp-2 break-words-safe">
              {escape_html(other_title)}
            </h4>
          </div>
        </a>''')
        more_items_html = f'''
      <section class="mt-8 pt-6 border-t border-slate-200/80 space-y-4">
        <div class="flex items-center justify-between">
          <h3 class="text-base sm:text-lg font-bold text-slate-900 flex items-center gap-2">
            <span class="w-2 h-2 rounded-full bg-emerald-500"></span>
            <span>المزيد من قسم {escape_html(config['name'])}</span>
          </h3>
          <a href="{escape_html(section_url)}" class="text-xs font-semibold text-emerald-700 hover:text-emerald-800 transition">
            عرض الكل ←
          </a>
        </div>
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 sm:gap-4">
          {''.join(items_list)}
        </div>
      </section>'''

    author_badge_html = f'<span class="text-[11px] text-emerald-800 bg-emerald-100/70 px-2 py-0.5 rounded-md font-semibold self-center sm:self-auto">{escape_html(author_badge)}</span>' if author_badge else ''
    author_bio_html = f'<p class="text-xs text-slate-600 leading-relaxed">{escape_html(author_bio)}</p>' if author_bio else ''

    body = f'''
    <!-- Breadcrumb -->
    <nav aria-label="مسار التصفح" class="flex items-center gap-2 text-xs text-slate-500 flex-wrap px-1">
      <a href="{SITE_ORIGIN}/" class="hover:text-emerald-700 transition">الرئيسية</a>
      <span class="text-slate-400">›</span>
      <a href="{escape_html(section_url)}" class="hover:text-emerald-700 transition">{escape_html(config['name'])}</a>
      <span class="text-slate-400">›</span>
      <span class="text-slate-800 font-medium truncate max-w-[200px] sm:max-w-md">{escape_html(clean_title)}</span>
    </nav>

    <!-- Main Content Card -->
    <article class="bg-white/90 border border-slate-200/80 rounded-2xl p-5 sm:p-8 shadow-sm space-y-6">
      <header class="space-y-3">
        <div class="flex items-center justify-between text-xs text-slate-500 font-mono">
          <span>📅 {escape_html(item.get('date', ''))}</span>
          <span class="text-emerald-700 bg-emerald-50 px-2.5 py-0.5 rounded text-[11px] font-semibold whitespace-nowrap">{escape_html(config['badge'])}</span>
        </div>
        <h1 class="text-xl sm:text-2xl md:text-3xl font-extrabold text-slate-900 leading-snug break-words-safe">{escape_html(clean_title)}</h1>
        {subtitle_html}
      </header>

      {media_html}
      {book_pdf_html}

      <div class="text-xs sm:text-sm md:text-base text-slate-700 leading-loose whitespace-pre-line font-normal break-words-safe pt-4 border-t border-slate-100">
{escape_html(raw_text)}
      </div>

      <!-- Author Box -->
      <section class="mt-8 pt-6 border-t border-slate-200/80">
        <div class="p-4 sm:p-5 rounded-2xl bg-slate-50 border border-slate-200/80 flex flex-col sm:flex-row items-center sm:items-start gap-4">
          <img src="/extracted_data/brand_assets/home_1.JPG" alt="{escape_html(author_heading)}" class="w-16 h-16 sm:w-20 sm:h-20 rounded-full object-cover border-2 border-emerald-500 shadow-xs flex-shrink-0">
          <div class="space-y-1.5 text-center sm:text-right flex-1">
            <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-1">
              <h3 class="text-sm sm:text-base font-bold text-slate-900">{escape_html(author_heading)}</h3>
              {author_badge_html}
            </div>
            {author_bio_html}
            <div class="pt-1">
              <a href="{SITE_ORIGIN}/#about" class="text-xs font-bold text-emerald-700 hover:text-emerald-800 transition inline-flex items-center gap-1">
                <span>نبذة كاملة عن الكاتب والسيرة الذاتية</span>
                <span>←</span>
              </a>
            </div>
          </div>
        </div>
      </section>

      {more_items_html}

    </article>'''

    return render_layout(title=page_title, head_extra=head_extra, body=body)


def render_section_index_page(config, items, db):
    route_prefix = config['dir_name']
    section_url = f"{SITE_ORIGIN}/{route_prefix}/"
    page_title = f"{config['name']} | د. م. عبدالمجيد البطاطي"
    meta_description = f"جميع {config['name']} للدكتور المهندس عبدالمجيد بن سعيد البطاطي — {len(items)} عنصراً."
    item_elements = []
    for item in items:
        item_url = f"/{route_prefix}/{item['id']}/"
        title = collapse_whitespace(item.get('title'))
        excerpt = make_excerpt(item.get('content') or item.get('description') or '', 200)
        item_elements.append(f'''        <a href="{escape_html(item_url)}" class="p-3.5 sm:p-4 rounded-xl bg-white/70 border border-slate-200/80 hover:border-emerald-500 hover:bg-white transition shadow-xs flex flex-col justify-between space-y-2 group">
          <div class="space-y-1">
            <div class="flex items-center justify-between text-[11px] text-slate-500 font-mono">
              <span>📅 {escape_html(item.get('date', ''))}</span>
              <span class="text-emerald-700 font-semibold group-hover:underline">عرض</span>
            </div>
            <h4 class="text-xs sm:text-sm font-bold text-slate-900 group-hover:text-emerald-800 transition leading-snug break-words-safe">{escape_html(title)}</h4>
            <p class="text-xs text-slate-600 leading-relaxed line-clamp-2">{escape_html(excerpt)}</p>
          </div>
        </a>''')
    list_json = ', '.join(
        f'{{"@type": "ListItem", "position": {i + 1}, "url": "{SITE_ORIGIN}/{route_prefix}/{it["id"]}/", "name": {json.dumps(collapse_whitespace(it.get("title")), ensure_ascii=False)}}}'
        for i, it in enumerate(items))
    head_extra = f'''  <link rel="canonical" href="{section_url}">
  <meta name="description" content="{escape_html(meta_description)}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{section_url}">
  <meta property="og:title" content="{escape_html(page_title)}">
  <meta property="og:description" content="{escape_html(meta_description)}">
  <meta name="twitter:card" content="summary">
  <meta name="twitter:url" content="{section_url}">
  <meta name="twitter:title" content="{escape_html(page_title)}">
  <meta name="twitter:description" content="{escape_html(meta_description)}">
  <script type="application/ld+json">
  {{"@context": "https://schema.org", "@type": "CollectionPage", "@id": "{section_url}", "url": "{section_url}", "name": "{escape_html(config['name'])}", "isPartOf": {{"@id": "{SITE_ORIGIN}/#website"}}, "mainEntity": {{"@type": "ItemList", "itemListElement": [{list_json}]}}}}
  </script>'''
    body = f'''
    <nav aria-label="مسار التصفح" class="flex items-center gap-2 text-xs text-slate-500 flex-wrap px-1">
      <a href="{SITE_ORIGIN}/" class="hover:text-emerald-700 transition">الرئيسية</a>
      <span class="text-slate-400">›</span>
      <span class="text-slate-800 font-medium">{escape_html(config['name'])}</span>
    </nav>
    <main class="bg-white/90 border border-slate-200/80 rounded-2xl p-5 sm:p-8 shadow-sm space-y-6">
      <header class="space-y-2">
        <h1 class="text-xl sm:text-2xl md:text-3xl font-extrabold text-slate-900 leading-snug">{escape_html(config['name'])}</h1>
        <p class="text-xs sm:text-sm text-slate-600 leading-relaxed">{escape_html(meta_description)}</p>
      </header>
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 sm:gap-4">
        {''.join(item_elements)}
      </div>
    </main>'''
    return render_layout(title=page_title, head_extra=head_extra, body=body)


def item_lastmod(item):
    iso = parse_date_to_iso(item.get('date'))
    if iso:
        return iso
    year = str(item.get('date') or '').strip()
    if re.match(r'^\d{4}$', year):
        return f"{year}-01-01"
    return '2026-11-28'


def generate_sitemap_xml(db):
    # (url, lastmod): homepage and section indexes were last changed
    # 2026-11-28; item pages use their published date.
    entries = [(f"{SITE_ORIGIN}/", '2026-11-28')]
    for prefix, collection in (('articles', 'articles'), ('opinions', 'subjects'), ('books', 'books')):
        entries.append((f"{SITE_ORIGIN}/{prefix}/", '2026-11-28'))
        for item in db.get(collection, []):
            entries.append((f"{SITE_ORIGIN}/{prefix}/{item['id']}/", item_lastmod(item)))

    url_elements = '\n'.join(
        f"  <url>\n    <loc>{escape_xml(u)}</loc>\n    <lastmod>{lastmod}</lastmod>\n  </url>"
        for u, lastmod in entries)
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{url_elements}
</urlset>'''


def build_llms_header(db):
    profile = db.get('profile', {})
    settings = db.get('settings', {})
    cv = db.get('cv', {})
    eng_name = profile.get('name', {}).get('english') or 'Abdulmajeed Saeed Albatati'
    summary_ar = cv.get('summary', '').strip()
    eng_sentence = f"Official portfolio and publications of Dr. Eng. {eng_name}, PhD in Business Administration, consultant engineer (Saudi Council of Engineers #201226), and certified arbitrator accredited by the Saudi Ministry of Justice based in Jeddah, Saudi Arabia."
    summary_block = f"> {summary_ar} {eng_sentence}" if summary_ar else f"> {eng_sentence}"

    lines = [
        '# د. م. عبدالمجيد البطاطي (Dr. Eng. Abdulmajeed Albatati)',
        '',
        summary_block,
        '',
        '## معلومات أساسية (Key Facts)'
    ]

    for t in profile.get('titles', []):
        trimmed = str(t or '').strip()
        if trimmed:
            lines.append(f"- {trimmed}")

    for q in profile.get('academic_qualifications', []):
        degree = str(q.get('degree') or '').strip()
        inst = str(q.get('institution') or '').strip()
        if degree and inst:
            lines.append(f"- {degree} — {inst}")
        elif degree:
            lines.append(f"- {degree}")

    if settings.get('address'):
        addr = str(settings['address']).strip()
        if addr:
            lines.append(f"- {addr}")

    return lines


def build_llms_tail(db):
    cv = db.get('cv', {})
    settings = db.get('settings', {})
    profile = db.get('profile', {})
    lines = ['', '## السيرة الذاتية (Curriculum Vitae)']
    pdf_ar = to_absolute_url(cv.get('pdf_ar'), '/extracted_data/cv/Abdulmajeed_Albatati_CV_Arabic.pdf')
    pdf_en = to_absolute_url(cv.get('pdf_en'), '/extracted_data/cv/Abdulmajeed_Albatati_CV_English.pdf')

    lines.append(f"- [السيرة الذاتية المهنية (عربي)]({pdf_ar}): السيرة الذاتية الشاملة باللغة العربية بصيغة PDF")
    lines.append(f"- [Professional Curriculum Vitae (English)]({pdf_en}): Full professional curriculum vitae in English (PDF)")

    lines.extend(['', '## التواصل (Contact)', f"- الموقع الرسمي: {SITE_ORIGIN}/"])

    if settings.get('contact_email'):
        lines.append(f"- البريد الإلكتروني: {str(settings['contact_email']).strip()}")

    country_code = str(profile.get('country_code') or '').strip()
    raw_phone = re.sub(r'^0+', '', str(settings.get('phone') or '').strip())
    phone = f"{country_code}{raw_phone}" if (country_code and raw_phone) else (raw_phone or country_code)
    if phone:
        lines.append(f"- الهاتف: {phone}")

    return lines


def generate_llms_txt(db):
    lines = list(build_llms_header(db))

    lines.extend(['', '## المقالات (Articles)'])
    for a in db.get('articles', []):
        title = collapse_whitespace(a.get('title'))
        url = f"{SITE_ORIGIN}/articles/{a['id']}/"
        summary = get_meta_description(a.get('content'), title)
        lines.append(f"- [{title}]({url}): {summary}")

    lines.extend(['', '## مواضيع رأي (Opinion Topics)'])
    for s in db.get('subjects', []):
        title = collapse_whitespace(s.get('title'))
        url = f"{SITE_ORIGIN}/opinions/{s['id']}/"
        summary = get_meta_description(s.get('content'), title)
        lines.append(f"- [{title}]({url}): {summary}")

    lines.extend(['', '## الأبحاث والكتب (Research & Books)'])
    for b in db.get('books', []):
        title = collapse_whitespace(b.get('title'))
        url = f"{SITE_ORIGIN}/books/{b['id']}/"
        summary = get_meta_description(b.get('description'), 'بحث علمي منشور للمؤلف بصيغة PDF.')
        lines.append(f"- [{title}]({url}): {summary}")

    lines.extend(build_llms_tail(db))
    return '\n'.join(lines) + '\n'


def generate_llms_full_txt(db):
    lines = list(build_llms_header(db))

    lines.extend(['', '## المقالات (Articles)'])
    for a in db.get('articles', []):
        title = collapse_whitespace(a.get('title'))
        url = f"{SITE_ORIGIN}/articles/{a['id']}/"
        lines.extend(['', f"### [{title}]({url})", f"- الرابط: {url}", f"- تاريخ النشر: {a.get('date') or ''}", ''])
        lines.append(a.get('content', '').strip() if a.get('content') else 'لا يوجد نص للمقال.')

    lines.extend(['', '## مواضيع رأي (Opinion Topics)'])
    for s in db.get('subjects', []):
        title = collapse_whitespace(s.get('title'))
        url = f"{SITE_ORIGIN}/opinions/{s['id']}/"
        lines.extend(['', f"### [{title}]({url})", f"- الرابط: {url}", f"- تاريخ النشر: {s.get('date') or ''}"])
        if s.get('subtitle'):
            lines.append(f"- الموضوع الفرعي: {s['subtitle']}")
        lines.extend(['', s.get('content', '').strip() if s.get('content') else 'لا يوجد نص للموضوع.'])

    lines.extend(['', '## الأبحاث والكتب (Research & Books)'])
    for b in db.get('books', []):
        title = collapse_whitespace(b.get('title'))
        url = f"{SITE_ORIGIN}/books/{b['id']}/"
        pdf_url = to_absolute_url(b.get('pdf_file')) if b.get('pdf_file') else ''
        lines.extend(['', f"### [{title}]({url})", f"- الرابط: {url}", f"- تاريخ النشر: {b.get('date') or ''}"])
        if pdf_url:
            lines.append(f"- رابط التحميل (PDF): {pdf_url}")
        lines.extend(['', b.get('description', '').strip() if b.get('description') else 'بحث علمي منشور للمؤلف بصيغة PDF.'])

    lines.extend(build_llms_tail(db))
    return '\n'.join(lines) + '\n'


def generate_homepage_html(db):
    profile = db.get('profile', {})
    settings = db.get('settings', {})
    cv = db.get('cv', {})
    books = db.get('books', [])
    articles = db.get('articles', [])
    subjects = db.get('subjects', [])
    events = db.get('events', [])
    career_milestones = profile.get('career_milestones', [])

    # Build Qualifications HTML (HEAD structure)
    qual_html_items = []
    for q in profile.get('academic_qualifications', []):
        year_badge = f'<span class="text-[10px] sm:text-[11px] font-mono font-semibold text-emerald-800 bg-emerald-50 px-2 py-0.5 rounded-md flex-shrink-0 whitespace-nowrap">{e(q.get("year"))}</span>' if q.get('year') else ''
        details_p = f'<p class="text-[11px] text-slate-500 break-words-safe">{e(q.get("details"))}</p>' if q.get('details') else ''
        topic_p = f'<p class="text-[11px] text-slate-500 leading-relaxed border-t border-slate-100 pt-1 mt-1 break-words-safe"><strong>موضوع البحث:</strong> {e(q.get("topic"))}</p>' if q.get('topic') else ''
        qual_html_items.append(f'''
      <div class="p-3.5 sm:p-4 rounded-2xl bg-white/70 border border-slate-200/70 hover:bg-white transition space-y-1.5 shadow-xs">
        <div class="flex items-start justify-between gap-2">
          <h5 class="text-xs sm:text-sm font-bold text-slate-900 leading-snug break-words-safe">{e(q.get("degree"))}</h5>
          {year_badge}
        </div>
        <p class="text-xs text-slate-600 font-medium break-words-safe">{e(q.get("institution"))}</p>
        {details_p}
        {topic_p}
      </div>''')
    qual_html = '\n'.join(qual_html_items)

    # Build Career Milestones HTML (HEAD structure)
    milestones_html_items = []
    for m in career_milestones:
        milestones_html_items.append(f'''
      <div class="p-3.5 sm:p-4 rounded-2xl bg-white/70 border border-slate-200/70 hover:bg-white transition space-y-1 shadow-xs">
        <div class="flex items-start justify-between gap-2">
          <h5 class="text-xs sm:text-sm font-bold text-slate-900 leading-snug break-words-safe">{e(m.get("role"))}</h5>
          <span class="text-[10px] sm:text-[11px] font-mono font-semibold text-emerald-800 bg-emerald-50 px-2 py-0.5 rounded-md flex-shrink-0 whitespace-nowrap">{e(m.get("period"))}</span>
        </div>
        <p class="text-xs text-emerald-700 font-medium break-words-safe">{e(m.get("org"))}</p>
        <p class="text-[11px] text-slate-500 leading-relaxed break-words-safe">{e(m.get("details"))}</p>
      </div>''')
    milestones_html = '\n'.join(milestones_html_items)

    # Build Titles HTML (HEAD structure)
    titles_html_items = []
    for t in profile.get('titles', []):
        titles_html_items.append(f'''
      <div class="p-2.5 sm:p-3 rounded-xl bg-white/70 border border-slate-200/70 flex items-center gap-2.5 text-xs font-semibold text-slate-800 shadow-xs">
        <span class="w-2 h-2 rounded-full bg-emerald-500 flex-shrink-0"></span>
        <span class="break-words-safe leading-snug">{e(t)}</span>
      </div>''')
    titles_html = '\n'.join(titles_html_items)

    # Build Scans HTML (HEAD structure)
    scans_ar = cv.get('scans_ar', [])
    scans_en = cv.get('scans_en', [])
    scans_html_items = []
    for i, s in enumerate(scans_ar, 1):
        clean = s.lstrip('/')
        scans_html_items.append(f'''
      <a href="{clean}" target="_blank" class="p-2.5 sm:p-3 rounded-xl bg-white/80 border border-slate-200 hover:border-emerald-500 transition text-center space-y-2 group shadow-xs">
        <div class="h-24 sm:h-28 rounded-lg overflow-hidden bg-slate-100 flex items-center justify-center border">
          <img src="{clean}" alt="شهادة وسيرة ذاتية {i}" class="w-full h-full object-cover group-hover:scale-105 transition">
        </div>
        <span class="block text-[10px] sm:text-[11px] font-bold text-slate-700 group-hover:text-emerald-700 truncate">شهادة عربية {i} 📄</span>
      </a>''')
    for i, s in enumerate(scans_en, 1):
        clean = s.lstrip('/')
        scans_html_items.append(f'''
      <a href="{clean}" target="_blank" class="p-2.5 sm:p-3 rounded-xl bg-white/80 border border-slate-200 hover:border-emerald-500 transition text-center space-y-2 group shadow-xs">
        <div class="h-24 sm:h-28 rounded-lg overflow-hidden bg-slate-100 flex items-center justify-center border">
          <img src="{clean}" alt="شهادة وسيرة ذاتية إنجليزية {i}" class="w-full h-full object-cover group-hover:scale-105 transition">
        </div>
        <span class="block text-[10px] sm:text-[11px] font-bold text-slate-700 group-hover:text-emerald-700 truncate">English Sheet {i} 📜</span>
      </a>''')
    scans_html = '\n'.join(scans_html_items)

    # Build Books HTML (HEAD structure + trailing slash card link)
    books_html_items = []
    for b in books:
        cover = b.get('cover_image') or 'extracted_data/books/covers/01_one.jpg'
        cover = cover.lstrip('/')
        pdf = b.get('pdf_file') or '#'
        pdf = pdf.lstrip('/')
        books_html_items.append(f'''
      <div class="card-interactive p-4 sm:p-5 rounded-2xl bg-white/80 border border-slate-200/80 flex flex-col justify-between space-y-4 shadow-sm" itemscope itemtype="https://schema.org/Book">
        <div class="space-y-3">
          <div class="h-44 sm:h-48 rounded-xl overflow-hidden bg-slate-50 flex items-center justify-center p-2 border border-slate-100 shadow-inner">
            <img src="{e(cover)}" alt="{e(b.get('title'))}" itemprop="image" class="max-h-full object-contain" onerror="this.src='extracted_data/books/covers/01_one.jpg'">
          </div>
          <div class="flex items-center justify-between text-[11px] text-slate-500 font-mono">
            <span itemprop="datePublished">{e(b.get('date'))}</span>
            <span class="text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded font-semibold whitespace-nowrap">بحث / كتاب</span>
          </div>
          <h4 class="font-bold text-sm sm:text-base text-slate-900 leading-snug break-words-safe" itemprop="name"><a href="/books/{b.get('id')}/" class="hover:text-emerald-800 transition">{e(b.get('title'))}</a></h4>
          <p class="text-xs text-slate-600 line-clamp-3 leading-relaxed break-words-safe" itemprop="description">{e(make_excerpt(b.get('description')))}</p>
        </div>
        <div class="pt-3 border-t border-slate-100 flex items-center justify-between gap-2">
          <a href="{e(pdf)}" target="_blank" download class="w-full text-center py-2.5 px-3 rounded-xl bg-emerald-50 hover:bg-emerald-600 text-emerald-800 hover:text-white font-bold text-xs transition active:scale-95 flex items-center justify-center gap-1.5 shadow-xs whitespace-nowrap">
            <span>تحميل البحث (PDF)</span>
            <svg class="w-3.5 h-3.5 rotate-180 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M19 14l-7 7m0 0l-7-7m7 7V3"></path></svg>
          </a>
        </div>
      </div>''')
    books_html = '\n'.join(books_html_items)

    # Build Articles HTML (HEAD structure + trailing slash card link)
    articles_html_items = []
    for a in articles:
        img_clean = (a.get('image') or '').lstrip('/')
        img_tag = f'''
        <div class="h-44 sm:h-48 overflow-hidden bg-slate-100 relative shadow-inner">
          <img src="{e(img_clean)}" alt="{e(a.get('title'))}" itemprop="image" class="w-full h-full object-cover group-hover:scale-105 transition duration-500" onerror="this.parentElement.style.display='none'">
          <div class="absolute inset-0 bg-gradient-to-t from-black/50 via-transparent to-transparent"></div>
          <span class="absolute bottom-2.5 right-2.5 text-[10px] font-bold text-white bg-black/40 backdrop-blur px-2.5 py-0.5 rounded-lg whitespace-nowrap">
            صحيفة البلاد
          </span>
        </div>''' if img_clean else ''

        articles_html_items.append(f'''
      <article class="card-interactive rounded-2xl bg-white/80 border border-slate-200/80 overflow-hidden flex flex-col justify-between shadow-sm group" itemscope itemtype="https://schema.org/Article">
        {img_tag}
        <div class="p-4 sm:p-5 space-y-3 flex-1 flex flex-col justify-between">
          <div class="space-y-2.5">
            <div class="flex items-center justify-between text-xs text-slate-500 font-mono">
              <span itemprop="datePublished">📅 {e(a.get('date'))}</span>
              <span class="text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded text-[11px] font-semibold whitespace-nowrap">مقالة رأي</span>
            </div>
            <h4 class="text-base sm:text-lg font-bold text-slate-900 leading-snug break-words-safe group-hover:text-emerald-800 transition" itemprop="headline"><a href="/articles/{a.get('id')}/" onclick="event.preventDefault(); openReaderModal('article', {a.get('id')})" class="hover:text-emerald-800 transition">{e(a.get('title'))}</a></h4>
            <p class="text-xs sm:text-sm text-slate-600 line-clamp-3 leading-relaxed break-words-safe" itemprop="articleBody">{e(make_excerpt(a.get('content')))}</p>
          </div>
          <div class="pt-3 border-t border-slate-100 flex justify-between items-center text-xs">
            <a href="/articles/{a.get('id')}/" onclick="event.preventDefault(); openReaderModal('article', {a.get('id')})" class="text-xs font-bold text-emerald-700 hover:text-emerald-800 flex items-center gap-1 group whitespace-nowrap">
              <span>قراءة المقال كاملاً</span>
              <span class="group-hover:-translate-x-1 transition duration-200">←</span>
            </a>
            <span class="text-[11px] text-slate-400 whitespace-nowrap">جريدة البلاد</span>
          </div>
        </div>
      </article>''')
    articles_html = '\n'.join(articles_html_items)

    # Build Subjects HTML (HEAD structure + trailing slash card link)
    subjects_html_items = []
    for s in subjects:
        img_clean = (s.get('image') or '').lstrip('/')
        subtitle_h5 = f'<h5 class="text-xs font-semibold text-emerald-700 break-words-safe">{e(s.get("subtitle"))}</h5>' if s.get('subtitle') else ''
        img_tag = f'''
        <div class="h-44 sm:h-48 overflow-hidden bg-slate-100 relative shadow-inner">
          <img src="{e(img_clean)}" alt="{e(s.get('title'))}" class="w-full h-full object-cover group-hover:scale-105 transition duration-500" onerror="this.parentElement.style.display='none'">
          <div class="absolute inset-0 bg-gradient-to-t from-black/50 via-transparent to-transparent"></div>
          <span class="absolute bottom-2.5 right-2.5 text-[10px] font-bold text-white bg-emerald-900/60 backdrop-blur px-2.5 py-0.5 rounded-lg whitespace-nowrap">
            قضية مجتمعية
          </span>
        </div>''' if img_clean else ''

        subjects_html_items.append(f'''
      <div class="card-interactive rounded-2xl bg-white/80 border border-slate-200/80 overflow-hidden flex flex-col justify-between shadow-sm group">
        {img_tag}
        <div class="p-4 sm:p-5 space-y-3 flex-1 flex flex-col justify-between">
          <div class="space-y-2">
            <div class="flex items-center justify-between text-xs text-slate-500 font-mono">
              <span>📅 {e(s.get('date'))}</span>
              <span class="text-emerald-800 bg-emerald-50 px-2.5 py-0.5 rounded text-[11px] font-semibold whitespace-nowrap">موضوع رأي</span>
            </div>
            <h4 class="text-base sm:text-lg font-bold text-slate-900 leading-snug break-words-safe group-hover:text-emerald-800 transition"><a href="/opinions/{s.get('id')}/" onclick="event.preventDefault(); openReaderModal('subject', {s.get('id')})" class="hover:text-emerald-800 transition">{e(s.get('title'))}</a></h4>
            {subtitle_h5}
            <p class="text-xs sm:text-sm text-slate-600 line-clamp-3 leading-relaxed break-words-safe">{e(make_excerpt(s.get('content')))}</p>
          </div>
          <div class="pt-3 border-t border-slate-100 flex justify-between items-center text-xs">
            <a href="/opinions/{s.get('id')}/" onclick="event.preventDefault(); openReaderModal('subject', {s.get('id')})" class="text-xs font-bold text-emerald-700 hover:text-emerald-800 flex items-center gap-1 group whitespace-nowrap">
              <span>قراءة الموضوع كاملاً</span>
              <span class="group-hover:-translate-x-1 transition duration-200">←</span>
            </a>
          </div>
        </div>
      </div>''')
    subjects_html = '\n'.join(subjects_html_items)

    # Build Events HTML (HEAD structure)
    events_html_items = []
    for ev in events:
        images = ev.get('images', [])
        raw_img = images[0] if images else 'extracted_data/brand_assets/home_1.JPG'
        raw_img = raw_img.lstrip('/')
        img_cnt = ev.get('image_count') or (len(images) if images else 1)
        events_html_items.append(f'''
      <div class="card-interactive p-4 sm:p-5 rounded-2xl bg-white/80 border border-slate-200/80 flex flex-col justify-between space-y-4 shadow-sm">
        <div class="space-y-3">
          <div class="h-40 sm:h-44 rounded-xl overflow-hidden bg-slate-900 relative shadow-inner group">
            <img src="{e(raw_img)}" alt="{e(ev.get('title'))}" class="w-full h-full object-cover group-hover:scale-105 transition duration-500" onerror="this.src='extracted_data/brand_assets/home_1.JPG'">
            <div class="absolute inset-0 bg-gradient-to-t from-black/75 via-transparent to-transparent"></div>
            <span class="absolute bottom-2.5 right-2.5 text-white text-xs font-bold bg-black/40 backdrop-blur px-2.5 py-1 rounded-lg whitespace-nowrap">
              📷 {img_cnt} صور
            </span>
          </div>
          <div class="flex items-center justify-between text-[11px] text-slate-500 font-mono">
            <span>{e(ev.get('date'))}</span>
            <span class="text-teal-700 bg-teal-50 px-2 py-0.5 rounded font-semibold whitespace-nowrap">ميداني / إشراف هندسي</span>
          </div>
          <h4 class="font-bold text-sm sm:text-base text-slate-900 leading-snug break-words-safe">{e(ev.get('title'))}</h4>
          <p class="text-xs text-slate-600 line-clamp-3 leading-relaxed break-words-safe">{e(ev.get('content') or 'مشروع وطني ضمن مشاريع أمانة محافظة جدة ووزارة الشؤون البلدية والقروية.')}</p>
        </div>
        <div class="pt-3 border-t border-slate-100 flex justify-between items-center text-xs">
          <button onclick="openEventGallery({ev.get('id')})" class="text-emerald-700 font-bold hover:underline flex items-center gap-1 whitespace-nowrap">
            <span>استعراض الألبوم المصور</span>
            <span>📸</span>
          </button>
        </div>
      </div>''')
    events_html = '\n'.join(events_html_items)

    # Contact calculation
    country_code = profile.get('country_code', '+966')
    country_digits = re.sub(r'\D', '', country_code) or '966'
    raw_phone = settings.get('phone', '0505626375')
    phone_digits = re.sub(r'^0+', '', raw_phone.strip())
    wa_number = f"{country_digits}{phone_digits}"
    wa_url = f"https://wa.me/{wa_number}"
    tel_url = f"tel:+{country_digits}{phone_digits}"
    contact_email = settings.get('contact_email', 'info@asalbatati.net')
    mailto_url = f"mailto:{contact_email}"

    html_content = f'''<!DOCTYPE html>
<html lang="ar" dir="rtl" class="scroll-smooth">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">

  <!-- ============================================== -->
  <!-- 1. PRIMARY SEO META TAGS                       -->
  <!-- ============================================== -->
  <title>د. م. عبدالمجيد البطاطي | دكتوراه إدارة الأعمال ومهندس استشاري | جدة</title>
  <meta name="title" content="د. م. عبدالمجيد البطاطي | دكتوراه إدارة الأعمال ومهندس استشاري | جدة">
  <meta name="description" content="الموقع الرسمي للدكتور المهندس عبدالمجيد بن سعيد البطاطي - دكتوراه في إدارة الأعمال (PhD)، مهندس استشاري معتمد (#201226)، ومحكم معتمد بوزارة العدل. استشارات حوكمة الشركات، التخطيط العمراني، ومشاريع البنية التحتية بجدة.">
  <meta name="keywords" content="عبدالمجيد البطاطي, دكتور عبدالمجيد البطاطي, دكتوراه في ادارة الاعمال, مهندس عبدالمجيد البطاطي, عبدالمجيد بن سعيد بن طالب البطاطي, مهندس استشاري جدة, الهيئة السعودية للمهندسين 201226, محكم معتمد وزارة العدل, حوكمة الشركات العائلية, استشارات هندسية جدة, دراسات السيول جدة, إدارة المشاريع السعودية, جمعية التعاون للمشاريع البيئية, Dr. Abdulmajeed Albatati, Eng. Abdulmajeed Albatati, Consultant Engineer Saudi Arabia, Jeddah Arbitrator">
  <meta name="author" content="د. م. عبدالمجيد بن سعيد البطاطي">
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
  <meta name="googlebot" content="index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1">
  <meta name="bingbot" content="index, follow">
  <link rel="canonical" href="{SITE_URL}">

  <!-- ============================================== -->
  <!-- 2. GEOTARGETING & LOCAL SEO (GEO)              -->
  <!-- ============================================== -->
  <meta name="geo.region" content="SA-02">
  <meta name="geo.placename" content="Jeddah, Makkah Province, Saudi Arabia">
  <meta name="geo.position" content="21.543333;39.172778">
  <meta name="ICBM" content="21.543333, 39.172778">
  <meta name="country" content="Saudi Arabia">
  <meta name="city" content="Jeddah">

  <!-- ============================================== -->
  <!-- 3. OPEN GRAPH / FACEBOOK / LINKEDIN / WHATSAPP -->
  <!-- ============================================== -->
  <meta property="og:type" content="profile">
  <meta property="og:url" content="{SITE_URL}">
  <meta property="og:title" content="د. م. عبدالمجيد البطاطي | دكتوراه إدارة الأعمال ومهندس استشاري">
  <meta property="og:description" content="الموقع الرسمي للدكتور المهندس عبدالمجيد بن سعيد البطاطي - دكتوراه في إدارة الأعمال ومحكم معتمد واستشاري هندسي. أبحاث، مقالات، ومشاريع ميدانية بجدة.">
  <meta property="og:image" content="{SITE_URL}extracted_data/brand_assets/home_1.JPG">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="د. م. عبدالمجيد بن سعيد البطاطي">
  <meta property="og:site_name" content="منصة د. م. عبدالمجيد البطاطي">
  <meta property="og:locale" content="ar_SA">
  <meta property="og:locale:alternate" content="en_US">
  <meta property="profile:first_name" content="عبدالمجيد">
  <meta property="profile:last_name" content="البطاطي">

  <!-- ============================================== -->
  <!-- 4. TWITTER CARDS                               -->
  <!-- ============================================== -->
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:url" content="{SITE_URL}">
  <meta name="twitter:title" content="د. م. عبدالمجيد البطاطي | دكتوراه إدارة الأعمال ومهندس استشاري">
  <meta name="twitter:description" content="الموقع الرسمي للدكتور المهندس عبدالمجيد بن سعيد البطاطي - دكتوراه في إدارة الأعمال ومحكم معتمد واستشاري هندسي بجدة.">
  <meta name="twitter:image" content="{SITE_URL}extracted_data/brand_assets/home_1.JPG">

  <!-- ============================================== -->
  <!-- 5. SCHEMA.ORG JSON-LD (GOOGLE KNOWLEDGE GRAPH) -->
  <!-- ============================================== -->
  <script type="application/ld+json">
  {{
    "@context": "https://schema.org",
    "@graph": [
      {{
        "@type": "Person",
        "@id": "{SITE_URL}#person",
        "name": "د. م. عبدالمجيد بن سعيد بن طالب البطاطي",
        "alternateName": [
          "د. عبدالمجيد البطاطي",
          "عبدالمجيد البطاطي",
          "المهندس عبدالمجيد البطاطي",
          "Dr. Eng. Abdulmajeed Saeed Albatati",
          "Abdulmajeed Albatati"
        ],
        "jobTitle": "دكتور في إدارة الأعمال ومهندس استشاري ومحكم معتمد",
        "description": "حاصل على درجة الدكتوراه في إدارة الأعمال (PhD)، ومهندس استشاري معتمد من الهيئة السعودية للمهندسين برقم 201226، ومحكم معتمد من وزارة العدل.",
        "url": "{SITE_URL}",
        "image": "{SITE_URL}extracted_data/brand_assets/home_1.JPG",
        "telephone": "+966505626375",
        "email": "info@asalbatati.net",
        "address": {{
          "@type": "PostalAddress",
          "addressLocality": "جدة (Jeddah)",
          "addressRegion": "منطقة مكة المكرمة",
          "addressCountry": "SA"
        }},
        "hasCredential": [
          {{
            "@type": "EducationalOccupationalCredential",
            "name": "درجة الدكتوراه في إدارة الأعمال (PhD)",
            "credentialCategory": "Doctorate Degree"
          }},
          {{
            "@type": "EducationalOccupationalCredential",
            "name": "شهادة مهندس استشاري معتمد",
            "credentialCategory": "Professional License",
            "recognizedBy": {{
              "@type": "Organization",
              "name": "الهيئة السعودية للمهندسين (Saudi Council of Engineers)"
            }}
          }},
          {{
            "@type": "EducationalOccupationalCredential",
            "name": "محكم معتمد",
            "credentialCategory": "Certified Arbitrator",
            "recognizedBy": {{
              "@type": "GovernmentOrganization",
              "name": "وزارة العدل بالمملكة العربية السعودية"
            }}
          }}
        ],
        "alumnusOf": [
          {{
            "@type": "EducationalOrganization",
            "name": "أكاديمية اعمل بيزنس (دكتوراه إدارة أعمال)"
          }},
          {{
            "@type": "EducationalOrganization",
            "name": "جامعة الرياض / جامعة الملك سعود (بكالوريوس هندسة ميكانيكية)"
          }},
          {{
            "@type": "EducationalOrganization",
            "name": "University of Wales, UK (ماجستير MBA)"
          }},
          {{
            "@type": "EducationalOrganization",
            "name": "Institute of Business Administration, Delaware USA (CBA)"
          }}
        ]
      }},
      {{
        "@type": "ProfessionalService",
        "@id": "{SITE_URL}#service",
        "name": "مكتب الاستشارات الهندسية والإدارية - د. م. عبدالمجيد البطاطي",
        "url": "{SITE_URL}",
        "logo": "{SITE_URL}extracted_data/brand_assets/home_1.JPG",
        "image": "{SITE_URL}extracted_data/brand_assets/home_1.JPG",
        "telephone": "+966505626375",
        "email": "info@asalbatati.net",
        "priceRange": "$$$",
        "address": {{
          "@type": "PostalAddress",
          "streetAddress": "طريق المدينة المنورة",
          "addressLocality": "جدة",
          "addressRegion": "منطقة مكة المكرمة",
          "postalCode": "21411",
          "addressCountry": "SA"
        }},
        "geo": {{
          "@type": "GeoCoordinates",
          "latitude": 21.543333,
          "longitude": 39.172778
        }}
      }},
      {{
        "@type": "WebSite",
        "@id": "{SITE_URL}#website",
        "url": "{SITE_URL}",
        "name": "د. م. عبدالمجيد البطاطي | المنصة الرسمية",
        "inLanguage": "ar-SA"
      }},
      {{
        "@type": "ProfilePage",
        "@id": "{SITE_URL}#profilepage",
        "url": "{SITE_URL}",
        "mainEntity": {{
          "@id": "{SITE_URL}#person"
        }},
        "inLanguage": "ar"
      }}
    ]
  }}
  </script>

  <!-- Tailwind CSS -->
  <script src="https://cdn.tailwindcss.com"></script>
  
  <!-- Google Fonts: Readex Pro & Plus Jakarta Sans -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700&family=Readex+Pro:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
  
  <link rel="stylesheet" href="css/styles.css">

  <script>
    tailwind.config = {{
      theme: {{
        screens: {{
          'xs': '480px',
          'sm': '640px',
          'md': '768px',
          'lg': '1024px',
          'xl': '1280px',
          '2xl': '1536px',
        }},
        extend: {{
          fontFamily: {{
            sans: ['Readex Pro', 'sans-serif'],
          }},
          colors: {{
            brand: {{
              50: '#ecfdf5',
              100: '#d1fae5',
              500: '#10b981',
              600: '#059669',
              700: '#047857',
              800: '#065f46',
              900: '#064e3b',
            }}
          }}
        }}
      }}
    }}
  </script>
</head>
<body class="text-slate-800 antialiased p-2.5 sm:p-4 lg:p-6 selection:bg-emerald-500 selection:text-white overflow-x-hidden w-full max-w-full">

  <!-- Toast Notification Container -->
  <div id="toast-container" class="toast-container"></div>

  <div class="max-w-7xl mx-auto space-y-4 sm:space-y-6 w-full">
    
    <!-- ============================================== -->
    <!-- FLOATING ONE-LINE GLASS NAVBAR (RESPONSIVE & OVERFLOW-SAFE)    -->
    <!-- ============================================== -->
    <header class="glass-card rounded-2xl px-3 sm:px-4 lg:px-5 py-2 sm:py-2.5 shadow-sm sticky top-2 sm:top-3 z-40 flex items-center justify-between gap-2 lg:gap-3">
      
      <!-- 1. Logo / Monogram & Name (Right side) -->
      <a href="#hero" class="flex items-center gap-2 group flex-shrink-0 min-w-0">
        <div class="w-9 h-9 sm:w-10 sm:h-10 rounded-xl bg-gradient-to-tr from-emerald-600 via-teal-500 to-emerald-400 text-white flex items-center justify-center font-bold text-base sm:text-lg shadow-md group-hover:scale-105 transition flex-shrink-0">
          ع
        </div>
        <div class="flex-shrink-0 leading-tight">
          <div id="header-name" class="text-xs sm:text-sm font-bold text-slate-900 whitespace-nowrap">د. م. عبدالمجيد البطاطي</div>
          <p id="header-subtitle" class="text-[9px] sm:text-[10px] text-emerald-800 font-medium whitespace-nowrap hidden xl:block">دكتوراه إدارة أعمال | استشاري ومحكم</p>
        </div>
      </a>

      <!-- 2. Navigation Tabs (Middle): ALL 6 SECTIONS IN ONE STRICT LINE ON DESKTOP -->
      <nav id="nav-menu" class="hidden lg:flex flex-nowrap items-center gap-1 xl:gap-1.5 text-[11px] xl:text-xs font-semibold text-slate-700 justify-center flex-shrink-0" aria-label="أقسام المنصة">
        <button onclick="switchTab('about')" class="tab-btn px-2 xl:px-2.5 py-1.5 rounded-full glass-pill hover:bg-white transition whitespace-nowrap flex-shrink-0" data-tab="about">نبذة ومؤهلات</button>
        <button onclick="switchTab('books')" class="tab-btn px-2 xl:px-2.5 py-1.5 rounded-full glass-pill hover:bg-white transition whitespace-nowrap flex-shrink-0" data-tab="books">المؤلفات والأبحاث</button>
        <button onclick="switchTab('articles')" class="tab-btn px-2 xl:px-2.5 py-1.5 rounded-full glass-pill hover:bg-white transition whitespace-nowrap flex-shrink-0" data-tab="articles">المقالات</button>
        <button onclick="switchTab('subjects')" class="tab-btn px-2 xl:px-2.5 py-1.5 rounded-full glass-pill hover:bg-white transition whitespace-nowrap flex-shrink-0" data-tab="subjects">مواضيع رأي</button>
        <button onclick="switchTab('events')" class="tab-btn px-2 xl:px-2.5 py-1.5 rounded-full glass-pill hover:bg-white transition whitespace-nowrap flex-shrink-0" data-tab="events">المشاريع والألبومات</button>
        <button onclick="switchTab('contact')" class="tab-btn px-2 xl:px-2.5 py-1.5 rounded-full glass-pill hover:bg-white transition whitespace-nowrap flex-shrink-0" data-tab="contact">تواصل واستشارات</button>
      </nav>

      <!-- 3. Actions (Left side): CV PDF STRICTLY IN ONE LINE -->
      <div class="flex items-center gap-1.5 sm:gap-2 flex-shrink-0">
        <a id="btn-cv-download" href="extracted_data/cv/Abdulmajeed_Albatati_CV_Arabic.pdf" target="_blank" class="px-2.5 sm:px-3.5 py-1.5 rounded-full bg-emerald-600 hover:bg-emerald-700 text-white text-[11px] sm:text-xs font-bold shadow-md transition active:scale-95 flex items-center gap-1 sm:gap-1.5 whitespace-nowrap flex-shrink-0">
          <span class="whitespace-nowrap">السيرة الذاتية PDF</span>
          <svg class="w-3 h-3 sm:w-3.5 sm:h-3.5 rotate-180 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M19 14l-7 7m0 0l-7-7m7 7V3"></path></svg>
        </a>
        <!-- Mobile Menu Toggle Button (Visible only on mobile/tablet < lg) -->
        <button id="mobile-menu-btn" class="lg:hidden p-2 rounded-xl glass-pill text-slate-700 hover:bg-white transition flex-shrink-0 focus:outline-none" aria-label="فتح القائمة">
          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16m-7 6h7"></path></svg>
        </button>
      </div>

    </header>

    <!-- Mobile Dropdown Navigation Menu (Clean 2-Column Grid + Actions) -->
    <div id="mobile-nav-dropdown" class="hidden lg:hidden glass-dropdown rounded-2xl p-3.5 sm:p-4 shadow-xl border border-white/80 space-y-2.5 transition-all">
      <div class="grid grid-cols-2 gap-2 text-xs font-semibold text-slate-800">
        <button onclick="switchTab('about', true)" class="text-right py-2.5 px-3 rounded-xl bg-white/60 hover:bg-white border border-slate-200/50 flex items-center justify-between transition">
          <span>📜 نبذة ومؤهلات</span>
          <span class="text-slate-400 text-[10px]">←</span>
        </button>
        <button onclick="switchTab('books', true)" class="text-right py-2.5 px-3 rounded-xl bg-white/60 hover:bg-white border border-slate-200/50 flex items-center justify-between transition">
          <span>📚 المؤلفات والأبحاث</span>
          <span class="text-slate-400 text-[10px]">←</span>
        </button>
        <button onclick="switchTab('articles', true)" class="text-right py-2.5 px-3 rounded-xl bg-white/60 hover:bg-white border border-slate-200/50 flex items-center justify-between transition">
          <span>✍️ المقالات</span>
          <span class="text-slate-400 text-[10px]">←</span>
        </button>
        <button onclick="switchTab('subjects', true)" class="text-right py-2.5 px-3 rounded-xl bg-white/60 hover:bg-white border border-slate-200/50 flex items-center justify-between transition">
          <span>💡 مواضيع رأي</span>
          <span class="text-slate-400 text-[10px]">←</span>
        </button>
        <button onclick="switchTab('events', true)" class="text-right py-2.5 px-3 rounded-xl bg-white/60 hover:bg-white border border-slate-200/50 flex items-center justify-between transition">
          <span>🏗️ المشاريع الميدانية</span>
          <span class="text-slate-400 text-[10px]">←</span>
        </button>
        <button onclick="switchTab('contact', true)" class="text-right py-2.5 px-3 rounded-xl bg-white/60 hover:bg-white border border-slate-200/50 flex items-center justify-between transition">
          <span>✉️ تواصل واستشارات</span>
          <span class="text-slate-400 text-[10px]">←</span>
        </button>
      </div>
      <div class="pt-2 border-t border-slate-200/60 flex items-center justify-between gap-2">
        <a href="extracted_data/cv/Abdulmajeed_Albatati_CV_Arabic.pdf" target="_blank" class="w-full py-2 px-3 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs flex items-center justify-center gap-1.5 shadow-sm transition">
          <span>السيرة الذاتية (PDF)</span>
          <span>📄</span>
        </a>
      </div>
    </div>

    <!-- Hero Card (With Dynamic Rotating Images on Every Reload) -->
    <section id="hero" class="glass-card rounded-3xl p-5 sm:p-8 lg:p-10 shadow-sm relative overflow-hidden" itemscope itemtype="https://schema.org/Person">
      <div class="grid grid-cols-1 md:grid-cols-12 gap-6 sm:gap-8 items-center">
        
        <div class="md:col-span-8 space-y-3.5 sm:space-y-4 text-center md:text-right">
          <div class="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-emerald-100/80 border border-emerald-200 text-emerald-900 text-[11px] sm:text-xs font-semibold max-w-full">
            <span class="w-2 h-2 rounded-full bg-emerald-500 animate-pulse flex-shrink-0"></span>
            <span id="hero-tagline" class="leading-normal">{e(settings.get('hero_tagline'))}</span>
          </div>

          <!-- Primary H1 for Google Search SEO -->
          <h1 id="hero-title" itemprop="name" class="text-2xl sm:text-3xl md:text-4xl lg:text-5xl font-black text-slate-900 tracking-tight leading-snug sm:leading-tight break-words-safe">
            {e(profile.get('name', {}).get('arabic', 'د. م. عبدالمجيد بن سعيد البطاطي'))}
          </h1>

          <p id="hero-bio" itemprop="description" class="text-slate-600 text-xs sm:text-sm lg:text-base leading-relaxed max-w-2xl mx-auto md:mx-0 break-words-safe">
            {e(settings.get('hero_bio'))}
          </p>

          <!-- Credential Badges (Clarifying PhD degree) -->
          <div id="hero-badges" class="flex flex-wrap gap-1.5 sm:gap-2 justify-center md:justify-start pt-1">
            <span class="px-2.5 sm:px-3 py-1 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-900 text-[11px] sm:text-xs font-bold shadow-xs whitespace-nowrap">🎓 درجة الدكتوراه في إدارة الأعمال (PhD)</span>
            <span class="px-2.5 sm:px-3 py-1 rounded-xl bg-white/80 border border-slate-200 text-slate-700 text-[11px] sm:text-xs font-medium shadow-xs whitespace-nowrap">⚖️ محكم معتمد من وزارة العدل</span>
            <span class="px-2.5 sm:px-3 py-1 rounded-xl bg-white/80 border border-slate-200 text-slate-700 text-[11px] sm:text-xs font-medium shadow-xs whitespace-nowrap">🏗️ مهندس استشاري معتمد (#201226)</span>
          </div>

          <!-- Quick Stat Counters -->
          <div class="grid grid-cols-4 gap-1.5 sm:gap-2 pt-3 border-t border-slate-200/60 max-w-lg mx-auto md:mx-0 text-center">
            <div class="p-1">
              <div id="stat-books" class="text-xl sm:text-2xl lg:text-3xl font-black text-emerald-700">{len(books)}</div>
              <div class="text-[10px] sm:text-[11px] text-slate-500 font-medium">مؤلفاً وبحثاً</div>
            </div>
            <div class="p-1">
              <div id="stat-articles" class="text-xl sm:text-2xl lg:text-3xl font-black text-emerald-700">{len(articles) + len(subjects)}</div>
              <div class="text-[10px] sm:text-[11px] text-slate-500 font-medium">مقالة ودراسة</div>
            </div>
            <div class="p-1">
              <div id="stat-events" class="text-xl sm:text-2xl lg:text-3xl font-black text-emerald-700">{len(events)}+</div>
              <div class="text-[10px] sm:text-[11px] text-slate-500 font-medium">مشروعاً وسداً</div>
            </div>
            <div class="p-1">
              <div class="text-xl sm:text-2xl lg:text-3xl font-black text-emerald-700">+40</div>
              <div class="text-[10px] sm:text-[11px] text-slate-500 font-medium">عاماً خبرة</div>
            </div>
          </div>
        </div>

        <!-- Portrait Image Card (Rotates randomly on reload from 21 dynamic images) -->
        <div class="md:col-span-4 flex justify-center pb-3 md:pb-0">
          <div class="relative group">
            <div class="w-48 h-48 sm:w-56 sm:h-56 lg:w-60 lg:h-60 rounded-3xl p-1.5 sm:p-2 bg-gradient-to-tr from-emerald-400 via-teal-300 to-amber-300 shadow-xl rotate-1 group-hover:rotate-0 transition duration-300 relative overflow-hidden">
              <img id="hero-photo" itemprop="image" src="extracted_data/brand_assets/home_1.JPG" alt="د. عبدالمجيد البطاطي - مهندس استشاري جدة" class="w-full h-full object-cover object-top rounded-2xl shadow-inner">
              <!-- Switch Image Button -->
              <button onclick="rotateHeroPhoto()" class="absolute top-2.5 left-2.5 sm:top-3 sm:left-3 px-2 py-1 rounded-full bg-black/50 hover:bg-black/75 text-white text-[10px] backdrop-blur transition flex items-center gap-1 shadow" title="تبديل الصورة عشوائياً (21 صورة)">
                <span>🔄</span>
                <span class="text-[9px] font-bold">صورة أخرى</span>
              </button>
            </div>
            <div class="absolute -bottom-3 inset-x-2 sm:inset-x-3 bg-white/95 backdrop-blur rounded-xl py-1 px-2.5 text-center border border-slate-200/80 shadow-sm text-[10px] sm:text-[11px] font-bold text-slate-700 truncate">
              جدة • المملكة العربية السعودية
            </div>
          </div>
        </div>

      </div>
    </section>

    <!-- Dynamic Main Content Container -->
    <main id="main-content" class="space-y-4 sm:space-y-6">

      <!-- ============================================== -->
      <!-- TAB 1: ABOUT & QUALIFICATIONS                  -->
      <!-- ============================================== -->
      <section id="tab-about" class="tab-panel glass-card rounded-3xl p-5 sm:p-8 lg:p-10 shadow-sm space-y-6 sm:space-y-8" aria-labelledby="heading-about">
        <div>
          <span class="text-xs font-bold uppercase tracking-wider text-emerald-700">المسيرة المهنية والعلمية</span>
          <h2 id="heading-about" class="text-xl sm:text-2xl lg:text-3xl font-bold text-slate-900 mt-1">المؤهلات الأكاديمية والخبرات الاستشارية</h2>
        </div>

        <!-- Summary paragraph -->
        <div class="p-4 sm:p-5 rounded-2xl bg-white/80 border border-slate-200/80 leading-relaxed text-xs sm:text-sm text-slate-700 shadow-xs">
          <p id="about-summary" class="break-words-safe">
            {e(cv.get('summary'))}
          </p>
        </div>

        <!-- Qualifications Grid -->
        <div class="space-y-3">
          <h3 class="text-sm sm:text-base font-bold text-slate-900 flex items-center gap-2">
            <span>📜</span>
            <span>الشهادات والمؤهلات الأكاديمية:</span>
          </h3>
          <div id="qualifications-list" class="grid grid-cols-1 md:grid-cols-2 gap-3">
{qual_html}
          </div>
        </div>

        <!-- Career History Timeline -->
        <div class="space-y-3 pt-4 border-t border-slate-200/60">
          <h3 class="text-sm sm:text-base font-bold text-slate-900 flex items-center gap-2">
            <span>🏢</span>
            <span>المسيرة المهنية والمناصب القيادية (CV):</span>
          </h3>
          <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
{milestones_html}
          </div>
        </div>

        <!-- Memberships & Committees -->
        <div class="space-y-3 pt-4 border-t border-slate-200/60">
          <h3 class="text-sm sm:text-base font-bold text-slate-900 flex items-center gap-2">
            <span>🏛️</span>
            <span>عضويات مجالس الإدارة واللجان:</span>
          </h3>
          <div id="titles-list" class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
{titles_html}
          </div>
        </div>

        <!-- Scanned CV Sheets from asalbatati.net/pages/cv.html -->
        <div class="space-y-3 pt-4 border-t border-slate-200/60">
          <div class="flex justify-between items-center">
            <h3 class="text-sm sm:text-base font-bold text-slate-900 flex items-center gap-2">
              <span>📑</span>
              <span>أوراق السيرة الذاتية والشهادات الأصلية المصورة:</span>
            </h3>
            <span class="text-xs text-slate-500 font-mono">9 وثائق وشهادات</span>
          </div>
          <div class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-2.5 sm:gap-3">
{scans_html}
          </div>
        </div>

      </section>

      <!-- ============================================== -->
      <!-- TAB 2: BOOKS & RESEARCH PAPERS                 -->
      <!-- ============================================== -->
      <section id="tab-books" class="tab-panel glass-card rounded-3xl p-5 sm:p-8 lg:p-10 shadow-sm space-y-6 hidden" aria-labelledby="heading-books">
        <div class="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3 sm:gap-4">
          <div>
            <span class="text-xs font-bold uppercase tracking-wider text-emerald-700">الإنتاج المعرفي والمحكّم</span>
            <h2 id="heading-books" class="text-xl sm:text-2xl lg:text-3xl font-bold text-slate-900 mt-1">الكتب والأبحاث العلمية</h2>
          </div>
          <div class="relative w-full sm:w-64">
            <input type="text" id="books-search" placeholder="بحث في الأبحاث والكتب..." class="w-full px-4 py-2 rounded-xl glass-pill text-xs focus:outline-none focus:ring-2 focus:ring-emerald-500 border border-white">
          </div>
        </div>

        <p class="text-xs sm:text-sm text-slate-500 leading-relaxed">
          تشمل دراسات متخصصة في حوكمة الشركات العائلية، السلوك المؤسسي، التوطين، وربط استراتيجية المنظمة بثقافة العمل، متاحة للتحميل المباشر بصيغة PDF.
        </p>

        <div id="books-grid" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 sm:gap-6">
{books_html}
        </div>
      </section>

      <!-- ============================================== -->
      <!-- TAB 3: ARTICLES                                -->
      <!-- ============================================== -->
      <section id="tab-articles" class="tab-panel glass-card rounded-3xl p-5 sm:p-8 lg:p-10 shadow-sm space-y-6 hidden" aria-labelledby="heading-articles">
        <div class="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3 sm:gap-4">
          <div>
            <span class="text-xs font-bold uppercase tracking-wider text-emerald-700">طروحات فكرية وتنموية</span>
            <h2 id="heading-articles" class="text-xl sm:text-2xl lg:text-3xl font-bold text-slate-900 mt-1">المقالات والدراسات المنشورة</h2>
          </div>
          <div class="relative w-full sm:w-64">
            <input type="text" id="articles-search" placeholder="بحث في المقالات..." class="w-full px-4 py-2 rounded-xl glass-pill text-xs focus:outline-none focus:ring-2 focus:ring-emerald-500 border border-white">
          </div>
        </div>

        <p class="text-xs sm:text-sm text-slate-500 leading-relaxed">
          مقالات ودراسات رأي نشرت في الصحف الرسمية بالمملكة (مثل جريدة البلاد) تناقش التعليم، القوة الشرائية، والمنفعة العامة.
        </p>

        <div id="articles-grid" class="grid grid-cols-1 md:grid-cols-2 gap-4 sm:gap-6">
{articles_html}
        </div>
      </section>

      <!-- ============================================== -->
      <!-- TAB 4: SUBJECTS                                -->
      <!-- ============================================== -->
      <section id="tab-subjects" class="tab-panel glass-card rounded-3xl p-5 sm:p-8 lg:p-10 shadow-sm space-y-6 hidden" aria-labelledby="heading-subjects">
        <div>
          <span class="text-xs font-bold uppercase tracking-wider text-emerald-700">قضايا مجتمعية ورأي عام</span>
          <h2 id="heading-subjects" class="text-xl sm:text-2xl lg:text-3xl font-bold text-slate-900 mt-1">رؤى ومواضيع في الشأن العام</h2>
        </div>

        <p class="text-xs sm:text-sm text-slate-500 leading-relaxed">
          قضايا ونقاشات تركز على حماية المستهلك، جودة الخدمات، وحقوق العمالة بما يعزز جودة الحياة والمسؤولية المجتمعية.
        </p>

        <div id="subjects-grid" class="grid grid-cols-1 md:grid-cols-2 gap-4 sm:gap-6">
{subjects_html}
        </div>
      </section>

      <!-- ============================================== -->
      <!-- TAB 5: EVENTS & GALLERIES                      -->
      <!-- ============================================== -->
      <section id="tab-events" class="tab-panel glass-card rounded-3xl p-5 sm:p-8 lg:p-10 shadow-sm space-y-6 hidden" aria-labelledby="heading-events">
        <div>
          <span class="text-xs font-bold uppercase tracking-wider text-emerald-700">مشاريع وطنية وميدانية</span>
          <h2 id="heading-events" class="text-xl sm:text-2xl lg:text-3xl font-bold text-slate-900 mt-1">ألبومات المشاريع الميدانية وحماية السيول</h2>
        </div>

        <p class="text-xs sm:text-sm text-slate-500 leading-relaxed">
          توثيق ميداني مصور لأعمال حماية محافظة جدة من أخطار السيول وتطوير السدود وقنوات التصريف بالتنسيق مع أمانة محافظة جدة ووزارة الشؤون البلدية والقروية.
        </p>

        <div id="events-grid" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 sm:gap-6">
{events_html}
        </div>
      </section>

      <!-- ============================================== -->
      <!-- TAB 6: CONTACT & CONSULTATION                  -->
      <!-- ============================================== -->
      <section id="tab-contact" class="tab-panel glass-card rounded-3xl p-5 sm:p-8 lg:p-10 shadow-sm space-y-6 sm:space-y-8 hidden" aria-labelledby="heading-contact">
        <div>
          <span class="text-xs font-bold uppercase tracking-wider text-emerald-700">قنوات التواصل المباشر</span>
          <h2 id="heading-contact" class="text-xl sm:text-2xl lg:text-3xl font-bold text-slate-900 mt-1">طلب استشارة أو جلسة تحكيم</h2>
          <p class="text-xs sm:text-sm text-slate-500 mt-1 leading-relaxed">
            نسعد بتواصلكم لطلب استشارات الحوكمة المؤسسية، التحكيم الهندسي والتجاري، ودراسات المشاريع الكبرى.
          </p>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-12 gap-6 sm:gap-8">
          
          <div class="md:col-span-5 space-y-3.5 sm:space-y-4">
            
            <a id="contact-phone-link" href="{e(tel_url)}" class="card-interactive p-4 rounded-2xl bg-white/70 border border-slate-200/70 flex items-center gap-3.5 block shadow-xs">
              <div class="w-10 h-10 rounded-xl bg-emerald-100 text-emerald-800 flex items-center justify-center text-lg font-bold flex-shrink-0">📞</div>
              <div class="min-w-0">
                <span class="text-[11px] text-slate-400 font-medium block">الهاتف المباشر</span>
                <h5 id="contact-phone" class="text-sm font-bold text-slate-900 font-mono truncate" dir="ltr">{e(settings.get('phone', '0505626375'))}</h5>
              </div>
            </a>

            <a id="contact-email-link" href="mailto:{e(settings.get('contact_email', 'info@asalbatati.net'))}" class="card-interactive p-4 rounded-2xl bg-white/70 border border-slate-200/70 flex items-center gap-3.5 block shadow-xs">
              <div class="w-10 h-10 rounded-xl bg-teal-100 text-teal-800 flex items-center justify-center text-lg font-bold flex-shrink-0">✉️</div>
              <div class="min-w-0">
                <span class="text-[11px] text-slate-400 font-medium block">البريد الإلكتروني</span>
                <h5 id="contact-email" class="text-sm font-bold text-slate-900 font-mono truncate">{e(settings.get('contact_email', 'info@asalbatati.net'))}</h5>
              </div>
            </a>

            <div class="p-4 rounded-2xl bg-white/70 border border-slate-200/70 flex items-center gap-3.5 shadow-xs">
              <div class="w-10 h-10 rounded-xl bg-amber-100 text-amber-800 flex items-center justify-center text-lg font-bold flex-shrink-0">📍</div>
              <div class="min-w-0">
                <span class="text-[11px] text-slate-400 font-medium block">المقر والمكتب الاستشاري</span>
                <h5 id="contact-address" class="text-xs font-bold text-slate-800 leading-snug break-words-safe">{e(settings.get('address', 'المملكة العربية السعودية - منطقة مكة المكرمة - جدة'))}</h5>
              </div>
            </div>

            <div class="p-4 rounded-2xl bg-gradient-to-tr from-emerald-50 to-teal-50 border border-emerald-200/70 space-y-1.5 shadow-xs">
              <span class="text-[10px] uppercase font-bold text-emerald-800 block">الاعتماد الرسمي</span>
              <p class="text-xs font-bold text-emerald-950">الهيئة السعودية للمهندسين - ترخيص استشاري #201226</p>
              <p class="text-[11px] text-emerald-800">محكم معتمد مسجل لدى وزارة العدل بالمملكة العربية السعودية</p>
            </div>

          </div>

          <div class="md:col-span-7 flex flex-col justify-center space-y-4">
            <div class="p-5 sm:p-6 rounded-2xl bg-white/80 border border-slate-200/80 shadow-xs space-y-4">
              <div class="space-y-1">
                <h3 class="text-sm sm:text-base font-bold text-slate-900 flex items-center gap-2">
                  <span class="w-2.5 h-2.5 rounded-full bg-emerald-500"></span>
                  <span>بدء التواصل المباشر</span>
                </h3>
                <p class="text-xs text-slate-500 leading-relaxed">
                  نسعد باستقبال طلبات الاستشارات وجلسات التحكيم مباشرة عبر أي من القنوات التالية:
                </p>
              </div>
              <div class="pt-1 flex flex-col sm:flex-row gap-3">
                <a id="contact-action-email" href="{e(mailto_url)}" class="flex-1 py-3.5 px-4 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs sm:text-sm transition shadow-sm active:scale-95 flex items-center justify-center gap-2 whitespace-nowrap">
                  <span>✉️</span>
                  <span>البريد الإلكتروني</span>
                </a>
                <a id="contact-action-whatsapp" href="{e(wa_url)}" target="_blank" rel="noopener" class="flex-1 py-3.5 px-4 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs sm:text-sm transition shadow-sm active:scale-95 flex items-center justify-center gap-2 whitespace-nowrap">
                  <span>💬</span>
                  <span>واتساب (WhatsApp)</span>
                </a>
                <a id="contact-action-call" href="{e(tel_url)}" class="flex-1 py-3.5 px-4 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs sm:text-sm transition shadow-sm active:scale-95 flex items-center justify-center gap-2 whitespace-nowrap">
                  <span>📞</span>
                  <span>اتصال هاتفي</span>
                </a>
              </div>
            </div>
          </div>

        </div>
      </section>

    </main>

    <!-- Footer -->
    <footer class="pt-6 sm:pt-8 pb-10 sm:pb-12 border-t border-slate-200/60 text-center text-xs text-slate-500 space-y-3">
      <div class="flex flex-wrap justify-center items-center gap-3 sm:gap-4 text-xs font-semibold text-slate-600">
        <button onclick="switchTab('about', true)" class="hover:text-emerald-700 whitespace-nowrap">نبذة ومؤهلات</button>
        <span>•</span>
        <button onclick="switchTab('books', true)" class="hover:text-emerald-700 whitespace-nowrap">الأبحاث والكتب</button>
        <span>•</span>
        <button onclick="switchTab('articles', true)" class="hover:text-emerald-700 whitespace-nowrap">المقالات</button>
        <span>•</span>
        <button onclick="switchTab('subjects', true)" class="hover:text-emerald-700 whitespace-nowrap">قضايا رأي</button>
        <span>•</span>
        <button onclick="switchTab('events', true)" class="hover:text-emerald-700 whitespace-nowrap">المشاريع الميدانية</button>
        <span>•</span>
        <button onclick="switchTab('contact', true)" class="hover:text-emerald-700 whitespace-nowrap">تواصل</button>
      </div>
      <p class="leading-relaxed px-4">
        جميع الحقوق محفوظة © 2026 د. م. عبدالمجيد بن سعيد بن طالب البطاطي. دكتوراه في إدارة الأعمال • مهندس استشاري معتمد (ترخيص 201226) • محكم معتمد • جدة، المملكة العربية السعودية.
      </p>
    </footer>

  </div>

  <!-- Reader Modal for Articles and Subjects -->
  <div id="reader-modal" class="fixed inset-0 z-50 bg-slate-900/60 backdrop-blur-sm flex items-center justify-center p-3 sm:p-4 hidden">
    <div class="glass-card bg-white/95 max-w-2xl w-full max-h-[85vh] rounded-3xl p-5 sm:p-8 shadow-2xl overflow-y-auto space-y-5 border border-white">
      
      <div class="flex items-start justify-between gap-4 border-b border-slate-200 pb-4">
        <div class="min-w-0">
          <span id="modal-date" class="text-xs text-slate-400 font-mono block"></span>
          <h3 id="modal-title" class="text-lg sm:text-2xl font-bold text-slate-900 mt-1 break-words-safe leading-snug"></h3>
          <h4 id="modal-subtitle" class="text-xs font-semibold text-emerald-700 mt-1 hidden break-words-safe"></h4>
        </div>
        <button onclick="closeReaderModal()" class="w-8 h-8 rounded-full bg-slate-100 hover:bg-slate-200 flex items-center justify-center text-slate-600 font-bold text-sm transition flex-shrink-0" aria-label="إغلاق">
          ✕
        </button>
      </div>

      <div id="modal-image-wrapper" class="h-56 sm:h-72 rounded-2xl overflow-hidden bg-slate-900/5 hidden shadow-inner border border-slate-100 p-1">
        <img id="modal-image" src="" alt="" class="w-full h-full object-contain">
      </div>

      <div id="modal-content" class="text-xs sm:text-sm text-slate-700 leading-loose whitespace-pre-line font-normal break-words-safe">
      </div>

      <div class="pt-5 border-t border-slate-200 flex justify-between items-center text-xs text-slate-500">
        <span>بقلم: د. م. عبدالمجيد البطاطي</span>
        <button onclick="closeReaderModal()" class="px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-800 font-semibold transition">
          إغلاق النافذة
        </button>
      </div>

    </div>
  </div>

  <!-- Front-end Logic -->
  <script src="js/app.js"></script>

</body>
</html>'''

    return html_content


def main():
    with open(DB_PATH, 'r', encoding='utf-8') as f:
        db = json.load(f)

    # Output directories to wipe and recreate
    articles_dir = REPO_ROOT / 'articles'
    opinions_dir = REPO_ROOT / 'opinions'
    books_dir = REPO_ROOT / 'books'

    for d in [articles_dir, opinions_dir, books_dir]:
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True, exist_ok=True)

    # 1. index.html (homepage)
    homepage_html = generate_homepage_html(db)
    with open(REPO_ROOT / 'index.html', 'w', encoding='utf-8') as f:
        f.write(homepage_html)

    # 2. 404.html
    not_found_html = render_not_found_html()
    with open(REPO_ROOT / '404.html', 'w', encoding='utf-8') as f:
        f.write(not_found_html)

    # 3. Item pages
    for art in db.get('articles', []):
        target_dir = articles_dir / str(art['id'])
        target_dir.mkdir(parents=True, exist_ok=True)
        content = render_item_page(SECTION_CONFIG['articles'], art, db)
        with open(target_dir / 'index.html', 'w', encoding='utf-8') as f:
            f.write(content)

    for subj in db.get('subjects', []):
        target_dir = opinions_dir / str(subj['id'])
        target_dir.mkdir(parents=True, exist_ok=True)
        content = render_item_page(SECTION_CONFIG['opinions'], subj, db)
        with open(target_dir / 'index.html', 'w', encoding='utf-8') as f:
            f.write(content)

    for book in db.get('books', []):
        target_dir = books_dir / str(book['id'])
        target_dir.mkdir(parents=True, exist_ok=True)
        content = render_item_page(SECTION_CONFIG['books'], book, db)
        with open(target_dir / 'index.html', 'w', encoding='utf-8') as f:
            f.write(content)

    # 3b. Section index pages (so /articles/, /opinions/, /books/ return 200)
    for section, target_dir in (('articles', articles_dir), ('opinions', opinions_dir), ('books', books_dir)):
        content = render_section_index_page(SECTION_CONFIG[section], db.get(SECTION_CONFIG[section]['collection'], []), db)
        with open(target_dir / 'index.html', 'w', encoding='utf-8') as f:
            f.write(content)

    # 4. sitemap.xml
    sitemap_xml = generate_sitemap_xml(db)
    with open(REPO_ROOT / 'sitemap.xml', 'w', encoding='utf-8') as f:
        f.write(sitemap_xml)

    # 5. llms.txt & llms-full.txt
    llms_txt = generate_llms_txt(db)
    with open(REPO_ROOT / 'llms.txt', 'w', encoding='utf-8') as f:
        f.write(llms_txt)

    llms_full_txt = generate_llms_full_txt(db)
    with open(REPO_ROOT / 'llms-full.txt', 'w', encoding='utf-8') as f:
        f.write(llms_full_txt)

    print("Static build completed successfully.")


if __name__ == '__main__':
    main()

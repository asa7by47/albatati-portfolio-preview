const SITE_ORIGIN = 'https://www.asalbatati.com';
const FALLBACK_IMAGE = `${SITE_ORIGIN}/extracted_data/brand_assets/home_1.JPG`;

const SECTION_CONFIG = {
  articles: {
    collection: 'articles',
    type: 'article',
    name: 'المقالات',
    anchor: '#articles',
    badge: 'مقالة رأي',
    schemaType: 'Article'
  },
  opinions: {
    collection: 'subjects',
    type: 'opinion',
    name: 'مواضيع رأي',
    anchor: '#subjects',
    badge: 'موضوع رأي',
    schemaType: 'Article'
  },
  books: {
    collection: 'books',
    type: 'book',
    name: 'الأبحاث والكتب',
    anchor: '#books',
    badge: 'بحث / كتاب',
    schemaType: 'CreativeWork'
  }
};

function escapeHtml(str) {
  if (str == null) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function escapeXml(str) {
  if (str == null) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&apos;');
}

function toCleanPath(p) {
  if (!p) return '';
  if (p.startsWith('http://') || p.startsWith('https://')) return encodeURI(p);
  const clean = p.startsWith('/') ? p : '/' + p;
  return encodeURI(clean);
}

function toAbsoluteUrl(p, fallback = '') {
  const target = p || fallback;
  if (!target) return '';
  if (target.startsWith('http://') || target.startsWith('https://')) return encodeURI(target);
  const clean = target.startsWith('/') ? target : '/' + target;
  return `${SITE_ORIGIN}${encodeURI(clean)}`;
}

function parseDateToIso(dateStr) {
  if (!dateStr || typeof dateStr !== 'string') return null;
  const match = dateStr.trim().match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})$/);
  if (!match) return null;
  const day = match[1].padStart(2, '0');
  const month = match[2].padStart(2, '0');
  const year = match[3];
  return `${year}-${month}-${day}`;
}

function collapseWhitespace(str) {
  return (str || '').replace(/\s+/g, ' ').trim();
}

function getMetaDescription(text, fallback = '') {
  const raw = text || fallback;
  const collapsed = collapseWhitespace(raw);
  if (!collapsed) return '';
  if (collapsed.length <= 155) return collapsed;
  const cut = collapsed.slice(0, 155);
  const lastSpace = cut.lastIndexOf(' ');
  return (lastSpace !== -1 ? cut.slice(0, lastSpace) : cut) + '...';
}

function renderLayout({ title, headExtra = '', body = '' }) {
  return `<!DOCTYPE html>
<html lang="ar" dir="rtl" class="scroll-smooth">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>${escapeHtml(title)}</title>
  ${headExtra}
  <!-- Tailwind CSS -->
  <script src="https://cdn.tailwindcss.com"></script>
  
  <!-- Google Fonts: Readex Pro & Plus Jakarta Sans -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700&family=Readex+Pro:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
  
  <link rel="stylesheet" href="/css/styles.css">

  <script>
    tailwind.config = {
      theme: {
        screens: {
          'xs': '480px',
          'sm': '640px',
          'md': '768px',
          'lg': '1024px',
          'xl': '1280px',
          '2xl': '1536px',
        },
        extend: {
          fontFamily: {
            sans: ['Readex Pro', 'sans-serif'],
          },
          colors: {
            brand: {
              50: '#ecfdf5',
              100: '#d1fae5',
              500: '#10b981',
              600: '#059669',
              700: '#047857',
              800: '#065f46',
              900: '#064e3b',
            }
          }
        }
      }
    };
  </script>
</head>
<body class="text-slate-800 antialiased p-2.5 sm:p-4 lg:p-6 bg-slate-50 min-h-screen selection:bg-emerald-500 selection:text-white overflow-x-hidden w-full max-w-full flex flex-col justify-between">

  <div class="max-w-4xl mx-auto space-y-4 sm:space-y-6 w-full flex-1">
    <!-- Top Navigation Bar -->
    <header class="bg-white/80 backdrop-blur border border-slate-200/80 rounded-2xl p-3 sm:p-4 shadow-xs flex items-center justify-between gap-3">
      <a href="${SITE_ORIGIN}/" class="flex items-center gap-2.5 text-slate-900 hover:text-emerald-700 transition">
        <img src="/extracted_data/brand_assets/home_1.JPG" alt="د. م. عبدالمجيد البطاطي" class="w-8 h-8 rounded-full object-cover border border-emerald-500">
        <span class="font-bold text-xs sm:text-sm">د. م. عبدالمجيد البطاطي</span>
      </a>
      <a href="${SITE_ORIGIN}/" class="text-xs font-semibold text-emerald-800 bg-emerald-50 hover:bg-emerald-100 px-3 py-1.5 rounded-xl transition flex items-center gap-1.5">
        <span>الصفحة الرئيسية</span>
        <span>←</span>
      </a>
    </header>

    ${body}

    <!-- Footer -->
    <footer class="py-6 text-center text-xs text-slate-400 border-t border-slate-200">
      جميع الحقوق محفوظة © د. م. عبدالمجيد البطاطي - <a href="${SITE_ORIGIN}/" class="hover:underline text-slate-500">الموقع الرسمي</a>
    </footer>
  </div>

</body>
</html>`;
}

function renderNotFoundHtml() {
  const headExtra = '<meta name="robots" content="noindex, follow">';
  const body = `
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
        <a href="${SITE_ORIGIN}/" class="inline-flex items-center gap-2 py-3 px-6 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs sm:text-sm transition shadow-sm active:scale-95">
          <span>العودة إلى الصفحة الرئيسية</span>
          <span>←</span>
        </a>
      </div>
    </div>
  </main>`;

  return renderLayout({ title: 'الصفحة غير موجودة (404) | د. م. عبدالمجيد البطاطي', headExtra, body });
}

function renderItemPage(config, item, db) {
  const cleanTitle = collapseWhitespace(item.title);
  const pageTitle = `${cleanTitle} | د. م. عبدالمجيد البطاطي`;
  const canonicalUrl = `${SITE_ORIGIN}/${config.collection === 'subjects' ? 'opinions' : config.collection}/${item.id}`;
  const sectionUrl = `${SITE_ORIGIN}/${config.anchor}`;

  const rawText = item.content || item.description || '';
  const fallbackBio = db.settings?.hero_bio || 'الموقع الرسمي للدكتور المهندس عبدالمجيد بن سعيد البطاطي';
  const metaDescription = getMetaDescription(rawText, cleanTitle + ' - ' + fallbackBio);

  const rawImage = item.image || item.cover_image || '';
  const itemImageUrl = toAbsoluteUrl(rawImage, FALLBACK_IMAGE);
  const cleanImageSrc = rawImage ? toCleanPath(rawImage) : '';

  const authorName = db.profile?.name?.honorific_ar || 'د. م. عبدالمجيد البطاطي';
  const authorHeading = db.profile?.name?.arabic
    ? `د. م. ${db.profile.name.arabic}`
    : (db.profile?.name?.honorific_ar || 'د. م. عبدالمجيد البطاطي');
  const authorBadge = db.settings?.hero_tagline || '';
  const authorBio = db.settings?.hero_bio || '';

  // JSON-LD
  const itemNode = {
    '@type': config.schemaType,
    '@id': canonicalUrl,
    headline: cleanTitle,
    name: cleanTitle,
    description: metaDescription,
    url: canonicalUrl,
    image: itemImageUrl,
    inLanguage: 'ar',
    author: {
      '@id': `${SITE_ORIGIN}/#person`,
      name: authorName
    },
    mainEntityOfPage: canonicalUrl
  };

  const isoDate = parseDateToIso(item.date);
  if (isoDate) {
    itemNode.datePublished = isoDate;
  }

  if (config.type === 'book' && item.pdf_file) {
    itemNode.associatedMedia = {
      '@type': 'MediaObject',
      contentUrl: toAbsoluteUrl(item.pdf_file),
      encodingFormat: 'application/pdf'
    };
  }

  const breadcrumbNode = {
    '@type': 'BreadcrumbList',
    itemListElement: [
      {
        '@type': 'ListItem',
        position: 1,
        name: 'الرئيسية',
        item: `${SITE_ORIGIN}/`
      },
      {
        '@type': 'ListItem',
        position: 2,
        name: config.name,
        item: sectionUrl
      },
      {
        '@type': 'ListItem',
        position: 3,
        name: cleanTitle,
        item: canonicalUrl
      }
    ]
  };

  const jsonLdGraph = {
    '@context': 'https://schema.org',
    '@graph': [itemNode, breadcrumbNode]
  };
  const jsonLdString = JSON.stringify(jsonLdGraph).replace(/</g, '\\u003c');

  const headExtra = `
  <meta name="title" content="${escapeHtml(pageTitle)}">
  <meta name="description" content="${escapeHtml(metaDescription)}">
  <meta name="author" content="${escapeHtml(authorName)}">
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
  <link rel="canonical" href="${escapeHtml(canonicalUrl)}">

  <!-- Open Graph / Social -->
  <meta property="og:type" content="article">
  <meta property="og:url" content="${escapeHtml(canonicalUrl)}">
  <meta property="og:title" content="${escapeHtml(pageTitle)}">
  <meta property="og:description" content="${escapeHtml(metaDescription)}">
  <meta property="og:image" content="${escapeHtml(itemImageUrl)}">
  <meta property="og:site_name" content="منصة د. م. عبدالمجيد البطاطي">
  <meta property="og:locale" content="ar_SA">

  <!-- Twitter Cards -->
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:url" content="${escapeHtml(canonicalUrl)}">
  <meta name="twitter:title" content="${escapeHtml(pageTitle)}">
  <meta name="twitter:description" content="${escapeHtml(metaDescription)}">
  <meta name="twitter:image" content="${escapeHtml(itemImageUrl)}">

  <!-- JSON-LD -->
  <script type="application/ld+json">
  ${jsonLdString}
  </script>`;

  // Subtitle
  const subtitleHtml = item.subtitle
    ? `<h2 class="text-sm sm:text-base font-semibold text-emerald-700 leading-snug break-words-safe">${escapeHtml(item.subtitle)}</h2>`
    : '';

  // Featured Media
  let mediaHtml = '';
  if (cleanImageSrc) {
    if (config.type === 'book') {
      mediaHtml = `
      <div class="h-64 sm:h-80 rounded-2xl overflow-hidden bg-slate-50 flex items-center justify-center p-3 border border-slate-100 shadow-inner">
        <img src="${escapeHtml(cleanImageSrc)}" alt="${escapeHtml(cleanTitle)}" class="max-h-full object-contain" onerror="this.parentElement.style.display='none'">
      </div>`;
    } else {
      mediaHtml = `
      <div class="max-h-96 rounded-2xl overflow-hidden bg-slate-100 border border-slate-100 shadow-inner">
        <img src="${escapeHtml(cleanImageSrc)}" alt="${escapeHtml(cleanTitle)}" class="w-full h-full object-cover" onerror="this.parentElement.style.display='none'">
      </div>`;
    }
  }

  // Book PDF Link
  let bookPdfHtml = '';
  if (config.type === 'book' && item.pdf_file) {
    const pdfUrl = toCleanPath(item.pdf_file);
    bookPdfHtml = `
    <div class="pt-2">
      <a href="${escapeHtml(pdfUrl)}" target="_blank" download class="inline-flex items-center gap-2 py-3 px-6 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs sm:text-sm transition shadow-sm active:scale-95 whitespace-nowrap">
        <span>تحميل البحث (PDF)</span>
        <svg class="w-4 h-4 rotate-180 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M19 14l-7 7m0 0l-7-7m7 7V3"></path></svg>
      </a>
    </div>`;
  }

  // Other items from the same section
  const collection = db[config.collection] || [];
  const otherItems = collection.filter(it => it.id !== item.id);
  const routePrefix = config.collection === 'subjects' ? 'opinions' : config.collection;
  let moreItemsHtml = '';
  if (otherItems.length > 0) {
    const itemsList = otherItems.map(other => {
      const otherTitle = collapseWhitespace(other.title);
      const otherHref = `/${routePrefix}/${other.id}`;
      return `
      <a href="${escapeHtml(otherHref)}" class="p-3.5 sm:p-4 rounded-xl bg-white/70 border border-slate-200/80 hover:border-emerald-500 hover:bg-white transition shadow-xs flex flex-col justify-between space-y-2 group">
        <div class="space-y-1">
          <div class="flex items-center justify-between text-[11px] text-slate-500 font-mono">
            <span>📅 ${escapeHtml(other.date || '')}</span>
            <span class="text-emerald-700 font-semibold group-hover:underline">عرض</span>
          </div>
          <h4 class="text-xs sm:text-sm font-bold text-slate-900 group-hover:text-emerald-800 transition leading-snug line-clamp-2 break-words-safe">
            ${escapeHtml(otherTitle)}
          </h4>
        </div>
      </a>`;
    }).join('\n');

    moreItemsHtml = `
    <section class="mt-8 pt-6 border-t border-slate-200/80 space-y-4">
      <div class="flex items-center justify-between">
        <h3 class="text-base sm:text-lg font-bold text-slate-900 flex items-center gap-2">
          <span class="w-2 h-2 rounded-full bg-emerald-500"></span>
          <span>المزيد من قسم ${escapeHtml(config.name)}</span>
        </h3>
        <a href="${escapeHtml(sectionUrl)}" class="text-xs font-semibold text-emerald-700 hover:text-emerald-800 transition">
          عرض الكل ←
        </a>
      </div>
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 sm:gap-4">
        ${itemsList}
      </div>
    </section>`;
  }

  const body = `
    <!-- Breadcrumb -->
    <nav aria-label="مسار التصفح" class="flex items-center gap-2 text-xs text-slate-500 flex-wrap px-1">
      <a href="${SITE_ORIGIN}/" class="hover:text-emerald-700 transition">الرئيسية</a>
      <span class="text-slate-400">›</span>
      <a href="${escapeHtml(sectionUrl)}" class="hover:text-emerald-700 transition">${escapeHtml(config.name)}</a>
      <span class="text-slate-400">›</span>
      <span class="text-slate-800 font-medium truncate max-w-[200px] sm:max-w-md">${escapeHtml(cleanTitle)}</span>
    </nav>

    <!-- Main Content Card -->
    <article class="bg-white/90 border border-slate-200/80 rounded-2xl p-5 sm:p-8 shadow-sm space-y-6">
      <header class="space-y-3">
        <div class="flex items-center justify-between text-xs text-slate-500 font-mono">
          <span>📅 ${escapeHtml(item.date || '')}</span>
          <span class="text-emerald-700 bg-emerald-50 px-2.5 py-0.5 rounded text-[11px] font-semibold whitespace-nowrap">${escapeHtml(config.badge)}</span>
        </div>
        <h1 class="text-xl sm:text-2xl md:text-3xl font-extrabold text-slate-900 leading-snug break-words-safe">${escapeHtml(cleanTitle)}</h1>
        ${subtitleHtml}
      </header>

      ${mediaHtml}
      ${bookPdfHtml}

      <div class="text-xs sm:text-sm md:text-base text-slate-700 leading-loose whitespace-pre-line font-normal break-words-safe pt-4 border-t border-slate-100">
${escapeHtml(rawText)}
      </div>

      <!-- Author Box -->
      <section class="mt-8 pt-6 border-t border-slate-200/80">
        <div class="p-4 sm:p-5 rounded-2xl bg-slate-50 border border-slate-200/80 flex flex-col sm:flex-row items-center sm:items-start gap-4">
          <img src="/extracted_data/brand_assets/home_1.JPG" alt="${escapeHtml(authorHeading)}" class="w-16 h-16 sm:w-20 sm:h-20 rounded-full object-cover border-2 border-emerald-500 shadow-xs flex-shrink-0">
          <div class="space-y-1.5 text-center sm:text-right flex-1">
            <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-1">
              <h3 class="text-sm sm:text-base font-bold text-slate-900">${escapeHtml(authorHeading)}</h3>
              ${authorBadge ? `<span class="text-[11px] text-emerald-800 bg-emerald-100/70 px-2 py-0.5 rounded-md font-semibold self-center sm:self-auto">${escapeHtml(authorBadge)}</span>` : ''}
            </div>
            ${authorBio ? `<p class="text-xs text-slate-600 leading-relaxed">${escapeHtml(authorBio)}</p>` : ''}
            <div class="pt-1">
              <a href="${SITE_ORIGIN}/#about" class="text-xs font-bold text-emerald-700 hover:text-emerald-800 transition inline-flex items-center gap-1">
                <span>نبذة كاملة عن الكاتب والسيرة الذاتية</span>
                <span>←</span>
              </a>
            </div>
          </div>
        </div>
      </section>

      ${moreItemsHtml}

    </article>`;

  return renderLayout({ title: pageTitle, headExtra, body });
}

function generateSitemapXml(db) {
  const urls = [`${SITE_ORIGIN}/`];
  (db.articles || []).forEach(a => {
    urls.push(`${SITE_ORIGIN}/articles/${a.id}`);
  });
  (db.subjects || []).forEach(s => {
    urls.push(`${SITE_ORIGIN}/opinions/${s.id}`);
  });
  (db.books || []).forEach(b => {
    urls.push(`${SITE_ORIGIN}/books/${b.id}`);
  });

  const urlElements = urls
    .map(u => `  <url>\n    <loc>${escapeXml(u)}</loc>\n  </url>`)
    .join('\n');

  return `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${urlElements}
</urlset>`;
}

function buildLlmsHeader(db) {
  const engName = db.profile?.name?.english || 'Abdulmajeed Saeed Albatati';
  const summaryAr = db.cv?.summary ? db.cv.summary.trim() : '';
  const engSentence = `Official portfolio and publications of Dr. Eng. ${engName}, PhD in Business Administration, consultant engineer (Saudi Council of Engineers #201226), and certified arbitrator accredited by the Saudi Ministry of Justice based in Jeddah, Saudi Arabia.`;
  const summaryBlock = summaryAr ? `> ${summaryAr} ${engSentence}` : `> ${engSentence}`;

  const lines = [
    '# د. م. عبدالمجيد البطاطي (Dr. Eng. Abdulmajeed Albatati)',
    '',
    summaryBlock,
    '',
    '## معلومات أساسية (Key Facts)'
  ];

  if (Array.isArray(db.profile?.titles)) {
    db.profile.titles.forEach(t => {
      const trimmed = (t || '').trim();
      if (trimmed) lines.push(`- ${trimmed}`);
    });
  }

  if (Array.isArray(db.profile?.academic_qualifications)) {
    db.profile.academic_qualifications.forEach(q => {
      const degree = (q?.degree || '').trim();
      const inst = (q?.institution || '').trim();
      if (degree && inst) {
        lines.push(`- ${degree} — ${inst}`);
      } else if (degree) {
        lines.push(`- ${degree}`);
      }
    });
  }

  if (db.settings?.address) {
    const addr = db.settings.address.trim();
    if (addr) lines.push(`- ${addr}`);
  }

  return lines;
}

function buildLlmsTail(db) {
  const lines = ['', '## السيرة الذاتية (Curriculum Vitae)'];
  const pdfAr = toAbsoluteUrl(db.cv?.pdf_ar, '/extracted_data/cv/Abdulmajeed_Albatati_CV_Arabic.pdf');
  const pdfEn = toAbsoluteUrl(db.cv?.pdf_en, '/extracted_data/cv/Abdulmajeed_Albatati_CV_English.pdf');

  lines.push(`- [السيرة الذاتية المهنية (عربي)](${pdfAr}): السيرة الذاتية الشاملة باللغة العربية بصيغة PDF`);
  lines.push(`- [Professional Curriculum Vitae (English)](${pdfEn}): Full professional curriculum vitae in English (PDF)`);

  lines.push('', '## التواصل (Contact)', `- الموقع الرسمي: ${SITE_ORIGIN}/`);

  if (db.settings?.contact_email) {
    lines.push(`- البريد الإلكتروني: ${db.settings.contact_email.trim()}`);
  }

  const countryCode = (db.profile?.country_code || '').trim();
  const rawPhone = (db.settings?.phone || '').trim().replace(/^0+/, '');
  const phone = (countryCode && rawPhone) ? `${countryCode}${rawPhone}` : (rawPhone || countryCode);
  if (phone) {
    lines.push(`- الهاتف: ${phone}`);
  }

  return lines;
}

function generateLlmsTxt(db) {
  const lines = [...buildLlmsHeader(db)];

  lines.push('', '## المقالات (Articles)');
  (db.articles || []).forEach(a => {
    const title = collapseWhitespace(a.title);
    const url = `${SITE_ORIGIN}/articles/${a.id}`;
    const summary = getMetaDescription(a.content, title);
    lines.push(`- [${title}](${url}): ${summary}`);
  });

  lines.push('', '## مواضيع رأي (Opinion Topics)');
  (db.subjects || []).forEach(s => {
    const title = collapseWhitespace(s.title);
    const url = `${SITE_ORIGIN}/opinions/${s.id}`;
    const summary = getMetaDescription(s.content, title);
    lines.push(`- [${title}](${url}): ${summary}`);
  });

  lines.push('', '## الأبحاث والكتب (Research & Books)');
  (db.books || []).forEach(b => {
    const title = collapseWhitespace(b.title);
    const url = `${SITE_ORIGIN}/books/${b.id}`;
    const summary = getMetaDescription(b.description, 'بحث علمي منشور للمؤلف بصيغة PDF.');
    lines.push(`- [${title}](${url}): ${summary}`);
  });

  lines.push(...buildLlmsTail(db));
  return lines.join('\n') + '\n';
}

function generateLlmsFullTxt(db) {
  const lines = [...buildLlmsHeader(db)];

  lines.push('', '## المقالات (Articles)');
  (db.articles || []).forEach(a => {
    const title = collapseWhitespace(a.title);
    const url = `${SITE_ORIGIN}/articles/${a.id}`;
    lines.push('', `### [${title}](${url})`, `- الرابط: ${url}`, `- تاريخ النشر: ${a.date || ''}`, '');
    lines.push(a.content ? a.content.trim() : 'لا يوجد نص للمقال.');
  });

  lines.push('', '## مواضيع رأي (Opinion Topics)');
  (db.subjects || []).forEach(s => {
    const title = collapseWhitespace(s.title);
    const url = `${SITE_ORIGIN}/opinions/${s.id}`;
    lines.push('', `### [${title}](${url})`, `- الرابط: ${url}`, `- تاريخ النشر: ${s.date || ''}`);
    if (s.subtitle) {
      lines.push(`- الموضوع الفرعي: ${s.subtitle}`);
    }
    lines.push('', s.content ? s.content.trim() : 'لا يوجد نص للموضوع.');
  });

  lines.push('', '## الأبحاث والكتب (Research & Books)');
  (db.books || []).forEach(b => {
    const title = collapseWhitespace(b.title);
    const url = `${SITE_ORIGIN}/books/${b.id}`;
    const pdfUrl = b.pdf_file ? toAbsoluteUrl(b.pdf_file) : '';
    lines.push('', `### [${title}](${url})`, `- الرابط: ${url}`, `- تاريخ النشر: ${b.date || ''}`);
    if (pdfUrl) {
      lines.push(`- رابط التحميل (PDF): ${pdfUrl}`);
    }
    lines.push('', b.description ? b.description.trim() : 'بحث علمي منشور للمؤلف بصيغة PDF.');
  });

  lines.push(...buildLlmsTail(db));
  return lines.join('\n') + '\n';
}

function registerSeoRoutes(app, { readDB }) {
  Object.entries(SECTION_CONFIG).forEach(([routePrefix, config]) => {
    app.get(`/${routePrefix}/:id`, (req, res) => {
      const rawId = req.params.id;
      if (!/^\d+$/.test(rawId)) {
        return res.status(404).send(renderNotFoundHtml());
      }
      const id = parseInt(rawId, 10);
      const db = readDB();
      if (!db || !Array.isArray(db[config.collection])) {
        return res.status(500).send('تعذر قراءة قاعدة البيانات');
      }
      const item = db[config.collection].find(it => it.id === id);
      if (!item) {
        return res.status(404).send(renderNotFoundHtml());
      }
      res.send(renderItemPage(config, item, db));
    });
  });

  app.get('/sitemap.xml', (req, res) => {
    const db = readDB();
    if (!db) {
      return res.status(500).send('تعذر قراءة قاعدة البيانات');
    }
    res.set('Content-Type', 'application/xml; charset=utf-8');
    res.send(generateSitemapXml(db));
  });

  app.get('/llms.txt', (req, res) => {
    const db = readDB();
    if (!db) {
      return res.status(500).send('تعذر قراءة قاعدة البيانات');
    }
    res.set('Content-Type', 'text/plain; charset=utf-8');
    res.send(generateLlmsTxt(db));
  });

  app.get('/llms-full.txt', (req, res) => {
    const db = readDB();
    if (!db) {
      return res.status(500).send('تعذر قراءة قاعدة البيانات');
    }
    res.set('Content-Type', 'text/plain; charset=utf-8');
    res.send(generateLlmsFullTxt(db));
  });
}

registerSeoRoutes.registerSeoRoutes = registerSeoRoutes;
registerSeoRoutes.renderNotFoundHtml = renderNotFoundHtml;

module.exports = registerSeoRoutes;

<!DOCTYPE html>
<html lang="{{BCP47}}" dir="ltr" data-locale="{{LOCALE_CODE}}" data-static-lang="{{BCP47}}">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{TITLE_TAG}}</title>
    <meta name="description" content="{{META_DESCRIPTION}}">
    <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
    <meta name="theme-color" content="#010103">
    <link rel="canonical" href="{{CANONICAL}}">
    <link rel="sitemap" type="application/xml" title="Sitemap" href="/sitemap.xml">
{{HREFLANG_LINKS}}
    <meta property="og:type" content="article">
    <meta property="og:site_name" content="SunMin">
    <meta property="og:locale" content="{{OG_LOCALE}}">
{{OG_LOCALE_ALTERNATES}}
    <meta property="og:title" content="{{H1}}">
    <meta property="og:description" content="{{META_DESCRIPTION}}">
    <meta property="og:url" content="{{CANONICAL}}">
    <meta property="og:image" content="https://sunmin.com/og-image.png">
    <meta property="og:image:width" content="1200">
    <meta property="og:image:height" content="630">
    <meta property="article:published_time" content="{{DATE_PUBLISHED}}">
    <meta property="article:modified_time" content="{{DATE_MODIFIED}}">
    <meta property="article:author" content="https://sunmin.com/">
    <meta property="article:section" content="{{TOPIC}}">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{{H1}}">
    <meta name="twitter:description" content="{{META_DESCRIPTION}}">
    <meta name="twitter:image" content="https://sunmin.com/og-image.png">
    <link rel="icon" type="image/png" href="/favicon.png">
    <link rel="apple-touch-icon" href="/apple-touch-icon.png">
    <link rel="manifest" href="/site.webmanifest">
    <link rel="stylesheet" href="/fonts/fonts.css">
    <link rel="stylesheet" href="/js/i18n/i18n.css">
    <link rel="stylesheet" href="/articles/assets/articles.css">
    <script type="application/ld+json">{{JSON_LD}}</script>
    <script src="/js/i18n/translations.js" defer></script>
    <script src="/js/i18n/i18n.js" defer></script>
</head>
<body>

    <div class="progress-bar" aria-hidden="true"></div>

    <header class="site-header">
        <div class="site-header-inner">
            <a href="{{HOME_HREF}}" class="brand" aria-label="SunMin">SUNM<span class="i-letter">i</span>N</a>
            <div class="nav-actions">
                <a href="{{LIST_HREF}}" class="nav-link">{{ALL_ARTICLES}}</a>
                <div class="lang-switcher" id="langSwitcher" data-scope="article" data-slug="{{SLUG}}" data-lang="{{LOCALE_CODE}}">
                    <button type="button" class="lang-trigger" aria-haspopup="true" aria-expanded="false" aria-controls="langMenu" aria-label="{{LANG_LABEL}}">
                        <svg class="lang-globe" viewBox="0 0 24 24" fill="none" aria-hidden="true">
                            <circle cx="12" cy="12" r="9" stroke="currentColor" stroke-width="1.5"/>
                            <path d="M3 12h18M12 3c2.5 2.4 3.8 5.6 3.8 9s-1.3 6.6-3.8 9c-2.5-2.4-3.8-5.6-3.8-9S9.5 5.4 12 3z" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
                        </svg>
                        <span class="lang-trigger-code">{{SHORT_LABEL}}</span>
                        <svg class="lang-chevron" viewBox="0 0 24 24" fill="none" aria-hidden="true">
                            <path d="M6 9l6 6 6-6" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
                        </svg>
                    </button>
                    <nav class="lang-menu" id="langMenu" aria-label="{{LANG_LABEL}}">{{LANG_MENU_LINKS}}</nav>
                </div>
            </div>
        </div>
    </header>

    <main class="article-shell">
        <nav class="breadcrumb" aria-label="Breadcrumb">
            <ol>
                <li><a href="{{HOME_HREF}}">{{BREADCRUMB_HOME}}</a></li>
                <li><a href="{{LIST_HREF}}">{{BREADCRUMB_ARTICLES}}</a></li>
                <li aria-current="page">{{H1}}</li>
            </ol>
        </nav>

        <article class="post-article">
            <header class="article-head">
                <span class="eyebrow">{{EYEBROW}}</span>
                <h1>{{H1}}</h1>
                <p class="article-deck">{{DECK}}</p>
                <div class="article-meta">
                    <span>{{AUTHOR_LABEL}} · {{AUTHOR_NAME}}</span><span class="dot" aria-hidden="true">·</span>
                    <span><time datetime="{{DATE_PUBLISHED}}">{{DATE_LABEL}}</time></span><span class="dot" aria-hidden="true">·</span>
                    <span>{{READ_LABEL}}</span><span class="dot" aria-hidden="true">·</span>
                    <span>{{TOPIC}}</span>
                </div>
            </header>

            <div class="article-body">
{{BODY_HTML}}

                {{REFERENCES_HTML}}

                <div class="article-footnote">
                    <p>{{SOURCE_NOTE}}</p>
                </div>
            </div>
        </article>

        <nav class="article-nav" aria-label="{{ALL_ARTICLES}}">
            {{ARTICLE_NAV_PREV}}
            {{ARTICLE_NAV_NEXT}}
        </nav>
    </main>

    <footer class="site-footer">
        <div>
            <span>© 2026 SunMin</span>
            <span class="footer-sep"> · </span>
            <a href="{{LIST_HREF}}">{{ALL_ARTICLES}}</a>
            <span class="footer-sep"> · </span>
            <a href="{{HOME_HREF}}">{{BACK_HOME}}</a>
        </div>
        <nav class="footer-lang-inline" aria-label="{{LANG_LABEL}}">
{{FOOTER_LANG_LINKS}}
        </nav>
    </footer>

    <script src="/js/i18n/language-switcher.js" defer></script>
    <script src="/articles/assets/articles.js" defer></script>
    <script src="/js/analytics.js" defer></script>
</body>
</html>

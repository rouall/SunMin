<!DOCTYPE html>
<html lang="{{BCP47}}" dir="{{DIR}}" data-locale="{{LOCALE_CODE}}" data-static-lang="{{BCP47}}">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{TITLE}}</title>
    <meta name="description" content="{{META_DESCRIPTION}}">
    <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
    <meta name="theme-color" content="#010103">
    <meta name="msvalidate.01" content="55BCD55F4D157B184354ECE608D6F1D4">
    <meta name="baidu-site-verification" content="codeva-dRydR3y3hC">
    <link rel="canonical" href="{{CANONICAL}}">
    <link rel="sitemap" type="application/xml" title="Sitemap" href="/sitemap.xml">
{{HREFLANG_LINKS}}
    <meta property="og:type" content="website">
    <meta property="og:site_name" content="SunMin">
    <meta property="og:locale" content="{{OG_LOCALE}}">
{{OG_LOCALE_ALTERNATES}}
    <meta property="og:title" content="{{TITLE}}">
    <meta property="og:description" content="{{META_DESCRIPTION}}">
    <meta property="og:url" content="{{CANONICAL}}">
    <meta property="og:image" content="https://sunmin.com/og-image.png">
    <meta property="og:image:width" content="1200">
    <meta property="og:image:height" content="630">
    <meta property="og:image:alt" content="SunMin">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{{TITLE}}">
    <meta name="twitter:description" content="{{META_DESCRIPTION}}">
    <meta name="twitter:image" content="https://sunmin.com/og-image.png">
    <link rel="icon" type="image/png" href="/favicon.png">
    <link rel="apple-touch-icon" href="/apple-touch-icon.png">
    <link rel="manifest" href="/site.webmanifest">
    <link rel="preload" href="/fonts/space-grotesk/SpaceGrotesk-Light.woff2" as="font" type="font/woff2" crossorigin>
    <link rel="stylesheet" href="/fonts/fonts.css">
    <link rel="stylesheet" href="/css/home.css">
    <link rel="stylesheet" href="/css/home-content.css">
    <link rel="stylesheet" href="/js/i18n/i18n.css">
    <script type="application/ld+json">{{JSON_LD}}</script>
    <script src="/js/i18n/translations.js" defer></script>
    <script src="/js/i18n/i18n.js" defer></script>
{{ROOT_REDIRECT_SCRIPT}}
</head>
<body>

    <div id="canvas-container" aria-hidden="true"></div>
    <div id="floating-dots" aria-hidden="true"></div>

    <!-- 登录弹窗 -->
    <div id="loginModal" class="modal-overlay" role="dialog" aria-modal="true" aria-labelledby="loginModalTitle">
        <div class="modal-container">
            <div class="modal-header">
                <h2 class="modal-title" id="loginModalTitle" data-i18n="modal.title">{{MODAL_TITLE}}</h2>
                <button type="button" class="modal-close" data-action="close-login" aria-label="{{CLOSE_LABEL}}">&times;</button>
            </div>

            <div class="modal-content">
                <div class="login-tabs">
                    <button type="button" class="tab-btn active" data-tab="login" data-i18n="modal.tab.login">{{MODAL_TAB_LOGIN}}</button>
                    <button type="button" class="tab-btn" data-tab="register" data-i18n="modal.tab.register">{{MODAL_TAB_REGISTER}}</button>
                </div>

                <div id="loginForm" class="form-container active">
                    <form data-form="login">
                        <div class="input-group">
                            <label for="loginUsername" data-i18n="form.username">{{FORM_USERNAME}}</label>
                            <input type="text" id="loginUsername" name="username" autocomplete="username" required>
                            <span class="input-error" id="usernameError"></span>
                        </div>
                        <div class="input-group">
                            <label for="loginPassword" data-i18n="form.password">{{FORM_PASSWORD}}</label>
                            <input type="password" id="loginPassword" name="password" autocomplete="current-password" required>
                        </div>
                        <button type="submit" class="submit-btn" data-i18n="form.loginSubmit">{{FORM_LOGIN_SUBMIT}}</button>
                    </form>
                </div>

                <div id="registerForm" class="form-container">
                    <form data-form="register">
                        <div class="input-group">
                            <label for="regUsername" data-i18n="form.username">{{FORM_USERNAME}}</label>
                            <input type="text" id="regUsername" name="username" autocomplete="username" required>
                            <span class="input-error" id="regUsernameError"></span>
                        </div>
                        <div class="input-group">
                            <label for="regEmail" data-i18n="form.email">{{FORM_EMAIL}}</label>
                            <input type="email" id="regEmail" name="email" autocomplete="email" inputmode="email" required>
                        </div>
                        <div class="input-group">
                            <label for="regPassword" data-i18n="form.password">{{FORM_PASSWORD}}</label>
                            <input type="password" id="regPassword" name="password" autocomplete="new-password" required>
                        </div>
                        <div class="input-group">
                            <label for="regReason" data-i18n="form.reason">{{FORM_REASON}}</label>
                            <textarea id="regReason" name="reason" placeholder="{{FORM_REASON_PH}}" data-i18n-placeholder="form.reasonPlaceholder" required></textarea>
                        </div>
                        <button type="submit" class="submit-btn" data-i18n="form.registerSubmit">{{FORM_REGISTER_SUBMIT}}</button>
                        <p class="register-note" data-i18n="form.registerNote">{{FORM_REGISTER_NOTE}}</p>
                    </form>
                </div>
            </div>
        </div>
    </div>

    <!-- 自定义提示弹窗 -->
    <div id="customAlert" class="alert-overlay" role="alertdialog" aria-modal="true" aria-labelledby="alertTitle" aria-describedby="alertMessage">
        <div class="alert-container">
            <div class="alert-icon" id="alertIcon" aria-hidden="true">
                <span id="alertIconSymbol">!</span>
            </div>
            <div class="alert-content">
                <h3 class="alert-title" id="alertTitle" data-i18n="alert.defaultTitle">{{ALERT_TITLE}}</h3>
                <p class="alert-message" id="alertMessage" data-i18n="alert.defaultMessage">{{ALERT_MESSAGE}}</p>
            </div>
            <button type="button" class="alert-close" data-action="close-alert" data-i18n="alert.ok">{{ALERT_OK}}</button>
        </div>
    </div>

    <div class="overlay" id="top">
        <nav aria-label="{{NAV_LABEL}}">
            <a href="{{HOME_HREF}}" class="brand" aria-label="SunMin">SUNM<span class="i-letter">i</span>N</a>
            <div class="nav-actions">
                <a class="nav-link" href="{{NAV_ARTICLES_HREF}}">{{NAV_ARTICLES}}</a>
                <div class="lang-switcher" id="langSwitcher" data-scope="home" data-lang="{{LOCALE_CODE}}">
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
                <button type="button" class="login-btn" data-action="open-login">{{NAV_LOGIN}}</button>
            </div>
        </nav>

        <div class="hero-main">
            <div class="subtitle-group">
                <span class="subtitle-item">{{HERO_TAG_AI}}</span>
                <span class="subtitle-separator" aria-hidden="true">•</span>
                <span class="subtitle-item">{{HERO_TAG_ROBOTICS}}</span>
                <span class="subtitle-separator" aria-hidden="true">•</span>
                <span class="subtitle-item">{{HERO_TAG_ENERGY}}</span>
            </div>

            <h1 class="main-title">{{HERO_TITLE}}</h1>

            <div class="description-text">
                <p>{{HERO_DESC}}</p>
            </div>
        </div>

        <div class="footer-terminal" data-nosnippet>
            <div class="stat-box">
                <span class="stat-label">{{NEURAL_SYNC}}</span>
                <div class="stat-value" id="neuralSync">0.0012<small style="font-size: 10px;">ms</small></div>
            </div>
            <div class="stat-box">
                <span class="stat-label">{{ENERGY_YIELD}}</span>
                <div class="stat-value" id="energyYield">94.8<small style="font-size: 10px;">GW/s</small></div>
            </div>
            <div class="stat-box" style="flex-grow: 1; text-align: end;">
                <span class="stat-label">{{ACTIVE_NODES}}</span>
                <div class="stat-value" id="activeNodes">156,847</div>
            </div>
        </div>
    </div>

    <div class="home-content">
        {{ABOUT_HTML}}

        {{TOPICS_HTML}}

        {{NOTES_HTML}}

        {{FAQ_HTML}}
    </div>

    <footer class="site-bottom-footer">
        <div class="footer-inner">
            <div class="footer-brand-col">
                <strong>SUNMIN</strong> · © 2026 SunMin<br>
                <a href="{{NAV_ARTICLES_HREF}}" style="color: inherit;">{{NAV_ARTICLES}}</a> · <a href="https://github.com/rouall/SunMin" target="_blank" rel="noopener noreferrer" style="color: inherit;">GitHub</a>
            </div>
            <nav class="footer-lang-nav" aria-label="{{LANG_LABEL}}">
{{FOOTER_LANG_LINKS}}
            </nav>
        </div>
    </footer>

    <!-- OpenElse 底部入口条 -->
    <a href="https://openelse.com/" target="_blank" rel="noopener noreferrer" class="openelse-bar" aria-label="{{OPENELSE_ARIA}}">
        <span class="openelse-content">
            <span class="openelse-label">{{OPENELSE_LABEL}}</span>
            <span class="openelse-divider"></span>
            <span class="openelse-brand">OpenElse</span>
            <span class="openelse-arrow" aria-hidden="true">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M5 12h14M13 5l7 7-7 7" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
            </span>
        </span>
    </a>

    <script src="/vendor/three.min.js" defer></script>
    <script src="/js/i18n/language-switcher.js" defer></script>
    <script src="/js/home/home.js" defer></script>
    <script src="/js/analytics.js" defer></script>
</body>
</html>

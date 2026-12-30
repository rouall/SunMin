/**
 * SunMin · Engineering Notes
 * 文章正文按语言分块存放（zh / en / ko），站点语言不在其中时回退英文。
 */
(function () {
    'use strict';

    var CONTENT_LANGUAGES = ['zh', 'en', 'ko'];
    var FALLBACK_LANGUAGE = 'en';

    function siteLanguage() {
        return window.I18n ? window.I18n.getLang() : 'zh';
    }

    function contentLanguage() {
        var lang = siteLanguage();
        return CONTENT_LANGUAGES.indexOf(lang) === -1 ? FALLBACK_LANGUAGE : lang;
    }

    function syncContent() {
        var lang = contentLanguage();
        var blocks = document.querySelectorAll('[data-lang-block]');

        for (var i = 0; i < blocks.length; i++) {
            blocks[i].hidden = blocks[i].getAttribute('data-lang-block') !== lang;
        }

        var active = document.querySelector('[data-lang-block="' + lang + '"]');
        if (!active) return;

        var title = active.getAttribute('data-title');
        if (title) document.title = title;

        var description = active.getAttribute('data-description');
        var metaDescription = document.querySelector('meta[name="description"]');
        if (description && metaDescription) metaDescription.setAttribute('content', description);

        var notice = document.querySelector('[data-article-notice]');
        if (notice) notice.hidden = lang === siteLanguage();
    }

    function initProgress() {
        var bar = document.querySelector('.progress-bar');
        if (!bar) return;

        var ticking = false;

        function render() {
            ticking = false;
            var root = document.documentElement;
            var scrollable = root.scrollHeight - window.innerHeight;
            var ratio = scrollable > 0 ? root.scrollTop / scrollable : 0;
            bar.style.transform = 'scaleX(' + Math.min(1, Math.max(0, ratio)) + ')';
        }

        function request() {
            if (ticking) return;
            ticking = true;
            window.requestAnimationFrame(render);
        }

        window.addEventListener('scroll', request, { passive: true });
        window.addEventListener('resize', request);
        render();
    }

    function init() {
        syncContent();
        initProgress();
        document.addEventListener('i18n:changed', syncContent);
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init, { once: true });
    } else {
        init();
    }
})();

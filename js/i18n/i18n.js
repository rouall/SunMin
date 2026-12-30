/**
 * SunMin i18n 运行时
 * - 静态多语言页面（<html data-static-lang="...">）：语言由当前 URL 决定，正文不做运行时改写
 * - 旧式单页（无 data-static-lang）：保持原有 localStorage / 浏览器语言回退逻辑，保证向后兼容
 */
(function (global) {
    'use strict';

    var data = global.SunMinI18nData;
    if (!data) {
        console.error('[i18n] 缺少 translations.js，无法初始化多语言');
        return;
    }

    var RTL_LANGUAGES = ['ar', 'he', 'fa', 'ur'];
    var order = data.order;
    var translations = data.translations;
    var localeMap = {};
    data.languages.forEach(function (item) {
        localeMap[item.code] = item.locale;
    });

    function isStaticPage() {
        return !!document.documentElement.getAttribute('data-static-lang');
    }

    function staticLanguage() {
        var raw = document.documentElement.getAttribute('data-locale');
        if (raw && order.indexOf(raw) !== -1) return raw;
        var base = (document.documentElement.getAttribute('data-static-lang') || '').toLowerCase().split('-')[0];
        return order.indexOf(base) !== -1 ? base : data.defaultLanguage;
    }

    var currentLanguage = isStaticPage() ? staticLanguage() : data.defaultLanguage;
    var listeners = [];

    function readStoredLanguage() {
        try {
            return global.localStorage.getItem(data.storageKey);
        } catch (error) {
            return null;
        }
    }

    function persistLanguage(language) {
        try {
            global.localStorage.setItem(data.storageKey, language);
        } catch (error) {
            /* 隐私模式或存储被禁用时静默降级 */
        }
    }

    /** 将 "zh-CN" / "pt_BR" 等规范化为受支持的语言代码 */
    function normalize(raw) {
        if (!raw || typeof raw !== 'string') return null;
        var base = raw.toLowerCase().replace(/_/g, '-').split('-')[0];
        return order.indexOf(base) !== -1 ? base : null;
    }

    function detectLanguage() {
        var stored = normalize(readStoredLanguage());
        if (stored) return stored;

        var candidates = [];
        if (global.navigator) {
            if (Array.isArray(global.navigator.languages)) {
                candidates = candidates.concat(global.navigator.languages);
            }
            if (global.navigator.language) candidates.push(global.navigator.language);
            if (global.navigator.userLanguage) candidates.push(global.navigator.userLanguage);
        }

        for (var i = 0; i < candidates.length; i++) {
            var matched = normalize(candidates[i]);
            if (matched) return matched;
        }
        return data.defaultLanguage;
    }

    function directionOf(language) {
        return RTL_LANGUAGES.indexOf(language) !== -1 ? 'rtl' : 'ltr';
    }

    function lookup(language, key) {
        var dict = translations[language];
        if (dict && Object.prototype.hasOwnProperty.call(dict, key)) {
            return dict[key];
        }
        var fallback = translations[data.fallbackLanguage];
        if (fallback && Object.prototype.hasOwnProperty.call(fallback, key)) {
            return fallback[key];
        }
        return key;
    }

    function interpolate(value, vars) {
        if (!vars) return value;
        return value.replace(/\{(\w+)\}/g, function (match, name) {
            return Object.prototype.hasOwnProperty.call(vars, name) ? String(vars[name]) : match;
        });
    }

    function t(key, vars) {
        return interpolate(lookup(currentLanguage, key), vars);
    }

    function notify() {
        for (var i = 0; i < listeners.length; i++) {
            try {
                listeners[i](currentLanguage);
            } catch (error) {
                console.error('[i18n] 监听器执行失败', error);
            }
        }
        if (typeof global.CustomEvent === 'function' && document.dispatchEvent) {
            document.dispatchEvent(new global.CustomEvent('i18n:changed', {
                detail: { language: currentLanguage }
            }));
        }
    }

    /** 静态页面只同步交互控件文案与 <html lang/dir>，不改写正文和标题 */
    function apply() {
        var root = document.documentElement;
        var staticMode = isStaticPage();

        root.lang = staticMode ? root.getAttribute('data-static-lang') : (currentLanguage === 'zh' ? 'zh-CN' : currentLanguage);
        root.dir = directionOf(currentLanguage);
        root.setAttribute('data-lang', currentLanguage);

        if (!staticMode) {
            document.title = t('meta.title');
        }

        document.querySelectorAll('[data-i18n]').forEach(function (element) {
            var key = element.getAttribute('data-i18n');
            if (key) element.textContent = t(key);
        });

        document.querySelectorAll('[data-i18n-placeholder]').forEach(function (element) {
            element.setAttribute('placeholder', t(element.getAttribute('data-i18n-placeholder')));
        });

        document.querySelectorAll('[data-i18n-aria-label]').forEach(function (element) {
            element.setAttribute('aria-label', t(element.getAttribute('data-i18n-aria-label')));
        });

        notify();
    }

    function setLanguage(language, options) {
        var next = normalize(language);
        if (!next) return currentLanguage;

        currentLanguage = next;
        if (!options || options.persist !== false) {
            persistLanguage(next);
        }
        apply();
        return currentLanguage;
    }

    function remember(language) {
        var next = normalize(language);
        if (next) persistLanguage(next);
    }

    function getLanguage() {
        return currentLanguage;
    }

    function getLocale() {
        return localeMap[currentLanguage] || data.defaultLanguage;
    }

    function formatNumber(value) {
        var number = Number(value);
        if (!isFinite(number)) return String(value);
        try {
            return number.toLocaleString(getLocale());
        } catch (error) {
            return number.toLocaleString();
        }
    }

    function onChange(listener) {
        if (typeof listener !== 'function') return function () {};
        listeners.push(listener);
        return function () {
            listeners = listeners.filter(function (item) {
                return item !== listener;
            });
        };
    }

    function boot() {
        if (!isStaticPage()) {
            currentLanguage = detectLanguage();
        } else {
            currentLanguage = staticLanguage();
        }
        apply();
    }

    // defer 执行时 DOM 已就绪（readyState 为 interactive），立即初始化不依赖第三方脚本完成加载
    boot();

    global.I18n = {
        t: t,
        setLang: setLanguage,
        getLang: getLanguage,
        getLocale: getLocale,
        remember: remember,
        normalize: normalize,
        direction: function () {
            return directionOf(currentLanguage);
        },
        number: formatNumber,
        apply: apply,
        onChange: onChange,
        languages: data.languages
    };
})(typeof window !== 'undefined' ? window : this);

/**
 * SunMin i18n 语言切换器
 * - 语言选项使用真实的 <a href> 链接：无 JS 可点、搜索引擎可跟随，并写入 localStorage 记忆选择
 * - 支持鼠标、点击外部关闭、ESC、方向键、Home / End
 */
(function (global) {
    'use strict';

    var I18n = global.I18n;
    if (!I18n) {
        console.error('[i18n] 缺少 i18n.js，语言切换器无法初始化');
        return;
    }

    function fallbackHomeUrl(code) {
        return code === 'zh' ? '/' : '/' + code + '/';
    }

    function init() {
        var root = document.getElementById('langSwitcher');
        if (!root) return;

        var trigger = root.querySelector('.lang-trigger');
        var codeLabel = root.querySelector('.lang-trigger-code');
        var menu = root.querySelector('.lang-menu');
        if (!trigger || !codeLabel || !menu) return;

        var currentLang = root.getAttribute('data-lang') || I18n.getLang();

        // 兜底：若 HTML 未预渲染链接则补齐（正常由构建脚本静态输出）
        if (!menu.querySelector('.lang-option')) {
            I18n.languages.forEach(function (language) {
                var link = document.createElement('a');
                link.className = 'lang-option';
                link.href = fallbackHomeUrl(language.code);
                link.setAttribute('data-lang', language.code);
                link.setAttribute('data-short', language.shortLabel);
                link.setAttribute('hreflang', language.locale);
                link.setAttribute('lang', language.code);
                link.setAttribute('dir', 'auto');
                link.innerHTML = '<span class="lang-name"></span><span class="lang-check" aria-hidden="true">✓</span>';
                link.querySelector('.lang-name').textContent = language.nativeName;
                menu.appendChild(link);
            });
        }

        var options = Array.prototype.slice.call(menu.querySelectorAll('.lang-option'));
        var isOpen = false;

        function syncState() {
            var activeOption = null;
            options.forEach(function (option) {
                var isActive = option.getAttribute('data-lang') === currentLang;
                option.classList.toggle('active', isActive);
                if (isActive) {
                    option.setAttribute('aria-current', 'true');
                    activeOption = option;
                } else {
                    option.removeAttribute('aria-current');
                }
            });

            if (activeOption) {
                codeLabel.textContent = activeOption.getAttribute('data-short') || currentLang.toUpperCase();
            }
            var label = I18n.t('lang.label');
            trigger.setAttribute('aria-label', label);
            menu.setAttribute('aria-label', label);
        }

        options.forEach(function (option) {
            option.addEventListener('click', function () {
                var targetLang = option.getAttribute('data-lang');
                I18n.remember(targetLang);
                // 让浏览器原生跳转 href，支持中键/新标签页/爬虫跟随
            });
        });

        // 底部静态语言链接同样记忆用户选择
        document.querySelectorAll('.footer-lang-nav a[data-lang], .footer-lang-inline a[data-lang]').forEach(function (link) {
            link.addEventListener('click', function () {
                I18n.remember(link.getAttribute('data-lang'));
            });
        });

        function setOpen(open) {
            isOpen = open;
            root.classList.toggle('open', open);
            trigger.setAttribute('aria-expanded', open ? 'true' : 'false');
        }

        function focusOption(index) {
            var option = options[index];
            if (option) option.focus();
        }

        function getActiveIndex() {
            var idx = options.findIndex(function (option) {
                return option.getAttribute('data-lang') === currentLang;
            });
            return idx < 0 ? 0 : idx;
        }

        function openMenu(focusNow) {
            setOpen(true);
            if (focusNow !== false) focusOption(getActiveIndex());
        }

        function closeMenu(returnFocus) {
            if (!isOpen) return;
            setOpen(false);
            if (returnFocus) trigger.focus();
        }

        trigger.addEventListener('click', function (event) {
            event.stopPropagation();
            if (isOpen) {
                closeMenu(false);
            } else {
                openMenu(false);
            }
        });

        trigger.addEventListener('keydown', function (event) {
            if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
                event.preventDefault();
                openMenu(true);
            }
        });

        menu.addEventListener('keydown', function (event) {
            var index = options.indexOf(document.activeElement);

            if (event.key === 'ArrowDown') {
                event.preventDefault();
                focusOption(index < 0 ? 0 : (index + 1) % options.length);
            } else if (event.key === 'ArrowUp') {
                event.preventDefault();
                focusOption(index <= 0 ? options.length - 1 : index - 1);
            } else if (event.key === 'Home') {
                event.preventDefault();
                focusOption(0);
            } else if (event.key === 'End') {
                event.preventDefault();
                focusOption(options.length - 1);
            } else if (event.key === 'Escape') {
                event.preventDefault();
                closeMenu(true);
            } else if (event.key === 'Tab') {
                closeMenu(false);
            }
        });

        document.addEventListener('click', function (event) {
            if (isOpen && !root.contains(event.target)) {
                closeMenu(false);
            }
        });

        document.addEventListener('keydown', function (event) {
            if (event.key === 'Escape' && isOpen) {
                closeMenu(true);
            }
        });

        syncState();
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init, { once: true });
    } else {
        init();
    }
})(typeof window !== 'undefined' ? window : this);

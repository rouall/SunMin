/**
 * 根路径（/）首次访问语言分流：
 * - 已有手动选择（localStorage.sunmin.lang）：尊重其选择
 * - 首次访问：按浏览器语言跳转到对应静态语言页；中文或不支持的语言留在 /（中文默认与 x-default）
 * 只在根路径 index.html 引入，避免循环跳转；所有语言均提供真实静态链接可访问。
 */
(function () {
    'use strict';

    var order = ['zh', 'en', 'es', 'de', 'ar', 'ru', 'ko', 'pt', 'fr', 'ja'];

    function normalize(raw) {
        if (!raw || typeof raw !== 'string') return null;
        var base = raw.toLowerCase().replace(/_/g, '-').split('-')[0];
        return order.indexOf(base) !== -1 ? base : null;
    }

    function targetFor(code) {
        return code === 'zh' ? '/' : '/' + code + '/';
    }

    function run() {
        if (location.pathname !== '/' && location.pathname !== '') return;

        var stored = null;
        try {
            stored = normalize(localStorage.getItem('sunmin.lang'));
        } catch (error) {
            stored = null;
        }

        if (stored) {
            if (stored !== 'zh') location.replace(targetFor(stored));
            return;
        }

        var candidates = [];
        if (Array.isArray(navigator.languages)) candidates = candidates.concat(navigator.languages);
        if (navigator.language) candidates.push(navigator.language);

        for (var i = 0; i < candidates.length; i++) {
            var code = normalize(candidates[i]);
            if (code) {
                if (code !== 'zh') location.replace(targetFor(code));
                return;
            }
        }
        // 无匹配语言时默认中文，停留在 /
    }

    run();
})();

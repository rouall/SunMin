/**
 * 第三方统计脚本：仅在生产域名、页面 load 之后注入
 * - 避免 googletagmanager.com 在部分网络下阻塞 DOMContentLoaded
 * - 本地开发与预览环境不污染线上统计数据
 */
(function () {
    'use strict';

    var isProduction = location.hostname === 'sunmin.com' || location.hostname === 'www.sunmin.com';
    if (!isProduction) return;

    function loadScript(src) {
        var script = document.createElement('script');
        script.src = src;
        script.async = true;
        document.head.appendChild(script);
    }

    function start() {
        window.dataLayer = window.dataLayer || [];
        window.gtag = window.gtag || function () { window.dataLayer.push(arguments); };
        window.gtag('js', new Date());
        window.gtag('config', 'G-LM55GNHFPN');
        loadScript('https://www.googletagmanager.com/gtag/js?id=G-LM55GNHFPN');

        window._hmt = window._hmt || [];
        loadScript('https://hm.baidu.com/hm.js?3b13eecfc5fd067eb570cbf7c5c4f978');
    }

    if (document.readyState === 'complete') {
        start();
    } else {
        window.addEventListener('load', start, { once: true });
    }
})();

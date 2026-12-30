/**
 * SunMin · Engineering Notes
 * 阅读进度条（文章与目录页均为纯静态单语言页面）
 */
(function () {
    'use strict';

    function initProgress() {
        var bar = document.querySelector('.progress-bar');
        if (!bar) return;

        var ticking = false;

        function render() {
            ticking = false;
            var docEl = document.documentElement;
            var top = window.pageYOffset || docEl.scrollTop || 0;
            var scrollable = Math.max(docEl.scrollHeight, document.body.scrollHeight) - window.innerHeight;
            var ratio = scrollable > 0 ? top / scrollable : 0;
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

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initProgress, { once: true });
    } else {
        initProgress();
    }
})();

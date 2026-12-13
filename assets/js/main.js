/* QCL 前端交互：主题切换与导航菜单。无依赖；存储被浏览器禁用时各功能照常工作，只是主题不再记忆。 */
(function () {
  'use strict';

  var STORAGE_KEY = 'qcl-theme';
  /* 与 assets/css/main.css 的 --bg 保持一致：浏览器地址栏的底色随主题切换 */
  var THEME_COLOR = { dark: '#0a1024', light: '#ffffff' };

  function isMobileNav() {
    /* 汉堡按钮只有移动端断点内才显示，据此判断布局，断点只在 CSS 里写一处 */
    var toggle = document.querySelector('.menu-toggle');
    return !!toggle && window.getComputedStyle(toggle).display !== 'none';
  }

  function currentTheme() {
    return document.documentElement.getAttribute('data-theme') === 'light' ? 'light' : 'dark';
  }

  function applyTheme(theme) {
    if (theme === 'light') {
      document.documentElement.setAttribute('data-theme', 'light');
    } else {
      document.documentElement.removeAttribute('data-theme');
    }
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute('content', THEME_COLOR[theme]);
    var btn = document.querySelector('.theme-toggle');
    if (btn) {
      btn.textContent = theme === 'light' ? '☀️' : '🌙';
      var label = theme === 'light' ? btn.getAttribute('data-label-dark') : btn.getAttribute('data-label-light');
      if (label) btn.setAttribute('aria-label', label);
    }
  }

  function toggleTheme() {
    var next = currentTheme() === 'light' ? 'dark' : 'light';
    /* Safari 隐私模式、禁用 Cookie 等场景下访问 localStorage 会抛 SecurityError；
       不捕获的话异常会中断同一个回调里后面绑定的菜单逻辑 */
    try {
      localStorage.setItem(STORAGE_KEY, next);
    } catch (e) {
      /* 存储不可用：只在本次访问内生效 */
    }
    applyTheme(next);
  }

  document.addEventListener('DOMContentLoaded', function () {
    var saved = 'dark';
    try {
      saved = localStorage.getItem(STORAGE_KEY) === 'light' ? 'light' : 'dark';
    } catch (e) {
      saved = currentTheme();
    }
    applyTheme(saved);

    var themeBtn = document.querySelector('.theme-toggle');
    if (themeBtn) themeBtn.addEventListener('click', toggleTheme);

    var menuToggle = document.querySelector('.menu-toggle');
    var nav = document.querySelector('.nav');
    var navLinks = document.querySelector('.nav-links');
    var dropdownItems = Array.prototype.slice.call(document.querySelectorAll('.nav-item--has-dropdown'));

    function setDropdown(item, open) {
      item.classList.toggle('open', open);
      var link = item.querySelector(':scope > a');
      if (link) link.setAttribute('aria-expanded', open ? 'true' : 'false');
    }

    function closeMobileMenu() {
      if (!navLinks || !menuToggle) return;
      navLinks.classList.remove('open');
      menuToggle.setAttribute('aria-expanded', 'false');
      dropdownItems.forEach(function (item) { setDropdown(item, false); });
    }

    if (menuToggle && navLinks) {
      menuToggle.addEventListener('click', function () {
        var isOpen = navLinks.classList.toggle('open');
        menuToggle.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
        if (!isOpen) {
          dropdownItems.forEach(function (item) { setDropdown(item, false); });
        }
      });

      // Escape 关闭菜单，焦点交还给汉堡按钮
      document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape' && navLinks.classList.contains('open')) {
          closeMobileMenu();
          menuToggle.focus();
        }
      });

      // 点击导航以外的区域收起菜单
      document.addEventListener('click', function (e) {
        if (navLinks.classList.contains('open') && nav && !nav.contains(e.target)) {
          closeMobileMenu();
        }
      });

      // 视口拉宽离开移动端断点后清掉展开状态
      window.addEventListener('resize', function () {
        if (navLinks.classList.contains('open') && !isMobileNav()) closeMobileMenu();
      });
    }

    dropdownItems.forEach(function (item) {
      var link = item.querySelector(':scope > a');
      if (!link) return;

      // 移动端：点栏目链接展开或收起子菜单，不跳转；同一时刻只展开一个
      link.addEventListener('click', function (e) {
        if (!isMobileNav()) return;
        e.preventDefault();
        var willOpen = !item.classList.contains('open');
        dropdownItems.forEach(function (other) {
          if (other !== item) setDropdown(other, false);
        });
        setDropdown(item, willOpen);
      });

      // 桌面端：下拉由 CSS 的 :hover / :focus-within 展开，这里只把展开状态同步给读屏软件
      item.addEventListener('mouseenter', function () {
        if (!isMobileNav()) setDropdown(item, true);
      });
      item.addEventListener('mouseleave', function () {
        if (!isMobileNav()) setDropdown(item, false);
      });
      item.addEventListener('focusin', function () {
        if (!isMobileNav()) setDropdown(item, true);
      });
      item.addEventListener('focusout', function (e) {
        if (!isMobileNav() && !item.contains(e.relatedTarget)) setDropdown(item, false);
      });
    });
  });
})();

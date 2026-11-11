// Copyright (C) 2026 half144 and PS5 React contributors
// SPDX-License-Identifier: GPL-3.0-or-later
// Additional attribution term: see LICENSE-ATTRIBUTION.

// The notice the store shows before it opens. It is written in both languages whatever the app's
// own language is: it names the project, so it must read the same for everyone.
// Every string is an array of lines: a Text node holds at most 255 bytes of UTF-8 (dropping the
// rest without an ellipsis) and never wraps, so a long line runs past the popup instead of
// breaking. Each line is short enough to render inside the box.
export const NOTICE = {
  warning: {
    en: [
      'Warning: XG5 is an unofficial project. It is not affiliated with Sony or XG5.',
      'You are responsible for what you download.',
    ],
    fa: [
      'هشدار: XG5 یک پروژهٔ غیررسمی است و وابسته به سونی یا XG5 نیست.',
      'مسئولیت آنچه دانلود می‌کنید بر عهدهٔ خودتان است.',
    ],
  },
  body: {
    en: [
      'This store project was referenced by XG5 and XG5 was made for Iranian users',
      'with local servers for easier Downloads.',
    ],
    // The first paragraph was one 377-byte sentence, which cut off after "جهت آ".
    fa: [
      'این فروشگاه رایگان می‌باشد با کمک و استفاده از پروژه XG5 ساخته شده',
      'و XG5 برای کاربران ایرانی با لینک و سرور های داخلی از سایت های معتبر',
      'جهت آسانی دانلود طراحی شده.',
      'با معرفی پروژه به دوستان خود از ما حمایت کنید.',
    ],
  },
  link: 'github.com/Xavirplay/XG5',
  linkFa: 'لینک گیت هاب پروژه',
};

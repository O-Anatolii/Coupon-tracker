# Трекер облігацій: Android (Capacitor) + автооновлення каталогу

## 1. GitHub
1. Створіть публічний репозиторій на github.com (наприклад, `bonds`).
2. Завантажте в нього весь вміст цієї папки (Add file → Upload files; перетягніть файли й папки, разом із `.github` і `docs`).
3. Settings → Pages → Source: «Deploy from a branch», гілка `main`, папка `/docs` → Save.
4. Вкладка Actions → «update-bonds» → Run workflow. Після завершення в `docs/` з’явиться `bonds.json`.
   Якщо запуск червоний, відкрийте лог і надішліть мені — підправимо розбір сторінок.
5. Адреса каталогу: `https://ВАШ-ЛОГІН.github.io/bonds/bonds.json`. Відкрийте її в браузері, має бути список.
6. У `docs/index.html` знайдіть рядок `CATALOG_URL=` і впишіть свою адресу замість `ВАШ-ЛОГІН` і `ВАШ-РЕПОЗИТОРІЙ`.

Перевірити скрапер локально: `pip install requests beautifulsoup4`, потім `python scrape.py --isin UA4000239081` і порівняти з сайтом.

## 2. Android-застосунок
Потрібні: Node.js (nodejs.org) та Android Studio (developer.android.com/studio).

    npm init -y
    npm install @capacitor/core @capacitor/cli @capacitor/android
    npx cap init "Облігації" com.example.bonds --web-dir docs
    npx cap add android
    npx cap sync
    npx cap open android

В Android Studio: Build → Build Bundle(s)/APK(s) → Build APK(s). Файл APK скопіюйте на телефон і встановіть
(дозвольте встановлення з невідомих джерел). Після змін у `docs/index.html` повторіть `npx cap sync`.

Той самий код можна зібрати для iPhone (`npx cap add ios`, потрібен Mac з Xcode).

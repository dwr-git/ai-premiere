#!/usr/bin/env python3
"""Готовит исходный проект (FilmCraft) к сборке AI Видео. Запускается перед сборкой (studio/build/package.sh).

Исходный код в репозитории лежит БЕЗ наших правок — как в storytold/filmcraft (ревизия в studio/UPSTREAM),
кроме моста страницы (apps/filmcraft-web/src/bridge.rs и его подключение в lib.rs, fs.rs). Всё остальное, чем
AI Видео отличается внутри редактора, — точечные замены ниже; они делаются в рабочей копии на машине сборки.
Если исходный проект изменил место, которое мы правим, сборка остановится здесь и назовёт его.

Переводы: каталог исходного проекта (crates/ui-egui/src/i18n/ru.tsv) дополняется общим хранилищем
(storytold/craft-i18n, копия в CRAFT_I18N_DIR) и нашими строками (studio/i18n/ru-extra.tsv).

Повторный запуск ничего не портит: сделанная замена распознаётся и пропускается.
"""
import os
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
NAME = 'AI Видео'
UPSTREAM_NAME = 'FilmCraft'
# Адрес-метка: по нему страница (studio/web/studio.js) узнаёт «Все приложения» и уходит на homeUrl.
HOME_MARK = 'https://studio.invalid/home'
done = []


def stop(path, what, detail):
    sys.exit(f'prepare.py: {path}: «{what}» — {detail}. Исходный проект изменил это место: поправьте studio/build/prepare.py.')


def edit(path, old, new, what, count=1):
    p = ROOT / path
    s = p.read_text(encoding='utf-8')
    grows = old in new  # замена дописывает к старому тексту: сделана, если новый текст уже есть
    if (new in s) if grows else (old not in s and (not new or new in s)):
        done.append(f'= {what}')
        return
    if s.count(old) != count:
        stop(path, what, f'ожидалось {count} вхождений, найдено {s.count(old)}')
    p.write_text(s.replace(old, new), encoding='utf-8')
    done.append(f'+ {what}')


U = 'crates/ui-egui/src/'

# 1. Слова общих элементов (окна, выбор цвета, списки) — тоже по-русски: каталог программы отдан и им.
edit(U + 'framework.rs', '            .files(files)\n            .install(ctx);', '            .files(files)\n            .i18n(crate::i18n::I18N.clone())\n            .lang(crate::i18n::lang())\n            .install(ctx);', 'переводы общих элементов')

# 2. Знаки ArtCraft исходного проекта — товарные знаки; изменённым версиям их лицензия велит их убрать.
#    В репозитории их нет; на их месте при сборке — наш знак (studio/web/mark.svg).
brand = ROOT / 'docs/brand'
brand.mkdir(parents=True, exist_ok=True)
for f in ('artcraft-logo.svg', 'artcraft-logo-white.svg'):
    shutil.copyfile(ROOT / 'studio/web/mark.svg', brand / f)
done.append('+ наш знак вместо знаков ArtCraft')

# 2a. Наружу программа не ссылается: ссылка на сообщество ведёт на «Все приложения», остальные убраны из меню.
edit(U + 'links.rs', 'pub const DISCORD: &str = "https://discord.gg/artcraft";', f'pub const DISCORD: &str = "{HOME_MARK}";', 'ссылка DISCORD')
for _c, _u in (('WEBSITE', 'https://getartcraft.com'), ('APP_PAGE', 'https://getartcraft.com/apps/filmcraft')):
    edit(U + 'links.rs', f'pub const {_c}: &str = "{_u}";', f'pub const {_c}: &str = "{HOME_MARK}";', f'ссылка {_c}')
for _id, _l in (('help.website', 'ArtCraft Website'), ('help.appPage', 'FilmCraft on getartcraft.com'), ('help.github', 'FilmCraft on GitHub'),
                ('app.checkForUpdates', 'Check for Updates…')):
    edit(U + 'menus.rs', f'uic!("{_id}", "{_l}", ["Help"], None)', f'uic!("{_id}", "{_l}", [], None)', f'меню без {_id}')

# 2b. В шапке вместо Discord — «Все приложения» и «ИИ» (меню помощника у титров, субтитров и маркеров).
edit(U + 'hooks.rs', '    pub clipboard_text: Option<Box<dyn FnMut() -> Option<String>>>,\n',
     '    pub clipboard_text: Option<Box<dyn FnMut() -> Option<String>>>,\n'
     '    /// AI Видео: меню «ИИ» страницы в этой точке холста.\n'
     '    pub ai_assist: Option<Box<dyn FnMut(f32, f32)>>,\n'
     '    /// AI Видео: страница спрашивает имя нового проекта сама; `true` — спросит.\n'
     '    pub ask_project_name: Option<Box<dyn FnMut(&str) -> bool>>,\n', 'крючки страницы')
edit(U + 'header.rs', '            let discord = Button::new("Discord")\n                .icon(IconId::new("chat"))\n                .variant(Variant::Custom(DISCORD_PILL))\n'
     '                .tooltip(tl!("Join the ArtCraft Discord (discord.gg/artcraft)").to_string())\n                .automation_key("header.discord")\n                .show(ui);\n',
     '            if app.hooks.ai_assist.is_some() {\n'
     '                let ai = Button::new("ИИ")\n'
     '                    .icon(IconId::new("sparkle_filled"))\n'
     '                    .variant(Variant::Custom(DISCORD_PILL))\n'
     '                    .tooltip("ИИ: титры, субтитры, маркеры и названия клипов")\n'
     '                    .automation_key("header.ai")\n'
     '                    .show(ui);\n'
     '                let at = ai.rect;\n'
     '                if clicked(&ai)\n'
     '                    && let Some(open) = app.hooks.ai_assist.as_mut()\n'
     '                {\n'
     '                    open(at.min.x, at.max.y + 6.0);\n'
     '                }\n'
     '            }\n'
     '            let discord = Button::new("Все приложения")\n'
     '                .icon(IconId::new("grid"))\n'
     '                .variant(Variant::GHOST)\n'
     '                .tooltip("Вернуться на главную страницу со всеми приложениями")\n'
     '                .automation_key("header.discord")\n'
     '                .show(ui);\n', 'кнопки «Все приложения» и «ИИ»')

# 2c. Стартовая страница без чужого сообщества, «О программе» с нашими ссылками.
edit(U + 'panels/home.rs', '                Picture::svg("ArtCraft", wordmark).show(ui);\n                Text::new(tl!("Community")).shade(Shade::Muted).show(ui);\n', '                let _ = wordmark;\n', 'стартовая страница без знака')
edit(U + 'panels/home.rs', 'crate::links::ALL.iter().take(4).enumerate()', 'crate::links::ALL.iter().take(1).enumerate()', 'стартовая страница: одна ссылка')
edit(U + 'panels/home.rs', 'let text = if i == 0 { tl!("Join us on Discord") } else { crate::i18n::t(label) };', 'let text = if i == 0 { "Все приложения" } else { crate::i18n::t(label) };', 'стартовая страница: «Все приложения»')
edit(U + 'panels/home.rs', 'let icon = ["chat", "globe", "globe", "code"][i];', 'let icon = ["grid", "globe", "globe", "code"][i];', 'стартовая страница: значок')
edit(U + 'panels/home.rs', 'let variant = if i == 0 { Variant::PRIMARY } else { Variant::GHOST };', 'let variant = Variant::GHOST;', 'стартовая страница: спокойная кнопка')
edit(U + 'panels/home.rs', '                        .tooltip(*url)\n', '                        .tooltip("Вернуться на главную страницу со всеми приложениями")\n', 'стартовая страница: подсказка')
edit(U + 'panels/about.rs', 'AboutLink::new(tl!("Join the ArtCraft Discord").to_owned(), links::DISCORD).icon(IconId::new("chat"))', 'AboutLink::new("Все приложения".to_owned(), links::DISCORD).icon(IconId::new("grid"))', '«О программе»: главная')
edit(U + 'panels/about.rs', '        AboutLink::new("getartcraft.com", links::WEBSITE).icon(globe()),\n        AboutLink::new(tl!("FilmCraft on getartcraft.com").to_owned(), links::APP_PAGE).icon(globe()),\n'
     '        AboutLink::new(tl!("Source code on GitHub").to_owned(), links::GITHUB).icon(code()),\n', '', '«О программе»: без внешних ссылок') if '"getartcraft.com"' in (ROOT / (U + 'panels/about.rs')).read_text(encoding='utf-8') else None
edit(U + 'panels/about.rs', '    let globe = || IconId::new("globe");\n', '', '«О программе»: без лишнего значка') if 'let globe' in (ROOT / (U + 'panels/about.rs')).read_text(encoding='utf-8') else None

edit(U + 'header.rs', '                            Mode::Edit => tl!("Edit"),\n', '                            Mode::Edit => "Монтаж",\n', 'вкладка «Монтаж»')

# 3. Значок и название программы (id, папки настроек и ключи не трогаем).
for _f, _n in (('framework.rs', 1), ('lib.rs', 1)):
    edit(U + _f, '../../../assets/app-icon/hicolor/128x128/apps/ai.storyteller.filmcraft.png', '../../../studio/web/apple-touch-icon.png', f'значок программы: {_f}', _n)
edit(U + 'framework.rs', 'AppInfo { id: "filmcraft", name: "FilmCraft"', f'AppInfo {{ id: "filmcraft", name: "{NAME}"', 'название: framework.rs')
edit(U + 'os_window.rs', 'LaunchIdentity::Stable => "FilmCraft",', f'LaunchIdentity::Stable => "{NAME}",', 'название: os_window.rs')

# 4. Новый проект без файла: имя спрашивает страница и сохраняет его в «Мои проекты» под этим именем.
edit(U + 'app/files.rs', '        let suggested = request.file_name.unwrap_or_default();\n',
     '        let suggested = request.file_name.unwrap_or_default();\n'
     '        if dir == "/projects"\n'
     '            && let Some(ask) = self.hooks.ask_project_name.as_mut()\n'
     '            && ask(&suggested)\n'
     '        {\n'
     '            return Ok(Value::Null);\n'
     '        }\n', 'имя нового проекта спрашивает страница')

# 4a. Экспорт H.264 в браузере: без потоков (иначе кодировщик не запускается: «cannot build the 1-thread pool»).
edit('Cargo.toml', '"prores", "dnx", "threads"] }', '"prores", "dnx"] }', 'экспорт видео в браузере')
# 4b. Демопроект — без чужого названия.
edit('crates/engine/src/demo.rs', 'Project::new("FilmCraft – Demo Project")', 'Project::new("Демопроект")', 'название демопроекта', 2)

# 5. Переводы: общий каталог, наши строки, название программы.
cat = ROOT / U / 'i18n/ru.tsv'
i18n = os.environ.get('CRAFT_I18N_DIR', '')
shared = pathlib.Path(i18n) / 'locales/ru' if i18n else None
if not shared or not (shared / 'common.tsv').is_file():
    sys.exit('prepare.py: CRAFT_I18N_DIR не задан или в нём нет locales/ru/common.tsv.')
OVERRIDE = {
    'Join the ArtCraft Discord…': 'Все приложения…',
    'A clean-room, pure-Rust non-linear video editor. Part of the ArtCraft family.': 'Видеоредактор в браузере со встроенным помощником. Основан на открытом проекте FilmCraft.',
    'Shows the version, community links and credits in a FilmCraft window.': f'Версия {NAME} и сведения о программе.',
}


def rows(text):
    for line in text.split('\n'):
        if not line or line.startswith('#') or line.count('\t') < 2:
            continue
        c, s, t = line.split('\t', 2)
        yield c, s, t


text = cat.read_text(encoding='utf-8')
if '# AI Видео' not in text:
    have = {}
    for c, s, t in rows(text):
        have[(c, s)] = t
    extra = []
    for f in (ROOT / 'studio/i18n/ru-extra.tsv', shared / 'filmcraft.tsv', shared / 'common.tsv'):
        for c, s, t in rows(f.read_text(encoding='utf-8')):
            if t and c != '@id' and (c, s) not in have:
                have[(c, s)] = t
                extra.append((c, s, t))
    out, changed = [], 0
    for line in text.rstrip('\n').split('\n') + ['# AI Видео: общий каталог и наши строки'] + ['\t'.join(e) for e in extra]:
        if not line.startswith('#') and line.count('\t') >= 2:
            c, s, t = line.split('\t', 2)
            n = OVERRIDE.get(s) or (t if 'FilmCraft (' in t else t.replace(UPSTREAM_NAME, NAME))
            if n != t:
                changed += 1
                line = '\t'.join((c, s, n))
        out.append(line)
    cat.write_text('\n'.join(out) + '\n', encoding='utf-8')
    done.append(f'+ переводы: добавлено строк {len(extra)}, название в {changed}')
else:
    done.append('= переводы')

# === Фирменная тема внутри редактора ===

# Фирменная тема внутри редактора (studio/bridge/dwr_theme.rs, один на все наши программы): тёмная тема получает
# графитовые поверхности и приглушённый фиолетовый акцент, пока на странице выбрана «Фирменная».
U = 'crates/ui-egui/src/'
shutil.copyfile(ROOT / 'studio/bridge/dwr_theme.rs', ROOT / U / 'dwr_theme.rs')
edit(U + 'lib.rs', 'pub mod appearance;\n', 'pub mod appearance;\npub mod dwr_theme;\n', 'фирменная тема: модуль')
PAGE_BRAND = 'eframe::web_sys::window().and_then(|w| w.document()).and_then(|d| d.document_element()).is_some_and(|e| e.class_name().split_whitespace().any(|c| c == "studio-brand"))'


def brand_tokens(path, keep=(), **kinds):
    """Метод Tokens::brand(): каждое поле-цвет перекрашивается само (auto), кроме перечисленных."""
    s = (ROOT / path).read_text(encoding='utf-8')
    body = s.split('pub struct Tokens {', 1)[1].split('\n}', 1)[0]
    fields = [l.split(':')[0].replace('pub', '').strip() for l in body.splitlines() if l.strip().startswith('pub ') and l.strip().endswith(': Color32,')]
    how = {f: k for k, fs in kinds.items() for f in fs}
    lost = [f for f in list(how) + list(keep) if f not in fields]
    if lost or len(fields) < 15:
        stop(path, 'фирменная тема: цвета', f'нет полей: {lost}, всего {len(fields)}')
    fixed = {'solid': 'crate::dwr_theme::VIOLET', 'hover': 'crate::dwr_theme::VIOLET_HOVER', 'white': 'Color32::WHITE', 'ink': 'Color32::from_rgb(0x16, 0x12, 0x28)'}
    rows = ''.join(f'            {f}: ' + (fixed.get(how.get(f)) or f'crate::dwr_theme::{how.get(f, "auto")}(self.{f})') + ',\n' for f in fields if f not in keep)
    (ROOT / path).write_text(s + f"""
impl Tokens {{
    /// Эти же цвета в фирменной теме (crate::dwr_theme).
    pub(crate) fn brand(self) -> Self {{
        Tokens {{
{rows}            ..self
        }}
    }}
}}
""", encoding='utf-8')
    done.append(f'+ фирменная тема: {len(fields)} цветов')


edit(U + 'appearance.rs', '    let mut env = RootEnv::new().mode(chosen.mode).contrast(chosen.contrast).density(chosen.size).theme(theme).set(chosen.set).accent(accent(highlight));\n', """    // Фирменная тема (crate::dwr_theme): своя палитра вместо выбранной, акцент из неё же.
    let brand = if crate::dwr_theme::on() { crate::dwr_theme::theme(theme.as_str()) } else { None };
    let mut env = RootEnv::new().mode(chosen.mode).contrast(chosen.contrast).density(chosen.size).theme(theme).set(chosen.set).accent(accent(highlight));
    if let Some(def) = brand {
        env = env.library_theme(def).accent(None);
    }
""", 'фирменная тема: корень')
edit(U + 'framework.rs', '        if let Some(theme) = app.theme.theme(root.theme_id()) {\n', """        let brand = if crate::dwr_theme::on() { crate::dwr_theme::theme(root.theme_id().as_str()) } else { None };
        if let Some(def) = brand {
            root = root.library_theme(def).accent(None);
        } else if let Some(theme) = app.theme.theme(root.theme_id()) {
""", 'фирменная тема: корень окна')
edit('apps/filmcraft-web/src/lib.rs', '        self.app.raw_input_hook(ctx, raw_input);\n', '        if filmcraft_ui_egui::dwr_theme::set(' + PAGE_BRAND + ') {\n            ctx.request_repaint();\n        }\n        self.app.raw_input_hook(ctx, raw_input);\n', 'фирменная тема: со страницы')

print('prepare.py:', NAME)
for d in done:
    print('  ', d)

# UI и стили

Правила вёрстки/стилей для всех страниц. `src/css/*.css` и `src/js/*.js` — единственный источник правды (см. AGENTS.md «source of truth»).

> Подсистема таблиц (Neutral Creeps / Unit Abilities / Mana Items, sticky/overlay) — `docs/tables.md`.

## Patch-page visual layering

Патч-страницы должны использовать Valve-style continuous slab layout:
- `body.patch-page::before` держит общий `featured.jpg` фон.
- `.cat-panel` — один непрерывный content slab под заголовком категории: blue/black translucent gradient + broad black glow. Не возвращать старую модель большой скруглённой карточки с opaque фоном.
- `h2.section` — отдельная orange-to-transparent полоса с left orange border и glow; после неё нужен явный шов перед content slab.
- `.entity-block` внутри `.cat-panel` не должен быть отдельной карточкой/slab. Между героями/предметами/сущностями не должно быть “пропастей”; только тонкая full-width hairline, которая доходит до dyn-cells справа, чтобы было понятно, к какой сущности они относятся.
- Внутренние `provides-box`, `properties-change`, `components-change`, `ability-block`, `patch-dynamics` должны оставаться одной ширины внутри entity-block. Если меняешь отступы, обязательно проверить Chasm Stone и соседние items в `patches/7.41.html`.

## Patch-page filters and Hero Dynamics

- On patch pages, tag filters and category/group filters must recompute layout together. After either filter changes, collapse empty `ul.changes`, `ability-block`, `subgroup`, and `entity-block` containers again.
- For patch-page visibility, the entity header/name itself does **not** count as visible content. A card stays visible only if it still has visible change rows, `ability_change` blocks, or real auxiliary panels such as components/properties/provides boxes.
- `heroes_dyn.html` now supports the same Melee/Ranged toolbar filtering pattern used in Hero Stats. Feed `data-attack-type` per row from the latest hero raw data; Spirit Bear is always melee.
- Dyn-cell pills inside `td.hd-cell` should stay visually centered by forcing the cell to `line-height: 0`; otherwise the pill sits slightly high in the grid.

## Materials: Changes — первая вкладка группы (2026-10-21)

Кнопка группы (Heroes / Items / Creeps) открывает её страницу Changes (Hero / Item / Unit Changes), и в выпадающем
списке Changes стоит первой; вкладка Materials в шапке ведёт на Hero Changes, порядок групп: Heroes, Creeps, Items,
Terrain, Structures (владелец 2026-11-16; `MATERIALS_GROUPS` / `NAV_TABS` в `patch/site_common.py`, тест
`tests/test_materials_nav.py`).

Окна выбора в Hero Lab — это сетки страниц Changes (владелец 2026-12-01: «сделай сетку выбора героев в hero_lab как
в hero_changes по дизайну, с предметами то же самое из item_changes»): герои — та же разметка `.ec-hgrid` /
`.ec-hcol` / `.ec-group-title` / `.ec-card-hero` (`heroPickerMarkup` в `hero-lab.js`), предметы — `ecShopMarkup`
по 2 категории в ряд и ширина окна, при которой плитки как на Item Changes. Классы `.hl-hero-tile` /
`.hl-item-tile` остаются только для поиска и клавиш. Своих стилей сетки окнам не писать; тест
`tests/test_hero_lab_pickers.py`.

В таблице Min / Max под колонками Hero Changes герой — только портрет, без имени (2026-11-16). Колонки Unit Changes
растянуты на всю ширину (`ec-ugrid-fill`, auto-fit); Structures оставлен на auto-fill, иначе три колонки раздувают
карточки.

## Materials page vertical rhythm (правило отступов)

Все страницы Materials (Neutral Creeps / Unit Abilities / Mana Items / Terrain) держат **один и тот же** вертикальный ритм между текстом-описанием и основным блоком (таблица/карта). Источник правды — три значения паддингов внутри `.creeps-scroll`:
- ~~блёрб `.mr-blurb.inbox-bar`~~ — **описаний-блёрбов на страницах больше нет** (убраны 2026-09-25 по просьбе пользователя; не добавлять снова). CSS класса оставлен на случай отката;
- тулбар `.cal-toggle-bar.inbox-bar` → `padding: 14px 28px 16px` (gap блёрб→тулбар = 14px);
- основной контент идёт сразу под тулбаром (его 16px снизу = gap тулбар→контент). На terrain `.terrain-wrap` стартует с `padding: 0 28px 30px` (тот же боковой инсет 28px, верх 0 — gap отдаёт тулбар).

Любая новая Materials-страница ОБЯЗАНА переиспользовать эти паддинги (блёрб → тулбар → контент), чтобы отступ «текст ↔ таблица/карта» был одинаковым везде. Не задавать произвольный верхний паддинг контенту — пусть gap владеет тулбар.

## Единая панель тулбара `.toolbar-panel` (СТАНДАРТ — обязателен для новых страниц)

Все кнопки/переключатели тулбара любой страницы оборачиваются в **ОДНУ обрамлённую панель** `.toolbar-panel` (не россыпь отдельных пилюль):

```html
<div class="cal-toggle-bar inbox-bar"><div class="toolbar-panel">… контролы …</div></div>
```

CSS (`src/css/tables-shared.css`, секция «UNIFIED TOOLBAR PANEL») делает всё автоматически:
- панель = тёмная подложка `#11161d` + рамка + `border-radius:8px`, `width:100%` внутри тулбара (тулбар держит ритм 28px по бокам);
- переключатели (`.ua-upgrades-toggle`) и группы-лейблы (`.view-group`/`.hd-remove-group`/`.hd-class-group`) — **плоские** (прозрачные); инпуты/селекты (`.cal-mode-select`, `.mr-price-range`, search) сохраняют свою рамку поля; чипы тегов/классов — свой дизайн;
- **тонкий разделитель** перед каждым контролом, КРОМЕ между двумя подряд идущими `.ua-upgrades-toggle` (тумблеры группируются плотно). Реализовано через `> *:not(:first-child)::before` + отмена для `.ua-upgrades-toggle + .ua-upgrades-toggle`;
- `.toolbar-panel > .hd-search` растягивается (`flex:1 1 220px`).

### Фильтры патч-страницы (владелец 2026-11-07)

Закладки у правого края страницы, по центру высоты экрана, открыты сразу («включены по умолчанию … по правому
краю», «центрировано на странице») (`.filter-rail`,
`patch/page.py filter_pop_html`, `src/js/filter-fab.js`), вид 6 из макета — «галочки в рамке»: карточка 168 px в
пиксельной рамке, перед словом квадратик (у тега — его цвет, у раздела — золото, разделы под пунктиром), выбранный
квадратик залит, у тега в нём ещё и тёмный значок тега, как плитка в строке (углы 3 px, как у плиток; «вместо
галочек … иконку тега»); слова на одной вертикали, у разделов без значков («иконки у категорий категорически не нужны»). Если окно узкое и
закладки легли бы на текст или на круглые кнопки справа внизу — страница открывается с убранными закладками.
Убирает и возвращает их кнопка с пиксельными ползунками (`FILTER_FAB`, `tools/pixel_icons/filter_icon.py`; воронку
владелец отверг — «не вот эту трубу») в панели кнопок справа внизу. Панель (`.corner-dock`, «Вариант A» макета 07.11)
— та же рамка, что у фильтров, четыре квадратные кнопки без круглых колец слева направо: наверх, фильтры, поиск, веса;
всегда в правом нижнем углу, открыты фильтры или нет. «Наверх» переносит сразу, без прокрутки, и стоит серой, пока
страница наверху (класс `at-top` уже в разметке, иначе при загрузке мигала золотом). Открыта карточка или поиск —
тонкая золотая рамка у кнопки; включён фильтр — оранжевое кольцо. Поиск открывается над панелью. Esc тоже убирает. Отвергнуто: полоса сверху, окно у самой кнопки, сетка в две колонки, слово «Filters», закладки слева,
закладки-ленты.

Последняя закладка тегов — **Hidden** (владелец 2026-11-21: «ещё один — Hidden, которые покажет строчки с
error/hidden изменениями»): строки и карточки, где тег светится — скрытая правка (золото) или ошибка в заметках Valve
(красный). Свечение — класс на теге, не `data-tag`, поэтому скрипт ищет его по классу (`GLOW_SEL` в
`src/js/patch-page.js`); на патче без таких строк закладки нет. Квадратик золотой со свечением, выбранный — с глазом.

Ссылка «Official notes», дата выхода, сколько шёл (Live у текущего) и сколько дней после прошлого — в карточке того же
вида, что фильтры, над ними через 22 px (`patch_info_html` → `.pinfo-card`, выбран «Вариант 1» макета 07.11). Сразу
открыта («official notes блок пусть тоже по умолчанию включен»); сворачивает и открывает её язычок с пиксельной стрелкой в середине верхней кромки фильтров (`.pinfo-tab`,
`src/js/filter-fab.js`), фильтры при этом не сдвигаются. Отвергнуто: плашка внутри шапки первого раздела, полоса под
шапкой сайта, медаль «i», ярлык с номером патча, сведения внутри карточки фильтров. Шапка первого раздела стоит
вплотную к шапке сайта (отступ контейнера 0). Кнопки дальтонизма на главной (index) и в календаре нет: там нечего
перекрашивать (`colour_blind=False`).

Предметы с одинаковой строкой изменений НЕ сливаются в один блок: 07.11 пробовали (значки внахлёст, одна строка
квадратиков, выбор предмета щелчком, «Gale Guard cycled out (+8)»), владелец отказался («откати изменения со слиянием
предметов»). Каждый предмет — свой блок.

Значок способности в тексте (`mech_example`, списки механик): в подсказке только название способности, без героя —
«Firefly», не «Batrider's Firefly» (07.11, «везде в таких случаях»; `_ABILITY_ONLY` в `patch/mech_abilities.py`).

Стрелки версий в шапке при наведении только подсвечиваются (сдвиг значка убран: правая дёргалась на 1 px).

Значок REWORK — залитая шестерёнка по образцу владельца (8 трапециевидных зубцов, толстое кольцо, круглая дырка),
16 px, гладкой фигурой (`gear_path` в `scripts/gen/gen_tag_marks_css.py`). Отвергнуты: шестерёнка Phosphor, пиксельные
шестерёнки на сетке 12 и 16, ключ с отвёрткой.

Строка рельефа: тега нет, на его месте — маленький сплошной золотой ромбик без цифры, как цветные ромбики строк из
макета 06.11 (`.tnum-dia`, номер с карты только в aria-label; `patch/tag_marks.py terrain_rows_tagged`; 07.11:
«убери теги», «буквально такие же … только золотые. Без цифр»). Цвет (`terrain_tone`): строка с % — цвета
процента (7.40 Watcher night vision −44% красный), удалённый объект — красный (Corner outposts, Watchers; деревья,
скалы, рампы — не объекты, золотые), остальное золотое. data-tag остаётся, фильтры её находят. На телефоне ромбик
перед текстом, в одной строке с ним.

Под фильтром тегов заголовки-ярлыки списков (Abilities, Facets, General) скрыты, а заголовок, называющий свои строки
(7.38 Lotus Pools, Shrines of Wisdom), остаётся: класс `subgroup-named` (`patch/elements.py GENERIC_SUBGROUPS`).

Поиск: у способности и грани рядом с названием в скобках мелко написано, чья она: «Breathe Fire (Dragon Knight)»
(`.result-owner`; семь Riverborn Aura в 7.38). Приставка «Dragon Knight's» у имени, если это тот же владелец, снимается.

Карточка с одной стороной и 5+ значениями в таблице: таблица уходит отдельным блоком в её пустую правую половину
(`tables_beside_single_cards`, `SIDE_TABLE_ROWS`, `.vt-side`). Сейчас так: 7.38 Throw, 7.38 Nothl Projection, 7.37
Gorgon's Grasp. На телефоне таблица под текстом. Что в ней пишется — `docs/agent-rules/ability-change.md`.

Подсказка [?] у таланта, сменившего уровень, — маленькая таблица Talent / Level / Value (`moves_table`): уровень и
число «было → стало», лучше — зелёным, хуже — красным, процент изменения серым.
Страницы изменений читают из этой шапки только название (`builders/entity_changes.py _SECTION_RE`).

### Тёплый пиксельный скин (с 2026-09-25) — ОБЯЗАТЕЛЕН для любого контрола

Шапка «Угольки» задала стиль всего интерфейса: **никакого синего/серого «металла»** в меню, тулбарах и кнопках. Секция `WARM PIXEL SKIN` в конце `styles.css`:
- токены `--px-*` (поле `--px-field`, меню `--px-menu`, текст `--px-text`, «нажато» `--px-on`) + пиксельная рамка `--px-edge*` = `border-image` из SVG 6×6 (края 2px, пустые углы 2×2 → ступенчатый угол). `border-image`, а не `clip-path` — чтобы не обрезать выпадашки внутри панели;
- подписи контролов — шрифт `Jersey 10` (18px), лейблы групп (VIEW, LVL, PRICE) — 17px, приглушённое золото;
- кнопки-фильтры = «игровые»: тёмная нижняя кромка `inset 0 -3px 0`, нажатая/активная = золотая заливка `--px-on`;
- выбранный пункт меню «тлеет»: `--px-ember` + золотая полоска слева; подвкладка Materials — тёплый отсвет снизу;
- чипы GROUP / scope оставлены того же размера, что TAG-бейджи (1px рамка, обычный шрифт), только тёплые;
- иконки в кнопках — пиксельные из `icons/ui/gothic/` (меч/лук/таланты лежат готовыми, отдаются ×2 с `image-rendering: pixelated`).
- **палитра всего сайта тёплая** (2026-09-25): холодные серо-голубые «металлические» цвета (панели, линии, приглушённый текст, `--line`, `--bg-*`, `--text-*`, `--beige-18…40`) заменены тёплыми той же яркости (L·1.03 / L / L·0.94 — после «слишком тёплый» 09-25; нейтрали скина −40% насыщенности). Хромовые синие (hover/focus/текущая версия/подчёркивание шапки таблиц/график календаря) → золото. **Синий остаётся только со смыслом**: QOL, магический урон, интеллект, Aghanim, мана, копия внутриигровой подсказки (`hlt-*`), цвета фасетов. Новый цвет интерфейса — только тёплый. Откат: git-теги `ui-before-warm-skin` / `ui-before-warm-palette`.
- **Таблицы** — все правила собраны в разделе «Таблицы — единые правила» ниже.
**Новый контрол → добавь его класс в списки селекторов скина**, не заводи свои цвета. Проверка: `px_probe`-подход — пройти страницы Playwright'ом и найти контролы с холодной рамкой/фоном (b ≥ r+5).

Применяется на: heroes_dyn / items_dyn (`dyn_matrix_common`), neutral_creeps / neutral_abilities (`build_creeps`), mana_items (`build_mana_items`). **Новую страницу с тулбаром оформлять так же.**

## Таблицы — единые правила (свод владельца 2026-10-01 … 2026-11-22)

Одинаково на всех таблицах сайта: Materials (Hero Stats, Neutral Stats/Abilities, Unit Abilities, Mana Items,
Item Potency, Dormant Curio, AoE Increase, Terrain Stats) и таблицы механик/формул на патч-страницах. **Эталон — Neutral Stats** (`units_stats.html`, `builders/creeps.py`,
владелец 2026-11-22: «эталон для оформления таблиц, делай везде так, оттуда правила»). Новых тестов
на это не заводим (владелец 2026-11-22): правило держится тем, что записано здесь и в `AGENTS.md`, и общими классами.
Перед отчётом — один скрипт в браузере по всем страницам (заголовки, линии, зазоры), не тест.

**Место над таблицей**
- Таблица стоит сразу под своим тулбаром (`.toolbar-panel`, зазор 0) — так Hero Stats, Neutral Stats, Mana Items,
  AoE. Ритм «текст → тулбар → таблица» — раздел «Materials page vertical rhythm».
- Если над таблицей есть блок (карточки правил Item Potency / Dormant Curio), он компактный: карточки не тянутся по
  самой высокой (`align-items: start`), на телефоне отступ до заголовка секции 10px (жалоба 2026-11-22: «большой
  зазор, которого нет на других вкладках»).
- Липкая шапка встаёт вплотную под шапку сайта, без щели — и при одном этаже шапки (103bb27d), и при двух
  (`--cat-row-h`, `creeps-scroll-size.js`). sticky — на всей `thead` (общая заметка «Щель в липкой шапке»).

**Шапка**
- Названия заголовков ВСЕГДА по центру (`thead th`, строка групп, `.mech-head` механик), что бы ни делали ячейки.
  Выравнивание столбца писать для строк тела (`.mech-abil-row:not(.mech-head)`), не для шапки.
- Две ступени, как Hero Stats: `tr.cat-row` с `th.cat-head` над `tr.col-row`; столбец без группы — `th.th-tall`,
  `rowspan="2"`, надпись посередине; под группой тонкая линия. «Фиксированная» таблица берёт ширины из первой
  строки (строки групп), поэтому ширины — в `<colgroup>` (AoE).
- Столбец имени сортируется везде (Hero, Item, Ability/Source), со значком сортировки. Не сортируются только
  столбцы, где в одной колонке величины разного рода. При наведении светится только сортируемый заголовок
  (`.mr-table thead th.sortable:hover`). Сортировщик `mana-items.js` двигает строки с rowspan вместе.
- Сортировка в три шага: лучшие → наоборот → по умолчанию (общее правило владельца).

**Ячейки и линии**
- Значения по центру; столбец имени с иконкой — слева. Исключение одно: AoE Increase — значки способностей и радиусы
  слева, чтобы значки стояли столбиком (владелец 2026-11-21: «по центру ужасно смотрятся»).
- Цвета линий — только переменные `--tbl-col-line` (между столбцами) и `--tbl-row-line` (между строками) из
  `src/css/tokens.css`, цвет Neutral Stats. Вертикальные линии между всеми ячейками и лёгкие горизонтальные между строками; все линии шапки и тела одной
  силы — 1px `rgba(213,207,195,.12)`; 2px только у смысловой границы (иллюзии в Item Potency) через оба этажа и тело.
- С rowspan линии ставить по классу столбца (`td:not(.ipot-name)`), не через `:first-child` (Parasma 2026-11-21).
- Ячейка имени одна для героя и предмета: `td.mr-name.hs-name` + `img.mr-ico` + `.mr-name-body > .mr-name-text`;
  иконка растёт при наведении. Значок способности — `abil-ico-hint` с подсказкой сайта, не `title` браузера.
- «Было → стало» — одна клетка; новое значение пунктиром, при наведении его % (`.ench-tiers.ench-change`).
- Имя в любой таблице — ссылка-переход на свою страницу (владелец 2026-11-22: «во всех таблицах сделать
  ссылки-переходы»): `a.ec-name-link` (наведение золотом `#e3c46a`, как `creep-name-link` Neutral Stats).
  Адрес — по отображаемому имени (`items/battle-fury.html`, не ключ `bfury`), запасной — по ключу (`robe`);
  `mr_table.hero_href` / `item_href` дают ссылку, только если страница уже есть, поэтому `echg` в `build_site.py`
  стоит раньше таблиц. Способность ведёт на страницу своего героя. Без страницы (новинка ещё не размечена) — текст.
- Общая деталь генератора — `builders/mr_table.py`: `th` (сортируемый со значком, `tall` на два этажа),
  `group_th`, `thead` (один или два этажа), `table`, `icon`, `name_cell`. Новая таблица Materials строится ею.
  На ней все таблицы Materials со шапкой `.mr-table`: Hero Stats, Mana Items, Item Potency, Dormant Curio, AoE.
  У ячейки имени два вида раскладки, детали одни: обычный (`td.mr-name.hs-name` + `.mr-name-body`, имя с
  подписью под ним) и `grid=True` — Mana Items, значок в столбике фиксированной ширины (`.mr-table .mr-name
  { display: grid }`). Нужна другая раскладка — добавить вид в `name_cell`, не собирать ячейку на странице.
  Переводя страницу на деталь, сравнить её HTML до и после (`cmp`): совпадение байт в байт = ничего не сбилось.
- Подсветка строки при наведении — как Neutral Stats: `rgba(227,196,106,.08)` на `tr`; липкая ячейка — непрозрачная
  `#1d1c1a` (2026-11-22, было серое у `.mr-table`).
- Подсветка строки и столбца при наведении (`tooltips.js`, с учётом rowspan): ячейке не задавать `background:`
  целиком — он стирает затемнение.
- Выделение строки кликом — золотая рамка 2px вокруг всей группы строк одного имени (`mr-sel-top/mid/bottom`,
  `mana-items.js`); ячейка с rowspan в первой строке группы получает и нижнюю линию, иначе в рамке разрыв
  (Orb of Frost, 2026-11-22).
- Radiant / Dire — зелёным / красным в любой таблице.

**Рядом с таблицей**
- Переключатель «показать удалённое» — общая кнопка `hs-attack-filter` с `aria-pressed` и надписью «Removed», без
  своих стилей. На Item Potency — последней карточкой в ряду правил.
- Карточки и кнопки рядом — в пиксельной рамке `src/css/pixel-skin.css` (класс в списке framed surfaces), свои
  рамки не рисовать.

**Телефон**
- Страница не шире экрана: широкая таблица листается внутри своего контейнера. Скрыть столбец — сжать до нуля
  (`width:0; padding:0; font-size:0`), не `display:none` (строка групп его считает). Ряд карточек листается вбок.

- **Изменения внутри карточки — таблицей** (владелец 2026-12-29, Runes: «таблицей, т.е. с линиями и расположено симметрично,
  центрально»): слева патч, справа значок тега, столбцы одной ширины, текст между ними по центру; несколько изменений одного
  патча — одна ячейка патча на все строки (`builders/runes.py _changes_table`, `.rn-changes`).
- **Выбор патча внутри блока — выпадающий список** в строке заголовка (там же: ряд из 14 кнопок «не лучше ли выпадающий список»;
  список отдельной строкой «стоит криво, много пустого пространства справа»). Числа карточки — в её шапке, а не строкой ниже.

**Грабли, на которых уже спотыкались (не повторять)**
- Поля ввода трёх видов (2026-12-17, опись вида сайта): Upgrade в Unit Stats — пиксельная рамка, цена в Mana Items и
  Items Dynamics — голая линия снизу, поля формул на патчах — тонкая скруглённая рамка. Владелец выбрал вариант B:
  одна пиксельная рамка (`border-image: var(--px-edge) 2 stretch`, `border-radius: 0`, фон `--px-field`, наведение —
  `--px-edge-gold`), шрифт поля свой. Новое поле — так же; сторож `tests/test_ui_inputs.py`. Выпадающие Type /
  Category в Items Dynamics остаются без рамки, как соседние переключатели панели. Заодно выяснилось: «серая рамка»
  кнопок Terrain в описи — только значение `border-color`, на экране её закрывает пиксельная `border-image`.
- Имена карточек и пунктов списка-меню — шрифтом вкладок (`--font-j10`, `--fs-xl`), числа, формулы и текст — обычным шрифтом сайта (владелец 2026-12-29: «почему мы не берём шрифт, как в заголовках вкладок?», «и в др. страницах тоже»; Runes, Formulas, Item Potency, Dormant Curio, календарь; сторож `tests/test_ui_inputs.py`).
- Плитки «On the map» на Terrain (2026-12-04): на телефоне «power runes» и «wisdom shrines» налезали на соседнюю плитку
  из-за `white-space: nowrap`. Подпись плитки переносится на вторую строку, число с «+2» не рвётся
  (`terrain-controls.css` `.tf-name`).
- Terrain (2026-12-04, владелец: «неправильно версию на сайте сделал, не под выпадашкой», «артефакты в виде не
  загруженных иконок»): `7.42a-v2` стояла отдельной строкой, потому что у 7.42a нет страницы, — теперь под 7.42
  (`builders/terrain.py` `_picker_html`). Следом: «всё разноразмерное и у v2/v3 непонятно, 7.42 или 7.42a это» — все
  строки меню одного размера и шрифта, подсписок отличается только отступом и линией слева, названия полные. Кусочки зума
  неотправленной карты давали 404 и значок битой картинки — `tileFailed` в `src/js/terrain.js` берёт их на localhost из
  `/oldgrowth/tiles/`, а не нашёл — убирает. Новую карту проверять и в зуме на весь экран.
- Unit Stats / Unit Changes (2026-11-27, проверка Fable 5.2 + владелец): первый клик по столбцу Unit сортировал Z→A —
  текст первым кликом идёт A→Z (`mana-items.js`, `creeps-table.js`); на 1600 px таблица была шире блока на 65 px —
  поля ячеек 6px, заголовков 4px (`table-marks.css`); тулбар на телефоне занимал 6 строк — 4 строки, Melee / Ranged
  одними значками (`creeps-table.css`); Type «Piercing» ставился всем дальнобойным, а в игре его даёт способность
  `creep_piercing` (у Ice Shaman, Thunderhide, Black Dragon её нет); в Timeline у юнитов со своей аурой нужно «x (y)», как
  в Standard. Второй столбец призывов на Unit Changes — «Wards/Objects» (Phantom, Ignis Fatuus там).
- Пустой GENERAL (2026-11-27, 7.42 Nyx: «в General пустота»): все строки блока скрыты под карточкой (covered) —
  блок прячется целиком (`patch/general_rows.hide_general_all_covered`), строки остаются для фильтров и весов.
- Hero Stats Expanded (2026-11-27): «Dmg lvl» после Dmg min / max — урон за уровень от прироста атрибутов (у Universal —
  множитель на сумму трёх приростов).
- Unit Stats, призывы (2026-11-27, «неправильно выделяется»): одинаковая способность склеивалась в одну ячейку на 6
  строк (Golem 1–3 и Aghanim 1–3), и рамка выбранной строки рвалась на этой ячейке. Ячейки способностей не склеиваются
  через разные имена: у призывов склейки нет совсем (`creeps-table.js` `mergeAbilityRuns`).
- Unit Stats, призывы с числами от героя (2026-11-27, «да, так и сделай»): эйдолоны, Zealot, Imp, Skeleton Archer —
  числа при 1-м уровне героя, формула подсказкой при наведении на ячейку (`title`, `data-formula`, курсор help;
  `summon_units.json` поле `formula`).
- Фильтры страницы героя / предмета (2026-11-24): «сделай теги, как на странице патчей» — карточка `filter-pop ec-rail`
  справа, кнопка фильтров в `corner-dock`; выбран вариант «сетка значков» (у Brewmaster список с именами не влезал);
  «shard/scepter без Aghanim слова и с квадратным чекбоксом, как и везде». Карточка стоит под шапкой (`top:130px`), а не
  по середине экрана: длинная сетка Invoker доставала до угловых кнопок, и `filter-fab.js` прятал карточку; `right:6px`,
  иначе на 1440 она задевала колонку 1080 на 3px и тоже пряталась. Подсказка значка — слева от него.
  Потом: «почему размер шрифта у тегов типа General меньше, чем на страницах патчей? rework слишком близко к swap;
  поиск отсутствует» — теги и разделы в один столбец, шрифт как на патчах (свой размер не задавать); поиск
  `SEARCH_FAB` / `SEARCH_POP` из `patch/page.py`, на странице героя одна строка результата на имя.
- Угловые кнопки (2026-11-24): стрелка «назад» стояла правее середины (вес треугольника у основания) — viewBox сдвинут на
  2; серая «вверх» наверху страницы подсвечивалась при наведении — у `.at-top:hover` подсветки нет.
- Фильтры страницы героя (2026-11-24): «почти не видно, когда выбрана иконка способности — настолько слабая обводка» →
  у `.ec-ab-icon.active` золотое кольцо 2px + свечение. «Если я выбрал предметы, я не могу их отключить, а удалять не
  хочется» → кнопка «Items» (`.ec-items-btn`, горит = показаны), видна, пока что-то выбрано, помнит состояние на героя.
  «Почему removed? Способность сейчас есть у крипов» (Martyrdom у Chen) → способности, которые игра выдаёт кодом,
  перечислены в `data/rules/abilities_granted_in_code.json`.
- Большой график на странице героя / предмета (2026-11-24): владелец выбрал вариант A (накопительная кривая силы) в
  раскладке 1 — в шапке под именем во всю ширину, 150 px (телефон 120), не липкой полосой и не мини-картой. Точка
  зелёная/красная по правке патча, клик прокручивает к патчу, точка видимого патча светится. Меньше 3 патчей с
  правками — графика нет (у Blink Dagger 2 точки ничего не говорят). На телефоне подпись у каждого 2–3-го патча,
  всегда у новейшего. Данные кладёт строитель в `data-curve` (`entity_changes._curve_box`), рисует
  `src/js/entity-curve.js`; макеты — ветка `claude/dyn-big-layout-b76696`.
- Hero / Item Dynamics, режим весов (2026-11-24): ступеньки с обрывами в патчах без правок владелец назвал
  непонятными — «график должен быть гладким и учитывать патчи, где ничего не менялось, чтобы не обрывать линию; явно
  понятны силы баффов и нерфов». Теперь: одна гладкая волна на строку (`dynSmoothPath`), горб/яма по силе, цвет по
  правке своего патча, тихие патчи — серая линия.
- `<input type="number">` рисует стрелки вверх-вниз и сдвигает число влево — на сайте таких нет (2026-11-23, поле
  Upgrade). Поле числа: `type="text" inputmode="numeric"`, `padding:0`, `text-align:center` — значение строго по центру;
  ограничение диапазона — в скрипте. Игровое время шага — подсказкой сайта при наведении на поле
  (`tb-tip-target` + `data-tooltip`), не отдельной плашкой рядом (2026-11-26, владелец: «подсказка игрового времени
  пусть будет при наведении мышки, а не отдельно рядом»; чип 11-23 и квадратная рамка того же дня заменены).
- Тулбар таблицы — в одну строку на ширине ПК: подписи у полей ввода (Nuke) не ставить, подсказка внутри поля
  (`placeholder`), а поле, которое прячется переключателем, держит место (`visibility: hidden`), чтобы строки не
  сползали (2026-11-26).
- Группа в тулбаре — подпись капсом слева и поле (как VIEW / CREEPS): так же Type (выпадающий список с галочками,
  в поле названо выбранное) и Nuke (всегда открыт, без переключателя; считает, как только в поле есть число)
  (2026-11-26, владелец: «type надо как и creeps», «nuke пусть всегда открыто, пусть слово nuke будет написано как
  type/creeps/view»). В Waves число юнитов — на самой иконке, не рядом («цифры с иконками не надо, лучше на иконке»).
- Цвет линии своим hex: у пяти таблиц было пять оттенков (2026-11-22). Только `var(--tbl-col-line)` /
  `var(--tbl-row-line)` из `tokens.css`; линия может быть `border` или `box-shadow: inset 0 -1px 0` (у ячеек
  со sticky/rowspan), но цвет — переменная.
- Число с подписью в одной ячейке («2107» + «4 moved») сортировщик читает как 21074: у такой ячейки всегда
  `data-sort` с чистым значением (Terrain Stats 2026-11-22). Даты и версии — тоже `data-sort` (yyyymmdd, порядок).
- Прилипающая панель фильтров на телефоне переносится в 3–4 строки и съедает экран: на ширине ≤760px панель
  уезжает, шапка таблицы прилипает к верху (AoE 2026-11-22; `aoe-increase.js` читает `position` панели).
- Карточки над таблицей тянутся по самой высокой и дают пустой зазор: `align-items: start` (Item Potency).
- Выделение группы с rowspan: ячейке с rowspan в первой строке нужна и нижняя линия рамки (Orb of Frost).
- Сортировщик общий (`mana-items.js`, таблицы `.mr-table` и `.ts-table`): индекс сортируемого заголовка =
  индекс ячейки, поэтому сортируемые столбцы идут первыми подряд; несортируемый — только в конце (Map) или
  если правее нет сортируемых.

## Regen columns in stats tables

For `HP/sec` and `MP/sec` columns in both `heroes_stats.html` and `units_stats.html`: do not show a leading `+`; render non-zero values with exactly two decimals (`1.60`, `0.50`; Neutral Stats may use its comma decimal style `1,60`); render exact zero as `0` and tint it with a muted version of that column color. Keep numeric `data-sort` values separate from display formatting.

## Hero Stats: innate-derived computed values

- `heroes_stats.html` must treat innate-derived stat bonuses as part of the computed model, not as presentation-only exceptions. If an innate grants or converts stats into another displayed column (damage, armor, move speed, regen, range, etc.), that bonus belongs in `Starting` / `Expanded` when the `Innates` toggle is on, and stays out of `Base`.
- For new numeric inputs in Sloppy UI, hide native increment/decrement spinner controls by default unless the user explicitly asks for them.
- This applies even when the innate is conditional or unusual (example: Axe gaining Strength from armor while alone). If the site chooses to model that condition in Hero Stats, it must be expressed as an explicit toggle/assumption, not silently baked into raw values.
- Current project rule: for Axe in Hero Stats, ignore the nearby-allies condition and model One Man Army as always active when `Innates` is enabled. That Strength bonus must flow through displayed STR and every derived stat it affects (HP, HP regen, damage, etc.).
- For hero-level formulas phrased as `X + Y per level up`, the increment starts after level 1. In Hero Stats this means `(level - 1)`, not `level`. This matters for innate-derived computations too (example: Techies mana-pool regen).
- Distinguish `per level up` from `per level`. `per level` includes level 1 immediately; do not silently convert it to `(level - 1)`. Techies mana-pool regen is the canonical example.
- Derived stats in Hero Stats use whole attributes where the game truncates before applying conversions (example: Medusa mana at high levels). Do not use fractional attributes directly for HP / mana / primary-attribute damage when the in-game stat is based on floored attributes.
- If an innate changes in a later patch (numbers changed, formula changed, reworked, or removed), Hero Stats must respect the patch-gated version of that innate for the selected patch history / latest snapshot logic. Do not assume innate formulas are timeless.
- The main `Damage` column in Hero Stats shows average damage only. `Dmg min` / `Dmg max` belong to `Expanded` as separate columns.
- If a hero has a stat-affecting innate that is actually modeled in Hero Stats, show the mini innate icon next to the hero name. The icon must disappear when the `Innates` toggle is off, and stay on the same line as the hero name.
- An innate that changes the hero's damage but has no column (Clockwerk Armor Power: outgoing damage +X% per armor,
  target `dmgAmp`, formula `armor_pct`) still gets the icon in Hero Stats and the innate chip in Hero Lab; Hero Lab
  counts it in Dummy DPS and shows an "Outgoing Damage" row (owner 2026-12-01: «в hero lab не вижу innate у
  clockwerk», chose «значок и урон в DPS»). Chainmails Clockwerk ate are not modelled.

## Sticky divider overlays

- The vertical blue sticky-divider line must clamp to the real visible table bottom, not the full scroll-box bottom. This prevents the line from hanging below short filtered result sets.
- Divider visibility must depend on real horizontal overflow plus `scrollLeft > 0`, not just `scrollLeft > 0` in isolation.
- In `heroes_dyn.html`, turning `Hide old` on resets `scrollLeft` to `0` before re-anchoring the divider. Anchor the divider from the sticky `Hero` header cell, not from a body row.
- Hero / Item Dynamics (2026-12-18): `dyn-offscreen.js` freezes column widths for row skipping only on the
  `dyn:laid-out` event that `patch-dynamics.js` sends after each layout (data loaded, `Hide old`, resize), clears the
  old freeze first and keeps widths exact. Frozen 60 ms after load it caught all 120 columns before `Hide old` in about
  half the loads (table 5034px, 30 columns ~160px wide); rounded widths put Hero Dynamics 7px past its box.
  Guard `tests/test_dyn_offscreen.py`.

## Навигационные стрелки (ПРАВИЛО)

Все **навигационные / направленные стрелки** на сайте должны использовать единый дизайн: сплошной **пиксельный SVG-треугольник** (`shape-rendering=crispEdges`, золото `#e3c46a`) на золото-кожаном кружке (`linear-gradient(180deg,#3b2e1d,#2a2014)`, рамка `2px solid #e3c46a`). Эталон — `.back-to-top` / `.nav-back-arrow` / `.version-nav-arrow` (`is-prev`/`is-next`). Это касается и стрелок слайдера terrain (`.tc-chev-l/.tc-chev-r` переиспользуют те же data-URI пиксель-треугольники). НЕ использовать CSS-border-треугольники, юникод-стрелки (▲◄►) или эмодзи для навигации.

## Глобальные UI-элементы (во всех страницах через `site_common.py` / `src/js/`)
- **Лого и название** (владелец 2026-11-05) — знак «s/» из аватара (буква в золоте сайта, голубой и розовый край, белый разрез, прозрачный фон) `icons/logo_sikle.png` во всю высоту шапки у левого края, название «s/kle» (`site_common.BRAND_HTML`, косая черта белая с голубым и розовым краем, как разрез на аватаре); значки вкладки из того же аватара. Прежний пиксельный шлем `logo_knight.png` удалён 2026-11-05 (прозрачный фон). Раньше был шлем `header-helmet.png` с canvas-эффектом EyeFire — удалён целиком (файлы + код).
- **Режим для дальтоников** (2026-10-09): значок-глаз `button.cb-toggle` в правом конце шапки (`.nav-end`, в рамке
  как `.version`, той же высоты 38px; иконки `icon_cb_off/on.png` из `scripts/gen/gen_cb_icon.py`). Выключен —
  серый тусклый глаз; включён — цветной глаз над золотой полоской с искрами, как у активной вкладки шапки
  (`.nav-ember`; владелец: «непонятно, когда иконка нажата»). Ставит
  `html.cb-mode`, помнится в localStorage `cbMode`; ранний `<script>` в начале `<nav>` ставит класс до отрисовки
  бейджей. Меняются ТОЛЬКО теги (бейджи, % у строк, счёт патча `.ec-score`, цифры в подсказках предметов, ячейки
  динамики): у каждого тега свой цвет из `CB_TAGS` (по палитре Okabe–Ito: BUFF голубой, NERF оранжевый, NEW жёлтый,
  REWORK розово-лиловый, SWAP сине-зелёный, QoL тёмно-синий, DEL вишнёвый, MISC светло-серый). Тест симулирует
  зрение дейтеранопа/протанопа: любая пара тегов ≥ `MIN_DE` (14; на обычном сайте SWAP/MISC = 6). Текст тега
  сохраняет яркость (читается), фон и рамка — цвет тега, плотнее обычного. CSS — генерируемый блок перед блоком
  телефонов (`scripts/gen/gen_colorblind_css.py`, `TAG_SELECTORS`; `--check` и `tests/test_colorblind.py` ловят
  забытую перегенерацию), ячейки динамики — `DYN_TAG_RGB_CB` в `src/js/patch-dynamics.js` (тест держит равным `CB_TAGS`). Новое
  правило с цветом тега → перезапустить генератор. Карта, таблицы, атрибуты — не трогаем (владелец: «только для
  тегов/cells»).
- **Плавающие кнопки** `.nav-back-arrow` (назад в календарь/патч, низ-слева) и `.back-to-top` (низ-справа) — золото/кожа кружок (стиль index) + сплошной пиксельный SVG-треугольник (как `.version-nav-arrow`). Обе во НИЖНИХ углах (back-стрелка раньше была top-left и налезала на теги; JS больше НЕ выставляет ей inline `top`).


## Поиск на страницах патчей (2026-09-26)

Лупа в правом нижнем стеке. Горячие клавиши — `\` и `/` (с 2026-10-24), по физической клавише (`e.code ===
"Backslash"` / `"Slash"`), поэтому работают в любой раскладке; повторное нажатие (в том числе из поля поиска)
закрывает поиск, сам символ в поле не попадает. Код — `src/js/search-layout.js`, блок «Patch pages: the search sits behind
the round loupe button».

**Все поля ввода сайта — только английский** (поиск 2026-09-26, весь сайт 2026-10-24: кириллица ломала
пиксельные шрифты): русская буква заменяется английской с той же клавиши («щсефкшту» → «octarine»), остальное
не-ASCII отбрасывается. Один обработчик на весь документ в фазе захвата (`siteToEnglish`, блок «INPUTS»), поэтому
фильтры и поиск полей уже видят английский текст; новым полям ничего добавлять не надо.


## Terrain: значки-точки при зуме растут медленнее карты (2026-12-10)

Владелец на полноэкранном зуме: «иконки при зуме большие» — значок лагеря закрывал свой спавн-бокс, руна была размером
с рощу. Значки лагерей, объектов (руны, башни, Watchers…) и их рамки изменений рисуются вокруг (0, 0) в `<g class="tm-pt">`
(`builders/terrain.py _pt`), `terrain.js markerScale` ставит `--tm-pt-k` = зум^(0,3 − 1): зум ×4 — значок ×1,5, не ×4.
Площади (спавн-боксы, зоны, линии, деревья, высоты) растут вместе с картой. Новый значок-точку на карте — тоже через `_pt`.

## Общие имена вида (токены) — по одному виду значений (2026-12-17)

Владелец: «токены и всё-всё нужное улучшаем». Опись 12-17: размер шрифта 320 мест / 35 значений,
толщина 215 / 6, высота строки 85 / 19, слои 132 / 39, скругления 218 / 17, цвет 1 108 / 689 мимо имён. Каждый вид —
отдельным коммитом: опись, 2–3 варианта на настоящих страницах (если вид меняется), выбор владельца, замена скриптом,
сторож в `tests/test_design_tokens.py`.
- **Слои (сделано 12-17).** 23 имени `--z-*` в `tokens.css`, снизу вверх, числа те же, что были: ничего не сдвинулось
  (сверка вычисленного z-index всех 254 151 элементов 29 страниц до и после — 0 отличий). Числа 1–10, которые
  упорядочивают части ОДНОГО элемента (стопка значков, липкие ячейки таблицы между собой, `card-deck.js`,
  `patch/ability_group.py`), остаются числами. Новый слой страницы — новым именем на своём месте лестницы.
- **Размер шрифта (сделано 12-17, вариант B).** `--fs-3xs` 9, `--fs-2xs` 10.5, `--fs-xs` 11.5 (главный текст патчей и
  таблиц, не менялся), `--fs-s` 12.5, `--fs-m` 14, `--fs-l` 15, `--fs-xl` 18, `--fs-2xl` 22, `--fs-3xl` 28: вместо 18
  размеров обычного шрифта 9. Вариант A (11.5 → 12) отклонён: Unit Stats на 1600 px переставала влезать (прокрутка
  28 px). Пиксельные шрифты (Jersey, Handjet, Radiance) — свои числа, в том числе в правилах, где сам шрифт приходит из
  другого правила (`.entity-name` на патчах, подписи Hero Lab): замена их задела, сверка вычисленных размеров это
  поймала, числа возвращены. Сторож держит число таких мест не выше 76 (`FONT_NUMBERS_MAX`).
- **Скругления (сделано 12-17, вариант A).** `--r-s` 3px (1–4), `--r-m` 6px (5–14), `--r-round` 50 %, `--r-pill`; 0 — 0.
  Самые частые 3 и 6 не изменились. Чисел в `border-radius` больше нет нигде.
- **Толщина шрифта (сделано 12-17, вариант B).** `--fw-normal` 400 (и 300, 500), `--fw-semi` 600, `--fw-bold` 700 (и 800,
  900, bold). 500 у Segoe UI рисовалась как 600 — теперь обычная (названия Mana Items, месяцы календаря, подписи формул).
  Пиксельные шрифты (верхнее меню) не тронуты.
- **Высота строки (сделано 12-17, вариант B).** `--lh-none` 1, `--lh-tight` 1.25 (1.15–1.35), `--lh-normal` 1.5
  (1.4–1.6). Основной текст патчей 1.3 → 1.25 (строка ниже на 0.6 px). Высота в px, подогнанная под значок, и 0 —
  числами. Плитки «On the map» Terrain проверены глазом: не обрезаются (вариант A обрезал число).
- Проверка этих двух шагов: вычисленные размер и скругление каждого элемента 29 страниц до и после — изменились только
  по выбранной шкале, ширина страниц при 375 / 1366 / 1440 / 1600 та же.
- **Цвета, шаги 1–2 (сделано 12-17).** Набранный цвет, равный имени `tokens.css` (91 место) или отличный от него на
  волосок (rgb ≤ 6, прозрачность ≤ 0.02; ещё 109 мест), заменён именем. Сверка вычисленных цветов 29 страниц: сдвиги
  только на волосок (самый заметный — серый текст 153,149,140 → 150,146,137). Не тронуты правила тегов, которые
  перекрашивает режим для дальтоников: `gen_colorblind_css.py` читает в них именно числа, `var()` он бы пропустил.
  Сторож `test_colours_that_have_a_name_use_it`.
- **Цвета, шаг 3: полупрозрачные (сделано 12-18).** У 10 цветов есть второе имя «одними каналами»: `--gold-rgb`
  `227 196 106` и т. п. Полупрозрачный цвет с такой основой пишется `rgb(var(--gold-rgb) / 0.18)`, прозрачность —
  числом, как была (191 место; у золота их 23 разных). Сменить золото теперь — одна правка, и свечения пойдут
  за ним. Сверка 29 страниц: сдвиги на волосок (213,207,195 → 214,208,195 и т. п.). Сторожа:
  `test_see_through_colours_use_their_base_name` и `test_bare_channel_names_equal_their_colours` (каналы = цвет).
  Тёмные фоны после шагов 1–3 — 72 места, почти все нарочно цветные (подложки Hero Lab), их не сводить.
- **Шкала прозрачностей (сделано 12-18, вариант B).** Прозрачность у `rgb(var(--x-rgb) / a)` — одна из шести:
  0.06, 0.12, 0.25, 0.5, 0.75, 0.95; 0.97 и выше (почти сплошной фон) — как есть. Было 23 разных у золота, 15 у бежевого.
  Доска «сейчас / A (11 ступеней) / B (6)» на 27 элементах 8 страниц: владелец разницы не увидел («давай 6»).
  Сторож `test_see_through_shades_are_on_the_six_steps`. Новая подсветка — выбрать ступень, не вписывать своё число. 
- **Имена цветов говорят цвет (12-18).** `--blue-18/30/35/40` были бежевыми, `--blue-cold-10` — светло-бежевым,
  `--blue-bright-85` — золотом: стали `--beige-18/30/35/40`, `--beige-light-10`, `--gold-85` (значения те же, 53 места).
  `--blue*` — только синий; сторож `test_colour_names_say_their_colour`.
- **Цвета, шаг 4: близкие к имени (12-18, вариант B).** Цвет ближе dE 6 (Lab) к сплошному цвету `tokens.css` — это
  имя; полупрозрачный ближе dE 6 к основе `--x-rgb` — `rgb(var(--x-rgb) / a)` со ступенью прозрачности. Чёрный и белый —
  `--black` / `--white` (`--black-rgb` / `--white-rgb`); полностью прозрачный конец градиента — `transparent`.
  288 мест. Доска «сейчас / A (dE 3) / B (dE 6)» на 44 элементах 10 страниц: разницы на глаз нет; самый крупный сдвиг —
  тусклое золото 196,173,94 → `--gold-dim`. Правила тегов не трогаются (генератор режима для дальтоников).
  Сторож `test_colours_near_a_name_use_it`.
- **Цвета, шаг 5: палитра цветов со смыслом (12-18, вариант B).** `--green-N`, `--red-N`, `--blue-N`, `--orange-N`,
  `--purple-N`, `--amber-N`, `--stone-N` (серо-бежевые), `--dusk-N` (тёмные), N = 1 самый светлый; у каждого `-rgb`.
  74 имени: внутри своего тона самый частый цвет ведёт, цвет ближе dE 12 к ведущему берёт его имя. 321 место.
  Доска «сейчас / A (39 имён, сдвиг до dE 20) / B (74, до dE 12)»: в A заметно менялись синие полосы, фиолетовый
  Piercing, цифры лагерей; в B на глаз то же. Сверка 14 страниц: видимый сдвиг не больше dE 11.
  **Hero Lab** (цвета как в игре) и **Terrain** (цвета слоёв карты) палитрой не сводятся, их цвета — числом; правила
  тегов тоже. Новый оттенок вне них — взять ближайшее имя палитры, не вписывать число. 12-19 (владелец «слей»):
  три пары ближе dE 11 слиты — `--orange-8` → `--amber-10`, `--orange-3` → `--amber-6`, `--orange-1` → `--stone-1`,
  осталось 71 имя, ближайшая пара теперь dE 12. Номера с пропусками не переписывать. Сторож
  `test_colours_outside_hero_lab_and_terrain_are_named`.
- **Тени (12-19, вариант B «шесть ступеней»).** Слой `box-shadow`, который падает вниз (сдвиг вниз и размытие), —
  `var(--drop-*)` и свой цвет: `--drop-xs` 0 1 2, `-sm` 0 2 6, `-md` 0 4 12, `-lg` 0 5 16, `-xl` 0 8 22, `-2xl` 0 12 44
  (сдвиг / размытие, px). Было 32 размера в 74 местах; сдвиг на сайте 1–2 px (сверка 29 страниц на 8765: тени не
  пропали, число элементов то же). Числом остаются: рамки и линии из тени (без размытия), свечение (без сдвига),
  внутренние (`inset`), Hero Lab и Terrain. Доска «сейчас / A (4 ступени) / B (6)»: в A заметно менялись меню и
  `.inv-book`. Сторож `test_drop_shadows_are_named`.
- **Толщина рамок (12-18).** `border*` / `outline` в 1, 2, 3 px — `--bw-1/2/3` (309 мест, вид не менялся: толщины, цвета,
  тени на 27 страницах те же). Числом: дробные (1.5px у двух тонких рамок) и от 4 px — это рисунок, не рамка
  (неравные рамки Hero Lab 3/4/5/6 px под игру, треугольник-стрелка из `border`). Генератор режима для дальтоников
  переносит толщину из правил тегов как есть. Сторож `test_border_widths_are_named`.
- **Отступы (сделано 12-18, вариант B «мелкая»).** `padding` / `margin` / `gap` от 2 до 39 px — только имена
  `--sp-2 4 6 8 10 12 14 16 20 24 28 32` (`--sp-N` = N px). Числом остаются 0, 1px, 40px и больше, отрицательные и дробные.
  Перевод: 1167 мест, у 242 число сдвинулось к ближайшей ступени на 1–2 px (3→2, 5→4, 7→6, 9→8, 18→16, 22→20…; при
  равенстве — к меньшей). Доска «сейчас / A (2-4-6-8-12-16-24-32) / B» на 33 элементах 7 страниц: на глаз разницы нет,
  ширина страниц при 375–1600 px та же, Unit Stats на 1600 px без прокрутки. После перевода: страницы патчей ниже на ~1 %,
  шапка сайта 76 px как была, липкая шапка таблицы вплотную под ней.
  **Грабли — пары.** Отступ и отрицательный сдвиг, который его гасит, — одна пара: шкала двигает только положительную
  половину. Такие пары писать через одно имя: поле значка тега `--mark-gutter: 30px` (`.tag-marks`, сдвиг
  `calc(-1 * var(--mark-gutter))`), логотип гасит поля шапки `calc(-1 * var(--sp-6))…`, заголовок раздела на патче
  тянется до краёв `.cat-panel` через `calc(-1 * var(--sp-16))`. Новая пара — так же, не числом. `--pt` / `--px` у карточек
  повторяют их `padding`: менять вместе. Сторожа `test_spacing_is_named`, `test_spacing_names_are_their_steps`.
- Сторож заодно проверяет, что каждое `var(--имя)` где-то объявлено: опечатка в имени молча выбрасывает всё объявление.
- Пиксельный шрифт Jersey (15 / 18 / 19 / 20 px) к общей шкале шрифта не округлять: размеры подобраны под его сетку.

## Полоса истории (квадратики патчей) открывается на своём патче (2026-10-06)

`src/js/patch-dynamics.js dynDefaultOffset`: на странице патча текущий патч стоит посередине полосы (слева старее, справа новее) и
подсвечен (`.dyn-cell-wrap.current`); у краёв списка — первым или последним. Раньше полоса всегда показывала
последние 12 патчей: на 7.38 самого 7.38 в ней не было, на 7.08 полоса Blink Dagger была пустой. Страницы героев,
предметов и юнитов (без версии в выборе патча) — как раньше, последние патчи. Стрелки листают от этого места.

## Talent tree icon, Dynamics hover lens (2026-09-26)

- **Talent tree** (`patch/talent_tree.py`, post-pass in `patch/page.py save_html`): the Talents block icon lights
  the changed twigs in gold, as the game lights a taken talent. Side = the hero's talent slots of THAT patch
  (`data/rules/talent_slots.json`, built by `tools/build_talent_slots.py` from the npc_heroes.txt
  of each patch's own build in the game-files store, `patch/game_files.py`): the first 8 `special_bonus_*` slots in order, first of each pair = RIGHT. Source: the game's own
  talent picker `panorama/layout/hud/dota_hud_stat_branch.vxml_c` (pak01): buttons Upgrade1/3/5/7 are
  `BranchChoice RightBranch`, Upgrade2/4/6/8 `LeftBranch` (Upgrade N = the N-th talent slot). Liquipedia agrees
  (14 heroes, 56 levels, 0 mirrored); no need to re-check per patch. A row is placed by words vs. today's tooltip + the ability/value the talent changed
  in its own patch; a row that fits neither side lights nothing. Gold copy of the icon: `icons/misc/talents_gold.svg`.
  **Twig colour = its row's tag** (owner 2026-10-22: BUFF green, NERF red, SWAP cyan, DEL / REWORK / QoL / MISC by
  their chips; a twig whose rows have different tags stays gold). The outline is one `<path id="ttree-shape">`
  per page (sprite after `<body>`), each twig a `<use data-b data-tag>` filled from CSS (`--tt`, colour-blind
  mode has its own). SWAP is cyan, not the chip's teal: at twig size teal read as BUFF green.
  Each placed row gets `data-tt="20r 25r"`, each twig its own gold `<image data-b>`; `src/js/talent-tree.js` "TALENT TREE"
  lights only the twigs of rows a filter leaves visible (a hidden NERF row's twig must not glow). Unlit twigs dim to 42%.
  Any changed talent lights its twig, not only a SWAP. If a hero's twig stays dark, check talent_slots.json first:
  from 7.39 some KV hero heads sit at column 0 (Earth Spirit, Slark) and the builder used to merge them into the
  hero above (fixed 2026-10-09, `test_a_single_changed_talent_lights_its_twig_for_unindented_heroes`).
- **Dynamics matrices**: cells never pop; one `.dyn-lens` (`src/js/dyn-lens.js`) with a copy of the hovered pill grows
  over it and glides between cells (transform/opacity only). A per-cell transition repaints every passing cell.

## Телефоны (2026-10-05)

С коммита 356e152c у каждой страницы есть `<meta name="viewport" content="width=device-width">`
(`builders/site_common.head_common`). До этого телефон рисовал страницу шириной 980 px и ужимал её до 40 %: текст
строк выходил примерно 6 px, а правила для узкого экрана не срабатывали вовсе.
- Все правила под телефон — в **последней** части `src/css/phones.css` «PHONES», внутри `@media (max-width: 760px)`. ПК они не
  трогают: полностраничные снимки на 1440 px до и после совпадают пиксель в пиксель.
- **Страница не шире экрана** (`scrollWidth <= innerWidth`): широкое (вкладки, фильтры, таблицы уровней, календарь,
  таблица лагерей, таблицы Silent Changes) прокручивается внутри своего контейнера (`overflow-x: auto`), а не всей
  страницей. Невидимые копии подсказок (`.info-pop` в строке, `::after` у чипов) раньше растягивали страницу до 1069 px:
  на телефоне они скрыты. «?» показывает общий `.info-pop-body` из `src/js/tooltips.js`, `::after`-подсказки по нажатию
  открываются полосой над угловыми кнопками.
- Текст строк не меньше 14 px (сейчас 15). Кнопки фильтров и вкладок не ниже 32 px.
- Угловые круглые кнопки — 38 px, одним рядом внизу справа.
- Длинная группа бейджей (3 и больше: «-8%, -8%, -9%», «0% start +21% L20 -21% end») уходит под текст, по-прежнему
  справа.
- Карточки «было → стало» (свойства, способности, компоненты, игровые формулы) ставятся друг под другом, стрелка
  поворачивается вниз.
- Полоса истории (квадратики патчей) — отдельной строкой под иконкой и именем.
- Замеры 2026-10-06 (375 и 390 px, 12 страниц): ширина страницы была 443–1069 px, стала ровно ширина экрана; мелких
  кнопок было 5–13 на странице патча, стало 0.
- Прокрутка на телефоне (владелец 2026-11-20: «фриз на 3 секунды»): адресная строка при прокрутке прячется и
  появляется — это resize только по высоте; каждый такой resize перерисовывал все линии карточек (155 мс на 7.42 на
  компьютере, секунды на телефоне). Линии перерисовываются только при новой ширине и один раз после паузы
  (`patch-page.js`); размытие под липкой шапкой на телефоне выключено (фон и так плотный). Сторож —
  `tests/test_phone_scroll.py`.

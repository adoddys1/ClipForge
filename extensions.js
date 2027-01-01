// Advanced tools share the same selection, native file dialogs and export pipeline.
const extras = {
    words: 'plain',
    accentWord: '#dafa55',
    titleDuration: 0,
    titleY: 22,
    autoTitle: false,
    partTitle: false,
    flip: false,
    loopHue: 0,
    hits: false,
    loopText: '',
    softBars: false,
    blackBars: false,
    tracking: false,
    grain: 0,
    hue: 0,
    angle: 0,
    border: 0,
    shade: false,
    sharp: false,
    dust: false,
    bar: false,
    adTime: 1,
    adLength: 3,
    adLabel: '',
    adSound: false,
    logo: '',
    promo: '',
    fontId: ''
}
let sharedStyle = null,
    afterQueue = 'none'
const extraActions = {}

function studio() {
    let tools = [
        ['shelf6', T('Библиотека и задачи', 'Library and jobs')],
        ['selection6', T('Выбор клипов', 'Select clips')],
        ['effects', T('Эффекты и кадр', 'Effects and framing')],
        ['captionsPlus', T('Слова и надписи', 'Words and titles')],
        ['loops', T('Залипалки', 'Loops')],
        ['ad', T('Реклама и размытие', 'Ads and blur')],
        ['styleClip', T('Оформление клипа', 'Clip style')],
        ['sample', T('Тест · 8 секунд', 'Test · 8 seconds')],
        ['pub', T('Публикации', 'Publishing')],
        ['system', T('Система и память', 'System and memory')],
        ['checkpoint', T('Сохранить черновик', 'Save draft')],
        ['resume', T('Восстановить', 'Recover project')]
    ]
    show('Studio+', section(duo(tools.map(([a, t]) => button(a, t, 'on')).join(''))) + hint(T('Эффекты проверяйте на тестовом рендере. Для оформления одного клипа закрепите его стиль.', 'Use a test render to check effects. Pin a style to keep it on one clip.')))
}
const boolField = (k, a, b) => check('fx_' + k, T(a, b), state[k])
const numberField = (k, a, b, l, h) => num('fx_' + k, T(a, b), state[k], l, h)

function fxBox(title, content) {
    show(title, section(content) + duo(button('fxDone', T('Применить', 'Apply'), 'prime') + button('sample', T('Тест · 8 секунд', 'Test · 8 seconds'), 'on')), 'fx', true)
}

function updateFx() {
    for (let node of document.querySelectorAll('#content [id^=fx_]')) {
        const k = node.id.slice(3)
        state[k] = node.type === 'checkbox' ? node.checked : node.type === 'number' ? number(node.id) : node.value
    }
    if (current()?.style) current().style = {
        ...state
    }
    size()
}

function effects() {
    fxBox(T('Эффекты и кадр', 'Effects and framing'),
        cameraOptions6() + duo(numberField('grain', 'Зерно', 'Film grain', 0, 50) + numberField('hue', 'Сдвиг цвета', 'Hue', -180, 180) + numberField('angle', 'Наклон, °', 'Tilt, °', -8, 8) + numberField('border', 'Рамка, px', 'Border, px', 0, 40)) +
        duo(boolField('shade', 'Виньетка', 'Vignette') + boolField('sharp', 'Резкость', 'Sharpen') + boolField('dust', 'Частицы', 'Particles') + boolField('bar', 'Прогресс в видео', 'Progress strip') + boolField('blackBars', 'Обрезать чёрные поля', 'Trim black bars') + boolField('softBars', 'Размытый фон · Весь кадр', 'Blurred background · Fit') + boolField('tracking', 'Следить за лицом · бета', 'Follow face · beta')) +
        duo(button('autocam', T('Найти вебку', 'Find camera'), 'on') + button('drawcam', T('Выделить вебку', 'Select camera'), 'on')) + button('clearFx', T('Сбросить эффекты', 'Clear effects')))
}

function textExtras() {
    fxBox(T('Оформление текста', 'Text styling'),
        textOptions6() + duo(label(T('Появление слов', 'Words'), select('fx_words', {
            plain: T('Строка', 'Line'),
            word: T('По одному', 'One at a time'),
            karaoke: T('Караоке', 'Karaoke')
        }, state.words)) + field('fx_accentWord', T('Активное слово', 'Active word'), state.accentWord, 'color')) +
        duo(button('splitWords', T('Разделить на слова', 'Split into words'), 'on') + button('fontFile', T('Выбрать шрифт', 'Custom font'), 'on')) +
        field('fx_title', T('Шаблон · {n} / {total}', 'Template · {n} / {total}'), state.title) +
        duo(boolField('autoTitle', 'Яркая фраза', 'Best phrase') + boolField('partTitle', 'Номер части', 'Part number') + numberField('titleDuration', 'Длительность, с · 0 = вся', 'Duration, s · 0 = full', 0, 180) + numberField('titleY', 'Отступ сверху, %', 'Top position, %', 5, 95)) +
        hint(T('Для Whisper используется время слов, для обычных строк — равные интервалы. Точное время можно задать в «Тексте».', 'Whisper word timestamps are preserved. Plain lines use even spacing. Edit individual timestamps in Text.')))
}

function loopExtras() {
    fxBox(T('Галерея залипалок', 'Loop gallery'),
        galleryView6() + '<div class="loopGallery">' + ['rings', 'plasma', 'tunnel'].map((k, i) => '<button data-act="loop' + i + '"><span class="loopArt ' + k + '"></span>' + [T('Кольца', 'Rings'), T('Плазма', 'Plasma'), T('Тоннель', 'Tunnel')][i] + '</button>').join('') + '</div>' +
        duo(boolField('flip', 'Основное видео снизу', 'Main video below') + boolField('hits', 'Звук ударов', 'Pulse sound')) +
        duo(numberField('loopHue', 'Сдвиг цвета', 'Hue', -180, 180) + field('fx_loopText', T('Текст на фоне', 'Loop text'), state.loopText)) +
        duo(button('logo', T('Добавить логотип', 'Add logo'), 'on') + button('noLogo', T('Убрать логотип', 'Remove logo'))) + button('own', T('Свой ролик', 'Custom video')))
}

function adBox() {
    fxBox(T('Вставки', 'Overlays'), adOptions6() + duo(button('promo', T('Выбрать вставку', 'Select overlay'), 'on') + button('noPromo', T('Удалить', 'Remove'))) +
        hint(state.promo ? T('Файл выбран', 'File selected') : 'PNG · JPG · GIF · MP4 · MOV · WEBM') +
        duo(numberField('adTime', 'Начало, с', 'Start, s', 0, 36000) + numberField('adLength', 'Длительность, с', 'Duration, s', 1, 120)) +
        duo(field('fx_adLabel', T('Пометка', 'Disclosure'), state.adLabel) + boolField('adSound', 'Звук вставки', 'Overlay audio')) +
        duo(button('findAd', T('Найти баннер · OCR / CLIP', 'Find banner · OCR / CLIP'), 'on') + button('drawblur', T('Выделить для размытия', 'Draw blur area'), 'on')))
}

function applyMask([x, y, w, h]) {
    const el = $('frame'),
        W = el.clientWidth,
        H = el.clientHeight * (state.bg ? state.split / 100 : 1),
        offset = state.flip ? el.clientHeight - H : 0
    const cover = state.fit === 'cover',
        z = cover ? state.zoom / 100 : 1
    let scale = (cover ? Math.max : Math.min)(W / video.videoWidth, H / video.videoHeight) * z
    let sw = video.videoWidth * scale,
        sh = video.videoHeight * scale
    const px = (W - sw) * (cover ? state.cx / 100 : .5) + x * sw / 100,
        py = (H - sh) * (cover ? state.cy / 100 : .5) + y * sh / 100
    const left = Math.max(0, px),
        top = Math.max(0, py),
        right = Math.min(W, px + w * sw / 100),
        bottom = Math.min(H, py + h * sh / 100)
    if (!(right > left && bottom > top)) throw Error(T('Область за пределами кадра', 'Area is outside the visible frame'))
    const full = el.clientHeight
    Object.assign(state, {
        mask: true,
        bx: 100 * left / W,
        by: 100 * (top + offset) / full,
        bw: 100 * (right - left) / W,
        bh: 100 * (bottom - top) / full
    })
}

function drawArea(cam) {
    if (!current()) return openBox()
    show(T('Выделите прямоугольник', 'Drag to select'), section('<canvas id="picker" style="width:100%;touch-action:none;cursor:crosshair"></canvas>'), 'picker', true)
    let el = $('picker');
    el.width = video.videoWidth;
    el.height = video.videoHeight
    let c = el.getContext('2d')
    c.drawImage(video, 0, 0)
    el.onpointerdown = e => {
        const b = el.getBoundingClientRect()
        const point = v => [clamp((v.clientX - b.left) / b.width, 0, 1), clamp((v.clientY - b.top) / b.height, 0, 1)]
        let [x, y] = point(e), u = x, v = y
        drag(el, e, ev => {
            [u, v] = point(ev);
            c.drawImage(video, 0, 0);
            c.strokeStyle = '#dafa55';
            c.lineWidth = el.width / 230;
            c.strokeRect(x * el.width, y * el.height, (u - x) * el.width, (v - y) * el.height)
        }, () => {
            if (Math.abs(x - u) < .04 || Math.abs(y - v) < .04) return
            let dims = [Math.min(x, u), Math.min(y, v), Math.abs(u - x), Math.abs(v - y)].map(n => Math.round(n * 100))
            if (cam) {
                state.autoCam = false;
                state.camera = true;
                [state.wx, state.wy, state.ww, state.wh] = dims
            } else {
                try {
                    applyMask(dims)
                } catch (e) {
                    return error(e)
                }
            }
            closeBox();
            size();
            controls()
        })
    }
}

function clipStyles() {
    if (!current()) return openBox()
    show(T('Оформление клипа', 'Clip style'), section('<h3>' + esc(current().name) + '</h3>' + button('pinStyle', T('Закрепить текущий стиль для клипа', 'Pin this style to clip'), 'prime') +
        button('unpinStyle', T('Вернуть общий стиль', 'Use shared style')) + button('sourceStyle', T('Привязать к исходнику', 'Assign to source'), 'on') + button('detachStyle', T('Отвязать от исходника', 'Detach source style')) + button('presets', T('Именованные пресеты', 'Named presets')) + button('cleanList', T('Убрать клипы кроме избранных', 'Remove non-favorite clips'))))
}

function initExtensions() {
    Object.assign(defaults, extras)
    state = {
        ...defaults,
        ...state
    }
    for (let k in extras)
        if (!(k in state)) state[k] = extras[k]
    loadDelivery6();
    api.gallery().then(data => gallery6 = data)
    if (adv().updates) api.update_check(true).then(v => {
        if (v !== '__VERSION__') status(v)
    }).catch(() => {})
    api.cache_report(-1).then(x => {
        if(x.broken) status(T('Повреждён черновик. Очистка приостановлена','Damaged draft. Cleanup paused')); else if (x.recovery) status(T('Есть черновик · Studio+ → Восстановить', 'Draft available · Studio+ → Recover project'))
    })
}

function rememberStyle() {
    let m = current()
    if (!m) return
    if (m.style) m.style = {
        ...state
    }
    else if (!prefs.studioPresets?.[m.name]) sharedStyle = {
        ...state
    }
}

function switchStyle(m) {
    if (!sharedStyle) sharedStyle = {
        ...state
    }
    state = {
        ...defaults,
        ...(m.style || prefs.studioPresets?.[m.name] || sharedStyle)
    }
    controls()
}

function optionsFor(m) {
    const globalStyle = current()?.style || prefs.studioPresets?.[current()?.name] ? sharedStyle || state : state
    const f = m === current() ? state : m.style || prefs.studioPresets?.[m.name] || globalStyle
    const lines = (cues[m.id] || []).filter(l => inCut(l, m))
    const best = lines.map(r => r[2]).sort((a, b) => (b.length + 25 * Number(/[!?]/.test(b))) - (a.length + 25 * Number(/[!?]/.test(a))))[0] || ''
    let parts = f.partTitle || f.title?.includes('{') ? rows.filter(x => x.id === m.id && !x.original) : []
    let title = f.autoTitle ? best.slice(0, 75) : f.title || ''
    if (f.partTitle && !f.partSeparate && !title.includes('{n}')) title += ' · {n}/{total}'
    title = title.replaceAll('{n}', Math.max(1, parts.indexOf(m) + 1)).replaceAll('{total}', Math.max(1, parts.length))
    return {
        ...f,
        id: m.id,
        partLabel: f.partTitle && f.partSeparate ? '#' + Math.max(1, parts.indexOf(m) + 1) : '',
        title: clean(title.replace(/^ · /, ''), f.censor),
        lowerText: clean(f.lowerText||'', f.censor),
        loopText: clean(f.loopText||'', f.censor),
        manualCuts: m.cuts11 || [],
        encoder: adv().encoder11 || 'auto',
        transcript8: (f.cleanFillers || f.cleanGaps) ? lines : [],
        subs: f.subs ? lines.map(([s, e, t, timing]) => [s, e, clean(t, f.censor), timing || null]) : [],
        start: m.lo,
        end: m.hi,
        camera: f.camera ? [f.wx, f.wy, f.ww, f.wh] : null,
        bg: f.bg ? gallery6[f.loopChoice] || bgId : null,
        blur: f.mask ? [f.bx, f.by, f.bw, f.bh] : null
    }
}
async function preview() {
    if (!current()) return openBox()
    if (activePage === 'fx') updateFx()
    await run(T('Тестовый рендер', 'Rendering preview'), async () => {
        let token = await api.test_render(exportOpts(current()))
        show(T('Проверка экспорта', 'Export preview'), '<video style="width:100%;max-height:65vh" src="/media/' + token + '" controls autoplay></video>')
    })
}

function splitWords() {
    const m = current();
    if (!m) return
    cues[m.id] = allCues().flatMap(line => {
        let [s, e, t] = line
        if (!inCut(line)) return [line]
        let list = t.trim().split(/\s+/)
        if (line[3]?.length === list.length) return list.map((word, i) => [...line[3][i], word])
        return list.map((w, k) => [s + (e - s) * k / list.length, s + (e - s) * (k + 1) / list.length, w])
    })
    closeBox();
    setView(2)
}
async function attach(kind) {
    let file = await api.attach(kind)
    if (!file) return
    if (kind === 'font') {
        state.fontId = file[0];
        state.font = file[1];
        const f = new FontFace(file[1], 'url(/media/' + file[0] + ')');
        await f.load();
        document.fonts.add(f);
        size()
    } else state[kind] = file[0]
    $('notice').textContent = file[1]
}
async function systemBox() {
    let info = await api.cache_report(-1)
    show(T('Система', 'System'), section(duo(btn6('encoder11',T('Кодировщик','Encoder'))+btn6('log11',T('Журнал ошибок','Error log')))+btn6('update11',T('Проверить и перезапустить','Update and restart'))+hint(info.free + ' GB · ' + T('Свободно', 'Free') + ' / ' + info.unused + ' MB · ' + T('Неиспользуемые черновики', 'Unused drafts')) +
        duo(check('notify', T('Уведомления Windows', 'Windows notifications'), adv().notify) + check('keepAwake', T('Запрет сна при экспорте', 'Keep awake on export'), adv().awake !== false) + check('updates', T('Обновлять при перезапуске', 'Update on restart'), adv().updates) + check('betaUpdates',T('Получать бета-версии','Include beta versions'),adv().beta ?? __BETA__) + check('startup', T('Запускать с Windows', 'Start with Windows'), adv().startup)) +
        label(T('Очистка кеша перед анализом', 'Clean unused draft copies before analysis'), select('autoPurge6', {
            0: T('Вручную', 'Manually'),
            7: '7 d',
            30: '30 d',
            90: '90 d'
        }, adv().purgeDays || 0)) + btn6('relocate6', T('Скопировать приложение и модели на другой диск', 'Copy app and models to another drive')) +
        label(T('После текущей очереди', 'After current queue'), select('afterQueue', {
            none: T('Ничего', 'Nothing'),
            close: T('Закрыть ClipForge', 'Quit ClipForge'),
            sleep: T('Сон', 'Sleep'),
            shutdown: T('Выключить ПК', 'Shut down')
        }, afterQueue)) +
        label(T('Язык озвучки при импорте', 'Preferred audio on import'), select('dub', {
            auto: T('Первая дорожка', 'First audio track'),
            rus: 'Русский',
            eng: 'English',
            ukr: 'Українська',
            fra: 'Français',
            deu: 'Deutsch',
            spa: 'Español',
            jpn: '日本語'
        }, adv().dub || 'auto')) +
        duo(select('purge', {
            0: T('Все неиспользуемые', 'All unused'),
            7: '7 d',
            30: '30 d',
            90: '90 d'
        }, 30) + button('purge', T('Очистить', 'Clean'))) +
        button('doctor8', T('Проверить компьютер и проект', 'Check computer and project'), 'on') +
        duo(button('report', T('Отчёт', 'Diagnostics'), 'on') + button('update', T('Обновления', 'Updates'), 'on')) + button('systemDone', T('Применить', 'Apply'), 'prime')))
}
async function systemDone() {
    if (!!adv().startup !== $('startup').checked) await api.autostart($('startup').checked)
    Object.assign(adv(), {
        purgeDays: +val('autoPurge6'),
        dub: val('dub'),
        notify: $('notify').checked,
        awake: $('keepAwake').checked,
        updates: $('updates').checked, beta: $('betaUpdates').checked,
        startup: $('startup').checked
    })
    afterQueue = val('afterQueue')
    await save();
    closeBox()
}

function checkpoint(keep = true, slot = 'recovery', analysis = null, name = '') {
    if (!rows.length && !queue.length) return
    rememberStyle();
    return api.snapshot({
        items: rows,
        slot,
        analysis,
        name,
        queue,
        cues,
        options: state,
        keep,
        background: bgId
    })
}
async function resume(slot = 'recovery') {
    if (rows.length && !confirm(T('Заменить проект черновиком?', 'Replace project with last draft?'))) return
    let data = await api.resume(slot)
    if (!data) throw Error(T('Нет черновика', 'No saved draft'))
    closeBox();
    resetProject();
    at = -1;
    plan6 = data.analysis || null;
    rows = data.items;
    queue = data.queue;
    cues = data.cues
    bgId = data.background || builtin;
    bg.src = '/media/' + bgId
    sharedStyle = {
        ...defaults,
        ...data.options
    };
    state = {
        ...sharedStyle
    };
    filter = 0;
    favorites = false
    if (rows.length) await choose(0)
    if (queue.length && !plan6) queueBox()
    return true
}
Object.assign(extraActions, {
    tools: studio,
    effects,
    captionsPlus: textExtras,
    loops: loopExtras,
    ad: adBox,
    styleClip: clipStyles,
    sample: preview,
    splitWords,
    drawcam: () => drawArea(true),
    drawblur: () => drawArea(false),
    fontFile: () => attach('font'),
    logo: () => attach('logo'),
    promo: () => attach('promo'),
    noLogo: () => {
        state.logo = '';
        loopExtras()
    },
    noPromo: () => {
        state.promo = '';
        adBox()
    },
    system: systemBox,
    systemDone,
    resume,
    doctor8: async () => {
        const d = await api.health(current()?.id || '')
        const low = d.ramGB && (d.ramGB < 12 || d.threads <= 4)
        const issues = []
        if (!d.FFmpeg) issues.push(T('Нет FFmpeg. Повторно скачайте приложение.', 'FFmpeg missing. Download ClipForge again.'))
        if (d.freeGB < 4) issues.push(T('Освободите место для временных файлов.', 'Free disk space for temporary files.'))
        if (d.audio_tracks === 0) issues.push(T('Нет аудиодорожки. Импортируйте SRT.', 'No audio. Import SRT captions.'))
        for (const [k,v] of Object.entries({face:'YuNet',ast:'AST',clip:'CLIP',e5:'E5',speech:'Whisper'}))
            if (prefs.features[k] && !d[v]) issues.push(v + T(' не найдена. Откройте настройки моделей.', ' missing. Open model settings.'))
        const message = [d.threads+' CPU · '+(d.ramGB || '?')+' GB RAM · '+d.freeGB+' GB '+T('свободно','free'),
            ...issues, low ? T('Рекомендую 720p, 30 fps и экономию памяти.', 'Recommended 720p, 30 fps and low memory mode.') :
            T('Рекомендую 1080p, 30 fps и автовыбор устройства.', 'Recommended 1080p, 30 fps and automatic device selection.')]
        show(T('Диагностика','Diagnostics'),section(message.map(x=>'<p>'+esc(x)+'</p>').join('') +
            button('auto8', T('Применить рекомендации', 'Apply recommendations'),'prime') +
            button('page-models',T('Модели','Models'))))
        extraActions.auto8 = async () => {
            adv().device = 'auto'
            adv().low = !!low
            state.quality = low ? '720' : '1080'
            state.fps60 = false
            await save()
            closeBox()
            controls()
            size()
        }
    },
    report: async () => {
        let p = await api.report(current()?.id || '');
        if (p) $('notice').textContent = p
    },
    update: async () => {
        $('notice').textContent = await api.update_check(false)
    },
    purge: async () => {
        if (confirm(T('Удалить неиспользуемые копии черновиков?', 'Remove unused draft copies?'))) {
            await api.cache_report(+val('purge'));
            systemBox()
        }
    },
    checkpoint: async () => {
        if (await checkpoint()) {
            closeBox();
            status(T('Черновик сохранён', 'Draft saved'))
        }
    },
    fxDone: () => {
        updateFx();
        closeBox();
        controls()
    },
    clearFx: () => {
        for (let k of ['angle', 'hue', 'shade', 'bar', 'dust', 'sharp', 'border', 'grain']) state[k] = extras[k];
        effects()
    },
    autocam: async () => {
        let m = current();
        if (!m) return openBox();
        let dims = await api.track_camera(m.id, m.lo, m.hi, 1, true);
        if (!dims.length) throw Error(T('Лицо не найдено', 'Face not found'));
        [state.wx, state.wy, state.ww, state.wh] = dims;
        state.camera = true;
        closeBox();
        size()
    },
    findAd: async () => {
        if (!current()) return;
        let dims = await api.banner(current().id, video.currentTime);
        if (!dims.length) throw Error(T('Баннер не найден', 'No banner found'));
        applyMask(dims);
        closeBox();
        size();
        controls()
    },
    pinStyle: () => {
        current().style = {
            ...state
        };
        closeBox()
    },
    unpinStyle: () => {
        delete current().style;
        switchStyle(current());
        size();
        closeBox()
    },
    detachStyle: () => {
        if (prefs.studioPresets) delete prefs.studioPresets[current().name]
        switchStyle(current());
        size();
        save();
        closeBox()
    },
    sourceStyle: () => {
        prefs.studioPresets ??= {};
        prefs.studioPresets[current().name] = {
            ...state
        };
        save();
        closeBox()
    },
    cleanList: () => {
        if (confirm(T('Убрать неизбранные клипы из проекта?', 'Remove non-favorite clips from this project?'))) {
            rows = rows.filter(m => m.original || m.fav);
            closeBox();
            if (rows.length) choose(0);
            else resetProject()
        }
    }
})
for (let [n, k] of ['rings', 'plasma', 'tunnel'].entries()) extraActions['loop' + n] = async () => {
    updateFx();
    state.loopChoice = '';
    bgId = await api.loop(k);
    bg.src = '/media/' + bgId;
    state.bg = true;
    closeBox();
    size();
    controls()
}


let pubService = 'telegram',
    delivery = [],
    historyLog = [],
    autoSend = null,
    nextSend = 0,
    sending = false
const pubSessions = {}

function pubBox() {
    const service = pubService,
        tg = service === 'telegram',
        yt = service === 'youtube',
        m = current()
    const auth = tg ? field('chatDest', T('Получатель', 'Recipient'), '') : '<details><summary>' + T('Вход через браузер', 'Browser login') + '</summary>' + duo(field('appKey', yt ? 'Client ID' : 'Client key') + field('appSecret', 'Client secret', '', 'password')) + hint('http://127.0.0.1:54972/callback') + button('authorizeApp', T('Войти', 'Sign in')) + '</details>'
    const more = tg ? duo(select('sendMode', {
        none: T('Разово', 'Once'),
        live: T('Все новые клипы эфира', 'All incoming live clips'),
        cuts: T('После обычной нарезки', 'After regular analysis'),
        fav: T('При добавлении в избранное', 'On favorite')
    }, 'none') + check('asFile', T('Как файл', 'As document'), false)) : yt ? duo(select('visibility', {
        private: 'Private',
        unlisted: 'Unlisted',
        public: 'Public'
    }, 'private') + field('publishTime', T('Опубликовать публично в', 'Schedule public release at'), '', 'datetime-local')) + duo(field('descr', T('Описание', 'Description')) + field('tags', T('Теги через запятую', 'Comma-separated tags'))) : '<div id="creatorPrefs">' + hint(T('По умолчанию в черновики. Проверьте аккаунт для прямой публикации.', 'Inbox by default. Check account to enable direct posting.')) + '</div>'
    show(T('Публикации', 'Publishing'), section(accountHelp11(service) + duo(select('network', {
        telegram: 'Telegram',
        youtube: 'YouTube',
        tiktok: 'TikTok'
    }, service) + field('access', 'Token', pubSessions[service] || '', 'password', 'autocomplete="off"')) + auth + (yt ? '' : button('verifyApp', T('Проверить аккаунт', 'Check account'))) + field('pubTitle', T('Заголовок · {n} номер', 'Caption · {n} number'), m?.name || '') + more + duo(select('targets', {
        selected: T('Выбранный клип', 'Selection'),
        ...(!tg && !yt ? {} : {
            marked: T('Отмеченные', 'Marked clips'),
            favorites: T('Избранное', 'Favorites'),
            all: T('Все нарезанные клипы', 'All cuts')
        })
    }, 'selected') + num('intervalSec', T('Интервал, с', 'Interval, s'), 30, 1, 86400)) + scheduleControls6(tg, yt) + button('queueShare', T('Подтвердить отправку', 'Review and send'), 'prime')) + section('<div id="postingState"></div>' + button('endShare', T('Очистить очередь и отключить автоотправку', 'Clear pending and disable automatic sends')) + hint(T('При перезапуске очередь приостановится. Токены не сохраняются. Текущая отправка завершится.', 'Transfers pause on restart. Tokens are session-only. In-progress uploads will finish.'))), 'pub', true)
    $('network').onchange = () => {
        pubService = val('network');
        pubBox()
    }
    $('access').oninput = () => {
        if ($('creatorPrefs')) $('creatorPrefs').replaceChildren()
    }
    deliveryStatus()
}

function deliveryStatus() {
    list()
    if (!$('postingState')) return
    $('postingState').textContent = [T('В очереди ', 'Pending ') + delivery.length + (sending ? ' · ↑' : '') + (autoSend ? ' · Auto → ' + autoSend.dest : ''), ...historyLog.slice(0, 8)].join('\n')
}
async function authorizeApp() {
    let key = pubService
    $('notice').textContent = T('Завершите вход в браузере', 'Complete login in the browser')
    const token = await api.login(key, val('appKey'), val('appSecret'), 54972)
    pubSessions[key] = token
    if (key === pubService && $('access')) {
        $('access').value = token;
        $('access').oninput();
        $('notice').textContent = '✓'
    }
}
async function verifyApp() {
    let service = pubService,
        token = val('access')
    let who = await api.account(service, token)
    if (!$('access') || token !== val('access') || service !== pubService) return
    if (service === 'telegram') {
        $('notice').textContent = '@' + who;
        return
    }
    $('creatorPrefs').innerHTML = hint('@' + esc(who.creator_username)) +
        select('visibility', Object.fromEntries(['', ...who.privacy_level_options].map(v => [v, v || T('В черновики', 'Inbox')])), '') +
        duo(['comment', 'duet', 'stitch'].filter(k => !who[k + '_disabled']).map(k => check('allow_' + k, k, false)).join('') + check('own', T('Свой бренд', 'Own brand'), false) + check('branded', T('Реклама партнёра', 'Paid partnership'), false))
    $('creatorPrefs').dataset.creator = who.creator_username
    $('creatorPrefs').dataset.duration = who.max_video_post_duration_sec
}

function queueShare() {
    let token = val('access'),
        service = pubService,
        dest = $('chatDest') ? val('chatDest') : '',
        mode = $('sendMode') ? val('sendMode') : 'none'
    if ($('autoY6')?.checked) mode = 'youtubeAuto'
    if (!loadedDelivery6) throw Error(T('Очередь ещё не загружена. Проверьте файлы черновиков', 'Pending transfers unavailable. Check draft files'))
    if (!token || service === 'telegram' && !/^(-?\d+|@[\w]+)$/.test(dest)) throw Error(T('Проверьте токен и получателя', 'Check token and recipient'))
    let title = val('pubTitle'),
        privacy = $('visibility') ? val('visibility') : '',
        options = {
            privacy
        },
        when = ''
    if (service === 'telegram') options.document = $('asFile').checked
    if (service === 'youtube') {
        options.description = val('descr');
        options.tags = val('tags')
        if (val('publishTime')) when = new Date(val('publishTime')).toISOString()
    }
    if (service === 'tiktok' && privacy) {
        options.direct = true;
        options.creator = $('creatorPrefs').dataset.creator
        if (!current() || current().hi - current().lo > Number($('creatorPrefs').dataset.duration)) throw Error(T('Проверьте длину клипа', 'Check clip duration'))
        for (let k of ['duet', 'comment', 'stitch']) options[k] = !!$('allow_' + k)?.checked
        for (let k of ['own', 'branded']) options[k] = $(k).checked
    }
    if (mode === 'youtubeAuto' && (privacy !== 'private' || when)) throw Error(T('Выберите приватный доступ без даты публикации', 'Select private visibility without a publication time'))
    const plan = {
        from: val('from6'),
        to: val('to6'),
        token,
        service,
        dest,
        mode,
        options,
        title,
        when,
        interval: number('intervalSec')
    }
    const clips = mode !== 'none' ? [] : val('targets') === 'selected' ? [current()].filter(Boolean) : rows.filter(x => val('targets') === 'marked' ? marked6.has(x) : val('targets') === 'favorites' ? x.fav : !x.original && !x.provisional)
    if (!clips.length && mode === 'none') throw Error(T('Выберите клипы', 'Select clips'))
    const msg = mode === 'none' ? T('Отправить клипов сейчас — ', 'Send clips now — ') + clips.length : T('Автоотправка до отключения — ', 'Auto-send until stopped — ') + (mode === 'youtubeAuto' ? T('YouTube · все новые клипы приватно', 'YouTube · all new clips privately') : $('sendMode').selectedOptions[0].text)
    if (!confirm([msg, plan.from + ' – ' + plan.to, service, dest, options.creator, when ? 'PUBLIC · ' + when : privacy, title, options.direct ? T('Подтверждаю права на музыку и соблюдение правил публикации TikTok', 'I agree to TikTok’s Music Usage Confirmation and posting requirements') : ''].filter(Boolean).join('\n'))) return
    pubSessions[service] = token
    if (mode !== 'none') autoSend = plan
    clips.forEach((m,i)=>{
        const key11 = identity11(m,plan)
        if (!unique11(key11,true)) return
        delivery.push({
        key11,
        ...plan,
        opts: exportOpts(m),
        title: title.replaceAll('{n}', i + 1)
        })
    })
    persist6();
    deliveryStatus()
}

function enqueueAuto(m, mode) {
    if (autoSend?.mode !== mode && !(autoSend?.mode === 'youtubeAuto' && mode !== 'fav')) return
    const key11=identity11(m,autoSend)
    if (!unique11(key11,false)) return
    delivery.push({
        ...autoSend,key11,
        opts: exportOpts(m),
        title: autoSend.title.replaceAll('{n}', rows.indexOf(m) + 1)
    })
    persist6();
    deliveryStatus()
}
async function sendNext() {
    if (!delivery.length || busy || sending || Date.now() < nextSend) return
    if (!loadedDelivery6 || activePage === 'transfers' || activePage === 'editTransfer') return
    const index = delivery.findIndex(inside => insideWindow6(inside))
    if (index < 0) return
    sending = true
    const task = delivery[index]
    try {
        if (task.service === 'telegram') {
            try {
                await api.account(task.service, task.token)
            } catch (e) {
                if (delivery.includes(task) && (task.retries = (task.retries || 0) + 1) < 4) {
                    task.interval = 15;
                    status(T('Повтор подключения через 15 с', 'Reconnecting in 15 s'));
                    return
                }
                throw e
            }
        }
        if (!delivery.includes(task)) return
        delivery.splice(delivery.indexOf(task), 1);
        inFlight6 = task
        await persist6();
        deliveryStatus()
        const result = await api.share(task.opts, task.service, task.token, task.title, task.dest, task.when, task.options)
        rememberSend11(task.key11)
        historyLog.unshift(new Date().toLocaleTimeString() + ' · ' + result)
        status(result)
    } catch (e) {
        if (delivery.includes(task)) delivery.splice(delivery.indexOf(task), 1)
        pausedDelivery6.push({
            ...task,
            uncertain: inFlight6 === task,
            token: undefined
        })
        const detail = (e?.message || '').split('Traceback')[0].trim()
        const safe = /^(Delivery unconfirmed\.|Отправка не подтверждена\.)/.test(detail)
        historyLog.unshift(new Date().toLocaleTimeString() + ' · ' + task.service + ' · ' + (inFlight6 !== task ? T('Не отправлено · ошибка подключения','Not sent · connection error') : safe ? detail : T('Ошибка · проверьте доставку', 'Failed · verify delivery')))
        status(historyLog[0])
    } finally {
        inFlight6 = null;
        persist6();
        sending = false;
        nextSend = Date.now() + task.interval * 1000;
        historyLog.length = Math.min(100, historyLog.length);
        deliveryStatus()
    }
}
Object.assign(extraActions, {
    pub: pubBox,
    authorizeApp,
    verifyApp,
    queueShare,
    endShare: () => {
        if (!confirm(T('Убрать все ожидающие отправки?', 'Clear all pending transfers?'))) return
        delivery = [];
        pausedDelivery6 = [];
        persist6()
        autoSend = null;
        nextSend = 0;
        for (let k in pubSessions) delete pubSessions[k];
        pubBox()
    }
})
setInterval(sendNext, 1000)
for (const name of ['dragover', 'drop']) document.addEventListener(name, e => {
    if (e.dataTransfer?.types.includes('Files')) e.preventDefault()
})

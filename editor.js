const $ = s => document.getElementById(s),
    body = document.body,
    icons = {
        "studio": "<g fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"1.8\"><rect width=\"18\" height=\"18\" x=\"3\" y=\"3\" rx=\"2\"/><path d=\"M3 9h18M9 21V9\"/></g>",
        "gallery": "<g fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"1.8\"><rect width=\"7\" height=\"7\" x=\"3\" y=\"3\" rx=\"1\"/><rect width=\"7\" height=\"7\" x=\"14\" y=\"3\" rx=\"1\"/><rect width=\"7\" height=\"7\" x=\"14\" y=\"14\" rx=\"1\"/><rect width=\"7\" height=\"7\" x=\"3\" y=\"14\" rx=\"1\"/></g>",
        "text": "<path fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"1.8\" d=\"M12 4v16M4 7V5a1 1 0 0 1 1-1h14a1 1 0 0 1 1 1v2M9 20h6\"/>",
        "moon": "<path fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"1.8\" d=\"M20.985 12.486a9 9 0 1 1-9.473-9.472c.405-.022.617.46.402.803a6 6 0 0 0 8.268 8.268c.344-.215.825-.004.803.401\"/>",
        "sun": "<g fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"1.8\"><circle cx=\"12\" cy=\"12\" r=\"4\"/><path d=\"M12 2v2m0 16v2M4.93 4.93l1.41 1.41m11.32 11.32l1.41 1.41M2 12h2m16 0h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41\"/></g>",
        "system": "<g fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"1.8\"><rect width=\"20\" height=\"14\" x=\"2\" y=\"3\" rx=\"2\"/><path d=\"M8 21h8m-4-4v4\"/></g>",
        "settings": "<g fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"1.8\"><path d=\"M14 17H5M19 7h-9\"/><circle cx=\"17\" cy=\"17\" r=\"3\"/><circle cx=\"7\" cy=\"7\" r=\"3\"/></g>",
        "upload": "<path fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"1.8\" d=\"M12 3v12m5-7l-5-5l-5 5m14 7v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4\"/>",
        "star": "<path fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"1.8\" d=\"M11.525 2.295a.53.53 0 0 1 .95 0l2.31 4.679a2.12 2.12 0 0 0 1.595 1.16l5.166.756a.53.53 0 0 1 .294.904l-3.736 3.638a2.12 2.12 0 0 0-.611 1.878l.882 5.14a.53.53 0 0 1-.771.56l-4.618-2.428a2.12 2.12 0 0 0-1.973 0L6.396 21.01a.53.53 0 0 1-.77-.56l.881-5.139a2.12 2.12 0 0 0-.611-1.879L2.16 9.795a.53.53 0 0 1 .294-.906l5.165-.755a2.12 2.12 0 0 0 1.597-1.16z\"/>",
        "game": "<path fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"1.8\" d=\"M6 11h4M8 9v4m7-1h.01M18 10h.01m-.69-5H6.68a4 4 0 0 0-3.978 3.59l-.017.152C2.604 9.416 2 14.456 2 16a3 3 0 0 0 3 3c1 0 1.5-.5 2-1l1.414-1.414A2 2 0 0 1 9.828 16h4.344a2 2 0 0 1 1.414.586L17 18c.5.5 1 1 2 1a3 3 0 0 0 3-3c0-1.545-.604-6.584-.685-7.258q-.01-.075-.017-.151A4 4 0 0 0 17.32 5\"/>",
        "laugh": "<g fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"1.8\"><circle cx=\"12\" cy=\"12\" r=\"10\"/><path d=\"M18 13a6 6 0 0 1-6 5a6 6 0 0 1-6-5zM9 9h.01M15 9h.01\"/></g>",
        "audio": "<path fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"1.8\" d=\"M2 10v3m4-7v11m4-14v18m4-13v7m4-10v13m4-8v3\"/>",
        "max": "<path fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"1.8\" d=\"M8 3H5a2 2 0 0 0-2 2v3m18 0V5a2 2 0 0 0-2-2h-3M3 16v3a2 2 0 0 0 2 2h3m8 0h3a2 2 0 0 0 2-2v-3\"/>",
        "close": "<path fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"1.8\" d=\"M18 6L6 18M6 6l12 12\"/>",
        "reset": "<g fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"1.8\"><path d=\"M3 12a9 9 0 1 0 9-9a9.75 9.75 0 0 0-6.74 2.74L3 8\"/><path d=\"M3 3v5h5\"/></g>",
        "crop": "<g fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"1.8\"><path d=\"M6 2v14a2 2 0 0 0 2 2h14\"/><path d=\"M18 22V8a2 2 0 0 0-2-2H2\"/></g>",
        "bg": "<g fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"1.8\"><rect width=\"18\" height=\"18\" x=\"3\" y=\"3\" rx=\"2\" ry=\"2\"/><circle cx=\"9\" cy=\"9\" r=\"2\"/><path d=\"m21 15l-3.086-3.086a2 2 0 0 0-2.828 0L6 21\"/></g>",
        "prev": "<path fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"1.8\" d=\"M17.971 4.285A2 2 0 0 1 21 6v12a2 2 0 0 1-3.029 1.715l-9.997-5.998a2 2 0 0 1-.003-3.432zM3 20V4\"/>",
        "next": "<path fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"1.8\" d=\"M21 4v16M6.029 4.285A2 2 0 0 0 3 6v12a2 2 0 0 0 3.029 1.715l9.997-5.998a2 2 0 0 0 .003-3.432z\"/>",
        "back": "<path fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"1.8\" d=\"m11 17l-5-5l5-5m7 10l-5-5l5-5\"/>",
        "nextSec": "<path fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"1.8\" d=\"m6 17l5-5l-5-5m7 10l5-5l-5-5\"/>",
        "play": "<path fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"1.8\" d=\"M5 5a2 2 0 0 1 3.008-1.728l11.997 6.998a2 2 0 0 1 .003 3.458l-12 7A2 2 0 0 1 5 19z\"/>",
        "pause": "<g fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"1.8\"><rect width=\"5\" height=\"18\" x=\"14\" y=\"3\" rx=\"1\"/><rect width=\"5\" height=\"18\" x=\"5\" y=\"3\" rx=\"1\"/></g>",
        "cc": "<g fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"1.8\"><rect width=\"18\" height=\"14\" x=\"3\" y=\"5\" rx=\"2\" ry=\"2\"/><path d=\"M7 15h4m4 0h2M7 11h2m4 0h4\"/></g>",
        "film": "<g fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"1.8\"><rect width=\"18\" height=\"18\" x=\"3\" y=\"3\" rx=\"2\"/><path d=\"M7 3v18M3 7.5h4M3 12h18M3 16.5h4M17 3v18m0-13.5h4m-4 9h4\"/></g>",
        "info": "<g fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"1.8\"><circle cx=\"12\" cy=\"12\" r=\"10\"/><path d=\"M12 16v-4m0-4h.01\"/></g>",
        "lock": "<g fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"1.8\"><circle cx=\"12\" cy=\"16\" r=\"1\"/><rect width=\"18\" height=\"12\" x=\"3\" y=\"10\" rx=\"2\"/><path d=\"M7 10V7a5 5 0 0 1 10 0v3\"/></g>",
        "unlock": "<g fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"1.8\"><circle cx=\"12\" cy=\"16\" r=\"1\"/><rect width=\"18\" height=\"12\" x=\"3\" y=\"10\" rx=\"2\"/><path d=\"M7 10V7a5 5 0 0 1 9.33-2.5\"/></g>",
        "cut": "<g fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"1.8\"><circle cx=\"6\" cy=\"6\" r=\"3\"/><path d=\"M8.12 8.12L12 12m8-8L8.12 15.88\"/><circle cx=\"6\" cy=\"18\" r=\"3\"/><path d=\"M14.8 14.8L20 20\"/></g>"
    }
const ico = n => '<svg viewBox="0 0 24 24" aria-hidden="true">' + icons[n] + '</svg>'
for (const [el, id] of Object.entries({
        settings: 'settings',
        export: 'upload',
        star: 'star',
        full: 'max',
        reset: 'reset',
        play: 'play',
        prev: 'prev',
        next: 'next',
        back: 'back',
        nextSec: 'nextSec',
        subtitles: 'cc',
        untrim: 'reset',
        trackA: 'film',
        trackB: 'audio',
        about: 'info',
        close: 'close',
        quick: 'settings',
        previewIcon: 'film'
    })) $(el).insertAdjacentHTML('afterbegin', ico(id))

const video = $('scene'),
    bg = $('rings'),
    builtin = bg.getAttribute('src').split('/').pop()
const en = document.documentElement.lang === 'en',
    T = (r, e) => en ? e : r
const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#39;'
} [c]))
const clamp = (v, l, h) => Math.max(l, Math.min(v, h)),
    pad = v => String(v).padStart(2, '0')

function fmt(x) {
    let v = Math.floor(Math.max(0, x || 0));
    return (v >= 3600 ? pad(Math.floor(v / 3600)) + ':' : '') + pad(Math.floor(v / 60) % 60) + ':' + pad(v % 60)
}
const stamp = x => fmt(x) + '.' + pad(Math.floor(100 * x) % 100)
const defaults = {
    shape: 'v',
    quality: '1080',
    fit: 'cover',
    zoom: 100,
    cx: 50,
    cy: 50,
    subs: true,
    cleanGaps: false,
    cleanFillers: false,
    bg: false,
    bgFit: 'contain',
    split: 62,
    font: 'Arial',
    color: '#ffffff',
    size: 7,
    stroke: 4,
    y: 78,
    title: '',
    mask: false,
    bx: 0,
    by: 0,
    bw: 25,
    bh: 15,
    safe: false,
    manual: false,
    camera: false,
    wx: 0,
    wy: 0,
    camX: 2,
    camY: 2,
    camWidth: 34,
    ww: 25,
    wh: 25,
    group: 5,
    faces: false,
    censor: false
}
let state = {
        ...defaults
    },
    api, config, prefs = {},
    layout = {},
    sessionKeys = [],
    rows = [],
    at = 0,
    cues = {},
    sheets = {},
    levels = [],
    filter = 0,
    favorites = false,
    view = 0,
    tab = 0,
    busy = false,
    bgId = builtin,
    progressTimer, stream = false,
    job = 0,
    chat = [],
    activePage = '',
    savedAt = 0,
    queue = [],
    paused = false,
    liveTimer, livePath = '',
    statusText = '',
    sortTime = false
const current = () => rows[at],
    allCues = () => cues[current()?.id] || [],
    inCut = (line, m = current()) => line[1] > m.lo && line[0] < m.hi
const select = (id, labels, value) => '<select id="' + id + '">' + Object.entries(labels).map(([v, n]) => '<option value="' + esc(v) + '" ' + (String(value) === v ? 'selected' : '') + '>' + esc(n) + '</option>').join('') + '</select>'
const label = (name, content) => '<label>' + esc(name) + content + '</label>'
const input = (id, value = '', type = 'text', extra = '') => '<input type="' + type + '" id="' + id + '" value="' + esc(value) + '" ' + extra + '>'
const field = (id, name, value = '', type = 'text', extra = '') => label(name, input(id, value, type, extra))
const num = (id, name, value, min, max, step = 1) => field(id, name, value, 'number', 'min="' + min + '" max="' + max + '" step="' + step + '"')
const val = id => $(id).value.trim(),
    number = id => clamp(Number(val(id)) || 0, Number($(id).min), Number($(id).max))
const check = (id, n, v) => '<label class="check">' + input(id, '', 'checkbox', v ? 'checked' : '') + '<b>' + esc(n) + '</b></label>'
const button = (action, n, css = '') => '<button class="' + css + '" data-act="' + action + '">' + esc(n) + '</button>'
const section = s => '<div class="block">' + s + '</div>',
    duo = s => '<div class="duo">' + s + '</div>'

function group(key, names, choice, icons = []) {
    return names.map((n, k) => '<button data-' + key + '="' + k + '" class="' + (k === choice ? 'active' : '') + '" aria-pressed="' + (k === choice) + '">' + (icons[k] ? ico(icons[k]) : '') + n + '</button>').join('')
}

function show(title, html, page = '', wide = false) {
    video.pause();
    activePage = page;
    $('modalTitle').textContent = title;
    $('content').innerHTML = html + '<p id="notice"></p>'
    $('modal').classList.toggle('wider', wide);
    if (!$('modal').open) $('modal').showModal()
}

function closeBox() {
    $('modal').close();
    activePage = ''
}

function status(t) {
    statusText = t;
    $('status').textContent = t;
    $('status').title = t
}

function error(e) {
    if(api?.log_issue) api.log_issue(/ffmpeg/i.test(e?.message||'')?'media':scanning6?'analysis':sending?'delivery':'editor').catch(()=>{})
    let text = (e?.message || String(e)).split('Traceback')[0].slice(0, 440);
    status(text);
    if ($('modal').open && $('notice')) $('notice').textContent = text;
    else show(T('Не получилось', 'Could not finish'), section('<p>' + esc(text) + '</p>'))
}

function analysisStep(n, total) {
    if (!busy || !(total > 0) || !Number.isFinite(n)) return
    const bar = $('progress').firstChild
    const percent = Math.max(parseFloat(bar.style.width) || 0, Math.min(99, 100 * n / total))
    bar.classList.remove('pending')
    bar.style.width = percent + '%'
    status(busy + ' · ' + Math.floor(percent) + '%')
}
async function run(title, fn) {
    if (busy) return
    busy = title;
    if (adv().awake !== false) api.protect_sleep(true)
    closeBox();
    video.pause();
    status(title);
    body.classList.add('busy');
    clearTimeout(progressTimer);
    const bar = $('progress').firstChild
    bar.style.width = '0%'
    bar.classList.add('pending')
    try {
        await fn();
        if (statusText.startsWith(title)) status(T('Готово', 'Ready'));
        $('progress').firstChild.style.width = '100%'
    } catch (e) {
        error(e)
    } finally {
        busy = false;
        api.protect_sleep(false)
        body.classList.remove('busy');
        bar.classList.remove('pending')
        progressTimer = setTimeout(() => bar.style.width = '0', 700)
    }
}
let saving = Promise.resolve()

function save() {
    prefs.layout4 = layout;
    prefs.manual = state.manual
    let copy = JSON.parse(JSON.stringify(prefs))
    saving = saving.catch(() => {}).then(() => api.save_config(copy));
    saving.catch(error);
    return saving
}
const media = matchMedia('(prefers-color-scheme: light)')

function theme() {
    body.classList.toggle('light', prefs.theme === 'light' || prefs.theme === 'system' && media.matches)
    $('theme').innerHTML = ico(prefs.theme === 'system' ? 'system' : body.classList.contains('light') ? 'sun' : 'moon');
    wave()
}
media.onchange = theme

function setView(k) {
    view = k;
    body.dataset.v = 'abc' [k]
    $('views').innerHTML = group('view', [T('Студия', 'Studio'), T('Отбор', 'Review'), T('Текст', 'Text')], k, ['studio', 'gallery', 'text'])
    if (k === 2) tab = 1;
    else if (!k) tab = 0
    controls();
    transcript();
    size();
    lockBtn();
    wave()
}

function newItem(id, name, duration, s = 0, e = duration, reason = '', original = true) {
    return {
        id,
        name,
        duration,
        lo: s,
        hi: e,
        a: s,
        b: e,
        reason,
        original,
        fav: false
    }
}

function kind(m) {
    let reason = m.reason.split(' ')[0]
    return ({
        game: T('Игра', 'Gaming'),
        laugh: T('Смех', 'Laughter'),
        shout: T('Крик', 'Shout'),
        hit: T('Удар', 'Impact'),
        shot: T('Выстрел', 'Gunshot'),
        scene: T('Сцена', 'Scene'),
        chat: T('Чат', 'Chat')
    })[reason] || ''
}

function cutLabel(m) {
    const label=kind(m) ? kind(m) + m.reason.slice(m.reason.indexOf(' ')) : m.reason || m.name
    return en ? label : label.replace('Игра · motion + audio','Игра · движение и звук').replace('Игра · motion','Игра · движение')
}

function list() {
    const ids = rows.map((_, k) => k).filter(k => (!favorites || rows[k].fav) && (!filter || (filter === 1 ? !rows[k].original : rows[k].original)))
    if (sortTime) ids.sort((a, b) => rows[a].name.localeCompare(rows[b].name) || rows[a].lo - rows[b].lo)
    $('count').textContent = ids.length;
    $('star').classList.toggle('gold', favorites)
    $('filters').innerHTML = group('filter', [T('Все', 'All'), T('Клипы', 'Clips'), T('Исходники', 'Sources')], filter) + '<button title="' + T('По времени', 'Chronological') + '" data-act="sort" class="' + (sortTime ? 'active' : '') + '">↕</button>'
    $('cards').innerHTML = ids.map(k => {
        let m = rows[k],
            title = cutLabel(m),
            type = m.reason.split(' ')[0]
        return '<div class="card ' + (k === at ? 'selected' : '') + '"><button class="pick" data-pick="' + k + '"><span class="thumb" id="thumb' + k + '"><time>' + fmt(m.hi - m.lo) + '</time></span><span class="meta"><b title="' + esc(title) + '">' + esc(title) + '</b><span>' + ico(['game', 'laugh'].includes(type) ? type : m.original ? 'film' : 'audio') + esc(m.original ? T('Оригинал', 'Original') : m.name) + '</span><time>' + fmt(m.lo) + ' – ' + fmt(m.hi) + '</time>' + deliveryBadge11(m) + '</span></button><button class="icon fav ' + (m.fav ? 'gold' : '') + '" title="' + T('Избранное', 'Favorite') + '" aria-pressed="' + m.fav + '" data-fav="' + k + '">' + ico('star') + '</button></div>'
    }).join('') || '<div class="empty muted">' + (rows.length ? button('all', T('Показать все', 'Show all')) : T('Добавьте видео', 'Add a video')) + '</div>'
    sheetQueue = []
    for (let k of ids) {
        let m = rows[k];
        if (sheets[keyOf(m)]) thumb(k);
        else if (!m.original || k === at || k < 8) sheetQueue.push(m)
    }
    pump()
}
const keyOf = m => m.id + '_' + m.a + '_' + m.b

function thumb(k) {
    let m = rows[k],
        el = $('thumb' + k);
    if (!m || !el || !sheets[keyOf(m)]) return;
    el.style.backgroundImage = 'url(data:image/jpeg;base64,' + sheets[keyOf(m)] + ')';
    if (k === at) $('strip').style.backgroundImage = el.style.backgroundImage
}
let sheetQueue = [],
    pumping = false
async function pump() {
    if (pumping) return;
    pumping = true
    while (sheetQueue.length) {
        let m = sheetQueue.shift(),
            key = keyOf(m)
        if (!sheets[key]) try {
            sheets[key] = await api.strip(m.id, m.a, Math.min(m.b, m.a + 90))
        } catch {}
        thumb(rows.indexOf(m))
    }
    pumping = false
}
async function choose(k) {
    if (!rows.length) return
    let token = ++job;
    video.pause();
    rememberStyle();
    at = (k + rows.length) % rows.length;
    switchStyle(current())
    let m = current()
    $('frame').hidden = false;
    $('empty').hidden = true;
    $('now').textContent = cutLabel(m)
    $('strip').style.backgroundImage = 'none';
    levels = [];
    list();
    transcript();
    size();
    wave()
    $('ruler').innerHTML = Array.from({
        length: 7
    }, (_, j) => '<span>' + fmt(m.a + (m.b - m.a) * j / 6) + '</span>').join('')
    if (video.dataset.id !== m.id) {
        video.dataset.id = m.id;
        video.src = '/media/' + m.id;
        video.load()
    }
    seek(m.lo);
    updateTrim();
    $('clipselect').value = at
    if (m.b - m.a <= 360) api.waveform(m.id, m.a, m.b).then(data => {
        if (token === job) {
            levels = data;
            wave()
        }
    }).catch(() => {})
    if (state.faces && config.face && !m.original) await face()
}

function wave() {
    let cv = $('wave'),
        c = cv.getContext('2d');
    c.clearRect(0, 0, 1800, 54);
    c.fillStyle = getComputedStyle(body).getPropertyValue('--tint')
    if (!levels.length) {
        c.fillRect(0, 26, 1800, 1);
        return
    }
    for (let j = 0; j < 450; j++) {
        let h = clamp((levels[Math.floor(j * levels.length / 450)] + 70) * .8, 1, 52);
        c.fillRect(j * 4, 27 - h / 2, 2.4, h)
    }
}

function seek(t, free = false) {
    let m = current();
    if (!m) return
    let v = clamp(t, free ? m.a : m.lo, free ? m.b : m.hi)
    video.currentTime = v
    if (bg.duration && state.bg) bg.currentTime = (v - m.lo + bg.duration * 100000) % bg.duration
    paint(v)
}

function play() {
    let m = current();
    if (!m || busy) return
    if (video.paused) {
        if (video.currentTime >= m.hi - .03 || video.currentTime < m.lo) seek(m.lo);
        video.play().catch(error)
    } else video.pause()
}

function drawCamera() {
    let canvas = $('camera');
    canvas.hidden = !state.camera
    if (!state.camera || video.readyState < 2) return
    let w = video.videoWidth / 100,
        h = video.videoHeight / 100
    const aspect = h * state.wh / (w * state.ww),
        parent = $('frame')
    const width = Math.min(state.camWidth, parent.clientHeight * 100 / Math.max(1, parent.clientWidth * aspect))
    Object.assign(canvas.style, {
        width: width + '%',
        left: (100 - width) * state.camX / 100 + '%',
        top: Math.max(0, 100 - width * parent.clientWidth * aspect / Math.max(parent.clientHeight, 1)) * state.camY / 100 + '%'
    })
    canvas.width = Math.max(2, Math.min(360, Math.round(1440 / aspect)));
    canvas.height = Math.max(2, Math.round(canvas.width * aspect))
    canvas.getContext('2d').drawImage(video, Math.min(state.wx, 100 - state.ww) * w, Math.min(state.wy, 100 - state.wh) * h, w * state.ww, h * state.wh, 0, 0, canvas.width, canvas.height)
}

function paint(t = video.currentTime) {
    drawCamera()
    let m = current();
    if (!m) return
    $('clock').textContent = stamp(t);
    $('clockTotal').textContent = ' / ' + stamp(m.hi);
    $('head').style.left = clamp((t - m.a) / (m.b - m.a) * 100, 0, 100) + '%'
    const lines = allCues()
    let low = 0,
        high = lines.length
    while (low < high) {
        let j = (low + high) >> 1;
        if (lines[j][0] <= t) low = j + 1;
        else high = j
    }
    let k = low - 1,
        row = lines[k]
    if (!row || row[1] < t) k = -1
    let text = k < 0 ? '' : clean(row[2]);
    $('lower6').hidden = !!state.lowerTime && t - m.lo > state.lowerTime
    $('part6').hidden = !!state.titleDuration && t - m.lo > state.titleDuration
    $('headline').hidden = !!state.titleDuration && t - m.lo > state.titleDuration
    if (k >= 0 && text && state.words !== 'plain') {
        let words = text.split(/\s+/),
            j = Math.min(words.length - 1, Math.floor((t - row[0]) / (row[1] - row[0]) * words.length))
        if (row[3]?.length === words.length) j = Math.max(0, row[3].findLastIndex(([a]) => a <= t))
        if (state.words === 'word') $('cap').textContent = words[j]
        else {
            $('cap').innerHTML = words.map((w, i) => j === i ? '<strong>' + esc(w) + '</strong>' : esc(w)).join(' ');
            let b = $('cap').querySelector('strong');
            if (b) b.style.color = state.accentWord
        }
    } else if ($('cap').textContent !== text || $('cap').childElementCount) $('cap').textContent = text
    if (view === 2 && $('words').dataset.active !== String(k)) {
        $('words').querySelector('.active')?.classList.remove('active');
        $('line' + k)?.classList.add('active');
        $('words').dataset.active = k
        if (!video.paused && !$('words').contains(document.activeElement)) $('line' + k)?.scrollIntoView({
            block: 'nearest'
        })
    }
}

function tick() {
    if (video.paused) return;
    let m = current();
    if (m && video.currentTime >= m.hi) {
        video.pause();
        seek(m.hi);
        return
    }
    paint();
    requestAnimationFrame(tick)
}
video.onplay = () => {
    $('play').innerHTML = ico('pause');
    if (state.bg) bg.play().catch(() => {});
    tick()
}
video.onpause = () => {
    $('play').innerHTML = ico('play');
    bg.pause();
    paint()
}
video.onloadedmetadata = () => {
    if (current()) seek(current().lo);
    size()
}
video.onseeked = () => paint()
video.onerror = () => {
    if (current()) status(T('Формат не поддержан. В меню проекта выберите конвертацию.', 'Unsupported format. Use Project → Convert.'))
}

function clean(s, censor = state.censor) {
    return censor ? s.replace(/(^|[^\p{L}])(бля[дт]\p{L}*|хуй\p{L}*|пизд\p{L}*|еба\p{L}*|fuck\p{L}*|shit)(?=$|[^\p{L}])/giu, '$1***') : s
}

function size() {
    const r = {
            v: 9 / 16,
            h: 16 / 9,
            q: 1
        } [state.shape],
        z = $('screen'),
        W = Math.max(2, Math.min(z.clientWidth, z.clientHeight * r)),
        H = W / r,
        B = state.bg ? state.split : 100
    Object.assign($('frame').style, {
        width: W + 'px',
        height: H + 'px'
    })
    let zoom = state.fit === 'cover' ? state.zoom / 100 : 1
    let scale = Math.max(W / (video.videoWidth || W), H * B / 100 / (video.videoHeight || H)) * zoom
    let vw = state.fit === 'cover' && video.videoWidth ? video.videoWidth * scale : W,
        vh = state.fit === 'cover' && video.videoHeight ? video.videoHeight * scale : H * B / 100
    Object.assign(video.style, {
        width: vw + 'px',
        height: vh + 'px',
        left: (W - vw) * state.cx / 100 + 'px',
        top: ((H * B / 100 - vh) * state.cy / 100 + (state.flip ? H * (1 - B / 100) : 0)) + 'px',
        objectFit: 'contain'
    })
    Object.assign(bg.style, {
        height: 100 - B + '%',
        top: state.flip ? '0' : 'auto',
        bottom: state.flip ? 'auto' : '0',
        filter: 'hue-rotate(' + (state.loopHue || 0) + 'deg)',
        objectFit: state.bgFit === 'stretch' ? 'fill' : state.bgFit
    })
    bg.hidden = !state.bg
    if (!state.bg) bg.pause();
    else if (!video.paused) bg.play().catch(() => {})
    let cap = $('cap'),
        scalePx = Math.min(W, H)
    cap.hidden = !state.subs;
    cap.className = '';
    Object.assign(cap.style, {
        fontFamily: state.font,
        fontSize: scalePx * .01 * state.size + 'px',
        top: state.y + '%',
        color: state.color,
        webkitTextStroke: scalePx * state.stroke / 250 + 'px #101010'
    })
    const active = current() ? optionsFor(current()) : state
    $('headline').textContent = active.title
    for (const key of ['lower', 'part']) {
        const node = $(key + '6')
        node.textContent = key === 'part' ? active.partLabel || '' : state.lowerText || ''
        Object.assign(node.style, {
            left: state[key + 'X'] + '%',
            top: state[key + 'Y'] + '%',
            fontSize: scalePx * (state[key + 'Size'] || state.titleSize || 9) / 100 + 'px'
        })
    }
    $('blurMarks6').replaceChildren()
    for (const [x, y, w, h] of state.masks || []) {
        let mark = document.createElement('span')
        Object.assign(mark.style, {
            left: x + '%',
            top: y + '%',
            width: w + '%',
            height: h + '%'
        })
        $('blurMarks6').appendChild(mark)
    }
    Object.assign($('headline').style, {
        top: (state.titleY || (B === 100 ? 75 : B)) + '%',
        left: (state.titleX ?? 50) + '%',
        fontSize: scalePx * (state.titleSize || 9) / 100 + 'px'
    })
    $('safe').hidden = !state.safe;
    $('mask').hidden = !state.mask
    Object.assign($('mask').style, {
        left: Math.min(100 - state.bw, state.bx) + '%',
        top: Math.min(100 - state.bh, state.by) + '%',
        width: state.bw + '%',
        height: state.bh + '%'
    })
    $('subtitles').classList.toggle('on', state.subs)
    let res = +state.quality;
    $('res').textContent = state.shape === 'q' ? res + ' × ' + res : state.shape === 'v' ? res + ' × ' + res * 16 / 9 : res * 16 / 9 + ' × ' + res
    paint()
}
new ResizeObserver(size).observe($('screen'))
async function face() {
    let m = current(),
        k = job;
    if (!m) return
    let meta = await api.inspect(m.id)
    let shift = await api.frame(m.id, m.lo, m.hi, meta.width, meta.height, ({
        v: 9 / 16,
        h: 16 / 9,
        q: 1
    })[state.shape] / (state.bg ? state.split / 100 : 1))
    if (k !== job) return
    if (shift) {
        state.fit = 'cover';
        [state.cx, state.cy] = shift;
        controls();
        size();
        status(T('Лицо в центре', 'Face centered'))
    } else status(T('Лицо не найдено', 'No face found'))
}

function updateTrim() {
    let m = current()
    $('toolsTrim').hidden = !state.manual || !m
    $('begin').firstChild.hidden = $('end').firstChild.hidden = !state.manual
    $('untrim').innerHTML = ico('cut');
    $('untrim').classList.toggle('on', state.manual)
    if (!m) return
    $('begin').style.width = (m.lo - m.a) * 100 / (m.b - m.a) + '%';
    $('end').style.width = (m.b - m.hi) * 100 / (m.b - m.a) + '%'
    $('toolsTrim').innerHTML = '<small class="mono">' + stamp(m.lo) + ' – ' + stamp(m.hi) + '</small>' + button('bounds', T('Точно', 'Adjust'))
}

function trim(edge, v) {
    let m = current();
    if (!m) return
    m.edited = true
    let min = Math.min(.2, m.b - m.a)
    if (edge === 'begin') {
        m.lo = clamp(v, m.a, m.hi - min);
        seek(m.lo)
    } else if (edge === 'end') {
        m.hi = clamp(v, m.lo + min, m.b);
        seek(m.hi)
    } else seek(v)
    updateTrim()
}

function drag(el, e, move, end = () => {}) {
    e.preventDefault();
    el.setPointerCapture(e.pointerId)
    el.onpointermove = move;
    el.onlostpointercapture = () => {
        el.onpointermove = null;
        el.onlostpointercapture = null;
        end()
    }
}
$('track').onpointerdown = e => {
    let m = current();
    if (!m || busy || e.button) return;
    video.pause();
    let el = $('track'),
        rect = el.getBoundingClientRect(),
        edge = state.manual && e.target.closest('.edge')?.id
    const value = x => m.a + (x - rect.left) / rect.width * (m.b - m.a),
        from = value(e.clientX),
        lo = m.lo,
        hi = m.hi,
        moving = state.manual && e.shiftKey && !edge
    if (!moving) trim(edge, from)
    drag(el, e, ev => {
        if (!moving) {
            trim(edge, value(ev.clientX));
            return
        }
        let delta = clamp(value(ev.clientX) - from, m.a - lo, m.b - hi);
        m.lo = lo + delta;
        m.hi = hi + delta;
        seek(m.lo);
        updateTrim()
    }, () => {
        list();
        transcript()
    })
}


function sw(k, n) {
    return '<button class="switch ' + (state[k] ? 'yes' : '') + '" role="switch" aria-checked="' + !!state[k] + '" data-sw="' + k + '">' + n + '</button>'
}

function range(k, n, l, h) {
    return '<label class="range"><span class="row spread">' + n + '<output>' + state[k] + '%</output></span><input type="range" min="' + l + '" max="' + h + '" value="' + state[k] + '" data-range="' + k + '" style="--n:' + ((state[k] - l) / (h - l) * 100) + '%"></label>'
}

function blocks() {
    const b = {}
    if (tab === 0) {
        b.format = '<h3>' + T('Формат видео', 'Aspect ratio') + '</h3><div class="formats">' + group('ratio', ['<i class="shape"></i>9:16', '<i class="shape wide"></i>16:9', '<i class="shape square"></i>1:1'], 'vhq'.indexOf(state.shape)) + '</div>' + select('opt_fit', {
            cover: T('Заполнить', 'Fill'),
            contain: T('Весь кадр', 'Fit entire frame')
        }, state.fit)
        b.crop = (state.fit === 'cover' ? range('zoom', T('Масштаб', 'Scale'), 100, 200) + range('cx', T('По горизонтали', 'Horizontal'), 0, 100) + range('cy', T('По вертикали', 'Vertical'), 0, 100) : '') + (prefs.features.face && config.face ? sw('faces', T('Центрировать лица', 'Center faces')) + button('face', T('Найти лицо', 'Detect face'), 'on') : '')
        b.layers = sw('subs', T('Субтитры', 'Captions')) + sw('bg', T('Залипалка', 'Loop video')) + sw('manual', T('Ручная обрезка', 'Manual trim')) + sw('safe', T('Безопасная зона', 'Safe guides'))
        b.camera = sw('camera', T('Вебка из кадра', 'Camera overlay')) + (state.camera ? range('wx', 'X', 0, 95) + range('wy', 'Y', 0, 95) + range('ww', T('Ширина', 'Width'), 5, 100) + range('wh', T('Высота', 'Height'), 5, 100) + range('camX', T('Позиция X', 'Output X'), 0, 100) + range('camY', T('Позиция Y', 'Output Y'), 0, 100) + range('camWidth', T('Размер вебки', 'Camera size'), 8, 100) : '')
        b.tools = button('presets', T('Мои пресеты', 'My presets'), 'on') + button('bounds', T('Границы клипа', 'Clip boundaries'))
    } else if (tab === 1) {
        b.sub = sw('subs', T('Показывать субтитры', 'Show captions')) + button('speech', T('Распознать речь', 'Transcribe'), 'on') + button('edit', T('Править текст', 'Edit transcript'))
        b.style = select('opt_font', Object.fromEntries(['Arial', 'Segoe UI', 'Verdana', 'Impact'].map(s => [s, s])), state.font) + input('opt_color', state.color, 'color') + range('size', T('Размер', 'Size'), 3, 15) + range('stroke', T('Обводка', 'Stroke'), 0, 10) + range('y', T('Сверху', 'From top'), 6, 94) + sw('censor', T('Скрывать мат', 'Mask profanity'))
        b.title = field('opt_title', T('Заголовок', 'Title'), state.title, 'text', 'maxlength="100"')
    } else {
        b.background = sw('bg', T('Залипалка снизу', 'Loop below')) + button('builtin', T('Неоновые кольца', 'Neon rings'), bgId === builtin ? 'on' : '') + button('own', T('Своё видео', 'Custom video'), bgId !== builtin ? 'on' : '') + select('opt_bgFit', {
            contain: T('Целиком', 'Fit entire video'),
            stretch: T('Растянуть', 'Stretch'),
            cover: T('Заполнить', 'Fill')
        }, state.bgFit) + range('split', T('Доля основного видео', 'Main video'), 30, 80)
        b.mask = sw('mask', T('Размыть область', 'Blur region')) + (state.mask ? range('bx', 'X', 0, 95) + range('by', 'Y', 0, 95) + range('bw', T('Ширина', 'Width'), 5, 100) + range('bh', T('Высота', 'Height'), 5, 100) : '')
    }
    b.ext = button(['effects', 'captionsPlus', 'loops'][tab], [T('Кадр и эффекты', 'Framing and effects'), T('Караоке и заголовки', 'Karaoke and titles'), T('Галерея залипалок', 'Loop gallery')][tab], 'on')
    return b
}
let streams = new Map()

function controls() {
    $('tabs').innerHTML = group('tab', [T('Кадр', 'Frame'), T('Текст', 'Text'), T('Фон', 'Layers')], tab, ['crop', 'text', 'bg'])
    let content = blocks()
    let left = '',
        right = ''
    const names = Object.keys(content).sort((a, b) => (layout.order?.indexOf(a) ?? 0) - (layout.order?.indexOf(b) ?? 0))
    for (let k of names) {
        if (!content[k]) continue
        let other = !!layout.left?.includes(k) && view === 0,
            dim = layout.sizes?.[k]
        let grip = prefs.locked || view !== 0 ? '' : '<div class="dragbar" data-grab="' + k + '">⠿　' + T('Переместить', 'Move') + '<button data-move="' + k + '">' + (other ? '→' : '←') + '</button></div>'
        let html = '<div class="block" data-block="' + k + '" ' + (dim && view === 0 ? 'style="width:' + Number(dim[0]) + 'px;height:' + Number(dim[1]) + 'px;overflow:auto"' : '') + '>' + grip + content[k] + '</div>'
        if (other) left += html;
        else right += html
    }
    $('panel').innerHTML = right;
    $('extras').innerHTML = left
    if (activePage === 'quick' && $('modal').open) {
        $('panel').innerHTML = '';
        $('content').innerHTML = '<div class="tabs">' + $('tabs').innerHTML + '</div>' + right + '<p id="notice"></p>'
    }
    updateTrim()
}

function lockBtn() {
    $('lock').hidden = view !== 0;
    body.classList.toggle('locked', prefs.locked)
    $('lock').innerHTML = ico(prefs.locked ? 'lock' : 'unlock') + (prefs.locked ? T('Панели закреплены', 'Panels locked') : T('Закрепить', 'Lock panels'))
    $('extras').dataset.hint = T('Перетащите блок сюда', 'Drop a section here')
}

function layoutNow() {
    for (let [side, key, other] of [
            ['left', 'list', 'right'],
            ['right', 'inspect', 'left']
        ]) {
        body.style.removeProperty('--' + side)
        if (layout[side + 'Width'] && innerWidth > 920) body.style.setProperty('--' + side, clamp(layout[side + 'Width'], 235, Math.min(innerWidth * .36, 450)) + 'px')
    }
    if (layout.height)
        for (let node of [$('strip'), $('trackA')]) node.style.height = clamp(layout.height, 28, Math.min(164, innerHeight * .2)) + 'px'
}

function moveBlock(k, left, before) {
    layout.left = (layout.left || []).filter(n => n !== k)
    if (left) layout.left.push(k)
    let order = [...new Set([...(layout.order || []), ...Object.keys(blocks())])].filter(n => n !== k)
    if (before && order.includes(before)) order.splice(order.indexOf(before), 0, k);
    else order.push(k)
    layout.order = order;
    controls();
    save()
}
document.addEventListener('pointerdown', e => {
    let target = e.target.closest('.dragbar')
    if (!target || e.target.closest('button') || prefs.locked || e.button) return
    let drop = null,
        child = null,
        k = target.dataset.grab

    function clear() {
        document.querySelectorAll('.drop').forEach(el => el.classList.remove('drop'))
    }
    target.classList.add('dragging')
    drag(target, e, ev => {
        clear();
        let hit = document.elementFromPoint(ev.clientX, ev.clientY)
        drop = hit?.closest('#list,#inspect');
        child = hit?.closest('[data-block]');
        (child || drop)?.classList.add('drop')
    }, () => {
        clear();
        target.classList.remove('dragging');
        if (drop && child?.dataset.block !== k) moveBlock(k, drop.id === 'list', child?.dataset.block)
    })
})
document.addEventListener('pointerup', e => {
    if (prefs.locked || view !== 0) return
    let changed = false
    document.querySelectorAll('.dock .block').forEach(el => {
        if (el.style.width && el.style.height) {
            layout.sizes ??= {};
            layout.sizes[el.dataset.block] = [el.offsetWidth, el.offsetHeight];
            changed = true
        }
    })
    if (changed) save()
})
for (let g of document.querySelectorAll('.grip')) g.onpointerdown = e => {
    if (prefs.locked || view !== 0) return
    let side = g.dataset.side
    drag(g, e, ev => {
        layout[side + 'Width'] = side === 'right' ? innerWidth - ev.clientX : ev.clientX;
        layoutNow()
    }, save)
}
$('heightGrip').onpointerdown = e => {
    if (prefs.locked) return
    let h = $('strip').offsetHeight;
    drag(e.currentTarget, e, ev => {
        layout.height = h + e.clientY - ev.clientY;
        layoutNow()
    }, save)
}
$('corner').onpointerdown = e => {
    let w = outerWidth,
        h = outerHeight,
        t = 0
    drag(e.currentTarget, e, ev => {
        if (Date.now() - t > 20) {
            api.resize_frame(w + ev.screenX - e.screenX, h + ev.screenY - e.screenY);
            t = Date.now()
        }
    })
}
window.addEventListener('resize', layoutNow)

function transcript() {
    $('clipselect').innerHTML = rows.map((m, k) => '<option value="' + k + '" ' + (k === at ? 'selected' : '') + '>' + esc(cutLabel(m)) + '</option>').join('')
    if (view !== 2) return
    let html = ''
    allCues().forEach(([s, e, t], j) => {
        if (inCut([s, e])) html += '<div class="phrase" id="line' + j + '"><button data-seek="' + j + '">' + fmt(s) + '</button><input type="text" data-line="' + j + '" value="' + esc(t) + '"><button data-time="' + j + '">⋯</button></div>'
    })
    $('words').innerHTML = html || button('speech', T('Добавить субтитры', 'Add captions'), 'on')
    $('words').dataset.active = '';
    paint()
}

function cueEdit(k) {
    let line = allCues()[k] || [Math.min(current().hi - .1, video.currentTime), Math.min(current().hi, video.currentTime + 3), '']
    show(T('Реплика', 'Caption'), section((k>=0?btn6('wordLine11',T('Править слова','Edit words')):'') + field('phrase', T('Текст', 'Text'), line[2]) + duo(num('from', T('Начало, с', 'Start, s'), line[0], 0, current().duration, .01) + num('to', T('Конец, с', 'End, s'), line[1], 0, current().duration, .01)) + button('lineSave', T('Сохранить', 'Save'), 'prime') + (k >= 0 ? button('lineDel', T('Удалить', 'Delete')) : '')))
    extraActions.wordLine11=()=>words11(k)
    $('phrase').dataset.k = k
}

function lineSave(remove) {
    let m = current(),
        k = +$('phrase').dataset.k,
        a = number('from'),
        b = number('to'),
        text = val('phrase')
    if (!remove && (!text || b <= a)) throw Error(T('Проверьте текст и время', 'Check text and times'))
    const lines = allCues().filter((_, j) => j !== k)
    if (!remove) {
        const original = allCues()[k]
        lines.push(original?.[3] && original[0] === a && original[1] === b && original[3].length === text.split(/\s+/).length ? [a, b, text, original[3]] : [a, b, text])
    }
    cues[m.id] = lines.sort((a, b) => a[0] - b[0])
    closeBox();
    transcript();
    paint()
}

function captionBox() {
    if (!current()) return openBox()
    show(T('Субтитры', 'Subtitles'), section(
        label(T('Распознавание', 'Recognition'), select('recognizer', {
            local: 'Whisper · ' + (config.speech ? T('локально', 'local') : T('нужна модель', 'model required')),
            cloud: 'API · ' + (profile()?.name || '—')
        }, prefs.speech === 'cloud' ? 'cloud' : 'local')) +
        duo(label(T('Язык речи', 'Speech language'), select('lang', {
            '': T('Авто', 'Auto'),
            ru: 'Русский',
            en: 'English',
            de: 'Deutsch',
            es: 'Español',
            fr: 'Français',
            uk: 'Українська',
            ja: '日本語'
        }, prefs.lang || '')) + num('group', T('Слов в строке', 'Words per cue'), state.group, 1, 16)) +
        button('transcribe', T('Распознать выделение', 'Transcribe selection'), 'prime') +
        duo(button('srtIn', T('Открыть SRT', 'Open SRT'), 'on') + button('srtOut', T('Сохранить SRT', 'Save SRT'), 'on')) +
        duo(button('addLine', T('Новая реплика', 'New caption')) + button('edit', T('Редактор текста', 'Edit text'))) +
        duo(button('model', T('Папка Whisper', 'Whisper folder')) + button('release', T('Освободить память', 'Free memory'))) + button('providers', T('Провайдеры', 'Providers'))))
}
const profile = () => prefs.profiles[prefs.selected]

function confirmCloud(data) {
    if (!profile() || !sessionKeys[prefs.selected]) {
        settingsBox('providers');
        return false
    }
    return confirm(data + ' → ' + new URL(profile().url).hostname + '?')
}
async function transcribe() {
    let m = current(),
        cloud = val('recognizer') === 'cloud',
        lang = val('lang'),
        n = number('group')
    if (cloud && !confirmCloud(T('Отправить аудио', 'Send audio'))) return
    if (!cloud && (!prefs.features.speech || !config.speech)) return settingsBox('models')
    let old = allCues()
    if (old.some(line => inCut(line)) && !confirm(T('Заменить реплики в выделении?', 'Replace captions in the selection?'))) return
    state.group = n;
    prefs.speech = cloud ? 'cloud' : 'local';
    prefs.lang = lang;
    save()
    await run(T('Распознаю речь', 'Transcribing'), async () => {
        let words = []
        for (let a = m.lo; a < m.hi; a += 420) {
            const b = Math.min(a + 420, m.hi)
            const chunk = cloud ? await api.transcribe(m.id, a, b, lang, sessionKeys[prefs.selected], profile()) : await api.offline(m.id, a, b, lang)
            words.push(...chunk);
            analysisStep(b - m.lo, m.hi - m.lo)
        }
        if (!words.length) throw Error(T('Речь не найдена', 'No speech detected'))
        let lines = [],
            count = 0
        for (let [s, e, t] of words) {
            let last = lines.at(-1)
            if (!last || count >= n || s - last[1] > .6 || /[?!。.]$/.test(last[2])) {
                lines.push([s, e, t, [
                    [s, e]
                ]]);
                count = 1
            } else {
                last[1] = e;
                last[2] += ' ' + t;
                last[3].push([s, e]);
                count++
            }
        }
        cues[m.id] = old.filter(line => !inCut(line, m)).concat(lines).sort((a, b) => a[0] - b[0]);
        state.subs = true;
        setView(2);
        seek(m.lo)
    })
}

function srtTime(t) {
    let ms = Math.round(t * 1000);
    return pad(Math.floor(ms / 3600000)) + ':' + pad(Math.floor(ms / 60000) % 60) + ':' + pad(Math.floor(ms / 1000) % 60) + ',' + String(ms % 1000).padStart(3, '0')
}

function parseTime(t) {
    return t.replace(',', '.').split(':').reduce((s, v) => s * 60 + Number(v), 0)
}
$('srt').onchange = async e => {
    try {
        let file = e.target.files[0];
        if (!file) return
        let data = await file.text();
        e.target.value = ''
        let lines = []
        for (let part of data.trim().split(/\r?\n\s*\r?\n/)) {
            let m = part.match(/(\d+:\d+:\d+[,.]\d+)\s*-->\s*(\d+:\d+:\d+[,.]\d+)[^\n]*\n([\s\S]+)/)
            if (m && parseTime(m[2]) > parseTime(m[1])) lines.push([parseTime(m[1]), parseTime(m[2]), m[3].trim()])
        }
        if (!lines.length) throw Error(T('Не удалось прочитать SRT', 'Invalid SRT'))
        if (allCues().length && !confirm(T('Заменить субтитры?', 'Replace subtitles?'))) return
        cues[current().id] = lines.sort((a, b) => a[0] - b[0]);
        closeBox();
        state.subs = true;
        setView(2)
    } catch (e) {
        error(e)
    }
}
async function srtOut() {
    let m = current(), opts=optionsFor(m)
    const result = await api.cut_timeline({...opts,subs:allCues().filter(l=>inCut(l,m))})
    const text=result.subs.map(([s,e,t],j)=>(j+1)+'\r\n'+srtTime(s)+' --> '+srtTime(e)+'\r\n'+clean(t)+'\r\n').join('\r\n')
    if (!text) throw Error(T('Нет реплик в клипе', 'No captions in clip'))
    let p = await api.save_srt(text);
    if (p) {
        status(p);
        closeBox()
    }
}


function openBox() {
    show(T('Добавить в проект', 'Add to project'), section(
        duo(btn6('videoStart11',T('Видео','Video'))+btn6('filmStart11',T('Кино','Film'))+btn6('broadcast',T('Эфир','Live'))) +
        button('file', T('Открыть файл', 'Open file'), 'prime') + duo(button('link', T('По ссылке', 'From link'), 'on') + button('episodes', T('Папка с сериями', 'Episode folder'), 'on')) +
        duo(btn6('shelf6', T('Черновики','Drafts')) + button('load', T('Загрузить проект', 'Load project')))))
}

function project() {
    show(T('Проект', 'Project'), section(duo(button('saveProject', T('Сохранить проект', 'Save project'), 'on') + button('load', T('Открыть проект', 'Open project'), 'on')) +
        (current()?.sourceUrl11 ? btn6('source11',T('Перейти к моменту','Open source moment')):'') +
        (current() ? button('audio', T('Выбрать озвучку / конвертировать', 'Audio track / convert')) + button('remove', T('Убрать из проекта', 'Remove from project')) + button('resetProject', T('Начать заново', 'New project')) : '') +
        button('resetLayout', T('Сбросить панели', 'Reset panels')) + button('settings', T('Первичная настройка', 'Setup'))))
}
async function ingest(data) {
    if (!data) return
    await run(T('Открываю видео', 'Opening video'), async () => {
        let start = rows.length,
            failed = 0
        for (let [id, name] of data) {
            try {
                let meta = await api.inspect(id);
                if (!(meta.duration > .1)) throw Error('duration')
                let m = newItem(id, name, meta.duration);
                m.proxy = meta.proxy
                const preferred = adv().dub || 'auto'
                const track = preferred === 'auto' ? -1 : meta.tracks.findIndex(t => t.toLowerCase().split(' ')[0] === preferred)
                if (track > 0 || track === 0 && meta.proxy || data.length === 1 && meta.proxy && confirm(T('Для просмотра создать временный MP4?', 'Create temporary MP4 for preview?'))) {
                    m.id = await api.prepare(id, Math.max(0, track));
                    m.proxy = false
                }
                rows.push(m)
            } catch {
                failed++
            }
        }
        if (rows.length > start) {
            filter = 0;
            favorites = false;
            await choose(start)
        }
        status(T('Добавлено ', 'Added ') + (rows.length - start) + (failed ? T(' · Пропущено ', ' · Skipped ') + failed : ''))
    })
}
async function audioBox() {
    let m = current(),
        info = await api.inspect(m.id)
    show(T('Озвучка', 'Audio track'), section(label(T('Дорожка', 'Track'), select('audioTrack', info.tracks.length ? info.tracks : ['—'], 0)) + '<p>' + T('Создаст отдельный временный MP4. Исходный файл сохранится.', 'Creates a temporary MP4. The original stays unchanged.') + '</p>' + button('convert', T('Конвертировать', 'Convert'), 'prime')))
}
const types = () => ({
    peaks: T('Лучшие моменты', 'Highlights'),
    clip: T('CLIP · описание сцены', 'CLIP · visual search'),
    e5: T('E5 · смысл реплик', 'E5 · dialogue meaning'),
    category: T('Кино · по типу сцены', 'Film · by category'),
    movie: T('Кино · смена сцен', 'Film · scene changes'),
    parts: T('По длительности', 'By duration'),
    count: T('По числу частей', 'By part count')
})
const events = () => ({
    laugh: T('Смех', 'Laughter'),
    shout: T('Крики', 'Shouts'),
    game: T('Игра', 'Gaming'),
    shot: T('Выстрелы', 'Shots'),
    hit: T('Удары', 'Hits')
})

function findBox(profile='') {
    if (!current()) return openBox()
    let m = current(),
        f = profile ? adv()[profile] || {mode:profile==='film11'?'category':'peaks'} : prefs.search || {}
    show(T('Поиск и нарезка', 'Find and split'), section(
        duo(label(T('Режим', 'Mode'), select('mode', types(), f.mode || 'peaks')) + label(T('Область', 'Scope'), select('scope', {
            cut: T('Выбранный клип', 'Selection'),
            source: T('Весь файл', 'Entire file'),
            series: T('Все исходники', 'All sources'),
            picked: T('Выбранные серии', 'Selected episodes')
        }, 'cut'))) +
        duo(num('seconds', T('Длина, с', 'Length, s'), f.seconds || 30, 4, 180) + num('limit', T('Клипов на файл', 'Clips per file'), f.limit || 6, 1, 250)) +
        searchExtras(f) + search6(f) + '<div id="peakOpts">' + check('gameMotion11',T('Игры · искать всплески движения и звука','Games · detect motion and audio bursts'),!!f.gameVision) + duo(num('before', T('До события, %', 'Before event, %'), typeof f.before === "number" ? Math.round(f.before * 100) : 58, 0, 95) + num('gap', T('Интервал, с', 'Spacing, s'), f.gap || 0, 0, 3600)) +

        '<details><summary>' + T('Звук, чат и точность', 'Sounds, chat and accuracy') + '</summary>' +
        duo(num('rise', T('Всплески', 'Peaks'), f.rise ?? 2, 0, 10) + num('volumeW', T('Громкость', 'Volume'), f.volume ?? 1, 0, 10) + num('talk', T('Реплики', 'Speech'), f.speech ?? 2, 0, 10) + num('threshold', T('Порог AST, %', 'AST threshold, %'), (f.threshold ?? .12) * 100, 1, 99)) +
        (prefs.features.ast && config.ast ? duo(Object.entries(events()).map(([k, n]) => num(k, n, f[k] ?? 1, 0, 10)).join('')) + check('deep', T('Анализ всей записи', 'Full recording scan'), f.deep) : button('models', T('Подключить AST', 'Enable AST'))) +
        duo(button('importChat', T('Таймкоды чата', 'Chat timestamps') + ' · ' + chat.length, 'on') + num('delay', T('Сдвиг чата, с', 'Chat offset, s'), -5, -120, 120)) + '<small>TXT / CSV · HH:MM:SS</small></details></div>' +
        '<div id="movieOpts">' + num('sensitivity', T('Порог смены сцены, %', 'Scene threshold, %'), 28, 5, 95) + button('audio', T('Выбрать озвучку', 'Choose audio track')) + '</div>' +
        check('exclude', T('Исключить найденные моменты', 'Exclude previous matches'), true) +
        button('detect', T('Найти офлайн', 'Find offline'), 'prime') + duo(button('ai', T('Поиск через API', 'AI search'), 'on') + button('speech', T('Создать субтитры', 'Transcribe'), 'on'))), 'find', true)
    $('mode').onchange = () => {
        $('genres6').hidden = val('mode') !== 'category';
        $('movieOpts').hidden = val('mode') !== 'movie';
        $('peakOpts').hidden = val('mode') !== 'peaks'
    }
    $('mode').onchange()
}
$('chat').onchange = async e => {
    const f = e.target.files[0];
    if (!f) return
    chat = (await f.text()).split(/\r?\n/).map(s => s.match(/\b\d{1,3}:\d\d:\d\d\b/)?.[0]).filter(Boolean).map(parseTime)
    e.target.value = '';
    $('notice').textContent = T('Сообщений ', 'Messages ') + chat.length
}
async function detect() {
    let f = {
        mode: val('mode'),
        seconds: number('seconds'),
        limit: number('limit'),
        before: number('before') / 100,
        gap: number('gap'),
        rise: number('rise'),
        volume: number('volumeW'),
        speech: number('talk'),
        threshold: number('threshold') / 100,
        deep: !!$('deep')?.checked,
        sensitivity: number('sensitivity') / 100
    }
    for (let k in events()) f[k] = $(k) ? number(k) : 0
    fetchOptions(f);
    setSearch6(f);
    adv()[['movie','category'].includes(f.mode)?'film11':'video11'] = f
    prefs.search = f;
    save()
    let extra = {
            chat,
            delay: number('delay'),
            keywords: val('keywords')
        },
        exclude = $('exclude').checked
    if (!['peaks', 'clip', 'e5'].includes(f.mode)) extra.keywords = ''
    let scope = val('scope'),
        targets = scope === 'series' ? rows.filter(m => m.original) : [current()]
    if (scope === 'picked') targets = rows.filter(m => m.original && chosen6.has(m.id))
    if (!targets.length) return series6()
    return process6(makePlan6(f, extra, scope, exclude, targets))
}

function shareBox() {
    show(T('Отправить клип', 'Share clip'), section(select('service', {
            telegram: 'Telegram',
            youtube: 'YouTube · ' + T('приватное', 'private'),
            tiktok: 'TikTok · ' + T('черновик', 'draft')
        }, 'telegram') +
        field('shareTitle', T('Название', 'Title'), cutLabel(current())) + field('chatID', 'Telegram chat ID') + field('when', T('Запланировать публикацию YouTube (необязательно)', 'Schedule YouTube publication (optional)'), '', 'datetime-local') +
        field('shareKey', T('Токен бота или OAuth', 'Bot or OAuth token'), '', 'password', 'autocomplete="off"') + '<p>' + T('Укажите собственный токен. Для TikTok завершите публикацию в приложении.', 'Use your own token. Finish posting TikTok drafts in TikTok.') + '</p>' +
        button('send', T('Подтвердить отправку', 'Review upload'), 'prime')))
    $('service').onchange = () => {
        $('chatID').parentElement.hidden = val('service') !== 'telegram';
        $('when').parentElement.hidden = val('service') !== 'youtube';
        $('shareKey').value = ''
    }
    $('service').onchange()
}
async function sendClip() {
    let service = val('service'),
        title = val('shareTitle'),
        recipient = val('chatID'),
        token = val('shareKey'),
        when = service === 'youtube' && val('when') ? new Date(val('when')).toISOString() : ''
    if (!token) throw Error('Token required')
    if (!confirm(T('Отправить выбранный клип в ', 'Send this clip to ') + service + ' ' + (service === 'telegram' ? recipient : when ? T('Публично ', 'Public at ') + val('when') : T('без публикации', 'without publishing')) + '?')) return
    const key=identity11(current(),{service,dest:recipient})
    if (!unique11(key,true)) return
    await run(T('Отправляю', 'Uploading'), async () => {
        const opts=exportOpts(current())
        try {
            status(await api.share(opts, service, token, title, recipient, when))
            rememberSend11(key)
        } catch(e) {
            pausedDelivery6.push({key11:key,service,dest:recipient,when,opts,title,options:{},interval:30,uncertain:true})
            throw e
        } finally { persist6(); list() }
    })
}

function broadcastBox() {
    show(T('Прямой эфир', 'Live stream'), section(Array.from(streams, ([id, x]) => '<p>' + esc(x.path + ' · ' + x.state) + '</p><button class="on" data-stop="' + id + '">' + T('Остановить запись', 'Stop recording') + '</button>').join('') +
        '<p>' + T('Доступные трансляции Twitch, Kick, YouTube, VK, TikTok или HTTPS .m3u8. Записи останутся в папке экспорта.', 'Public Twitch, Kick, YouTube, VK, TikTok or HTTPS .m3u8. Recordings stay in your output folder.') + '</p>' +
        field('url', T('Ссылка на эфир', 'Stream URL'), '', 'url') +
        button('probe9',T('Проверить без записи','Check without recording'),'on') +
        '<p id="probeResult9" role="status"></p>' +
        duo(num('interval', T('Размер части, с', 'Segment, s'), adv().stream11?.interval||60, 15, 300) + num('minutes', T('Лимит, мин', 'Limit, min'), adv().stream11?.minutes||60, 1, 720)) +
        archiveButton11() + monitorPanel() + '<details><summary>Twitch IRC · ' + T('чат', 'chat') + '</summary>' + field('login', 'Twitch login') + field('channel', T('Канал · авто из Twitch URL', 'Channel · auto from Twitch URL')) + field('ircKey', 'OAuth · chat:read', '', 'password', 'autocomplete="off"') + '</details>' + check('autoStream', T('Искать моменты после каждой части', 'Scan each completed segment'), false) + button('record', T('Начать запись', 'Start recording'), 'prime')) + button('folder', T('Открыть папку', 'Open folder')), 'live')
}
async function pollStream(id) {
    try {
        let result = await api.stream_status(id),
            start = rows.length
        streams.get(id).state = liveLabel(result.error || result.status) + ' ' + result.chat
        if (addSession6(id, result)) {
            if (!start) await choose(0);
            else {
                list();
                transcript()
            }
        }
        const message = liveLabel(result.error || result.status)
        if (!busy || result.error) status(message + (result.folder ? ' · ' + result.folder : ''))
        if (result.status === 'done' && result.error) {
            historyLog.unshift(new Date().toLocaleTimeString() + ' · ' + message + ' · ' + result.folder)
            historyLog.length = Math.min(historyLog.length,100)
        }
        if (result.status === 'done') {
            const finishedURL=streams.get(id)?.url
            if (finishedURL && /^https:\/\/(?:www\.)?(?:kick\.com|twitch\.tv)\/[\w-]+\/?$/i.test(finishedURL)) {
                lastArchive11=finishedURL
                if (!busy) status(message+T(' · Эфиры → Добрать запись',' · Live → Recover replay'))
            }
            streams.delete(id);
            stream = !!streams.size;
            $('broadcast').classList.toggle('live', stream);
            if (activePage === 'live' && !val('url')) broadcastBox();
            return
        }
    } catch (e) {
        error(e)
    }
    liveTimer = setTimeout(() => pollStream(id), 1500)
}

function exportOpts(m) {
    return optionsFor(m)
}

function exportBox() {
    if (!current()) return openBox()
    show(T('Экспорт MP4', 'Export MP4'), section('<h3>' + esc(cutLabel(current())) + '</h3>' +
        warnings11(optionsFor(current())) +
        duo(btn6('trims11',T('Вырезки и вставки','Cuts and inserts'))+btn6('encoder11',T('Кодирование','Encoder')))+
        duo(btn6('words11',T('Править слова','Edit words'))+btn6('selection6',T('Пакетные действия','Batch actions'))) +
        label(T('Качество', 'Quality'), select('quality', {
            '720': '720p · ' + (state.fps60 ? 60 : 30) + ' fps',
            '1080': '1080p · ' + (state.fps60 ? 60 : 30) + ' fps'
        }, state.quality)) +
        duo(button('sample', T('Тест · 8 секунд', 'Test · 8 seconds'), 'on') + button('pub', T('Публикации', 'Publishing'), 'on')) + button('single', T('Сохранить текущий', 'Export current'), 'prime') +
        duo(button('favorites', T('Избранное', 'Favorites') + ' · ' + rows.filter(m => m.fav).length, 'on') + button('batch', T('Все клипы', 'All clips') + ' · ' + rows.filter(m => !m.original).length, 'on')) +
        button('share', T('Отправить · Telegram / YouTube / TikTok', 'Share · Telegram / YouTube / TikTok')) + button('addQueue', T('Добавить в очередь', 'Add to queue')) + button('srtOut', T('Только SRT', 'Export SRT'))))
    $('quality').onchange = () => {
        state.quality = val('quality');
        size()
    }
}

function queueBox() {
    show(T('Очередь экспорта', 'Export queue'), section('<p>' + queue.length + ' · ' + esc(statusText) + '</p>' + queue.map((v, k) => '<div class="row spread">' + esc(fmt(v.start) + ' — ' + fmt(v.end)) + (!busy ? '<button data-drop="' + k + '">×</button>' : '') + '</div>').join('') +
        (busy ? button('pause', T('Пауза после клипа', 'Pause after clip'), 'on') : button('runQueue', T('Экспортировать', 'Export queue'), 'prime'))))
}
async function flushQueue() {
    if (!queue.length) throw Error(T('Нет клипов', 'No clips'))
    await run(T('Экспорт', 'Exporting'), async () => {
        let folder = await api.folder();
        if (!folder) return
        paused = false;
        let n = queue.length
        await checkpoint(true)
        while (queue.length && !paused) {
            let x = queue[0]
            if (x.faces && config.face) {
                let meta = await api.inspect(x.id),
                    pos = await api.frame(x.id, x.start, x.end, meta.width, meta.height, ({
                        v: 9 / 16,
                        h: 16 / 9,
                        q: 1
                    })[x.shape] / (x.bg ? x.split / 100 : 1))
                if (pos) {
                    x.fit = 'cover';
                    [x.cx, x.cy] = pos
                }
            }
            await api.export_part(folder[0], n - queue.length + 1, x)
            queue.shift();
            await checkpoint(true);
            analysisStep(n - queue.length, n)
        }
        status(folder[1])
        if (!queue.length) {
            let done = afterQueue;
            afterQueue = 'none'
            if (done !== 'none' && (stream || sending || delivery.length || !confirm(T('Выполнить действие после очереди? ', 'Perform after-queue action? ') + done))) done = 'none'
            await api.finish_queue(done, !!adv().notify)
        }
    })
}


function settingsBox(page = 'base') {
    const tabs = {
        base: T('Основное', 'General'),
        models: T('Модели', 'Models'),
        providers: T('Провайдеры', 'Providers')
    }
    let html = '<div class="tabrow">' + Object.entries(tabs).map(([v, n]) => button('page-' + v, n, page === v ? 'on' : '')).join('') + '</div>'
    if (page === 'base') html += section(button('system', T('Система и память', 'System and memory'), 'on') + duo(
            label(T('Язык интерфейса', 'Interface language'), select('locale', {
                ru: 'Русский',
                en: 'English'
            }, prefs.locale)) +
            label(T('Тема', 'Theme'), select('appearance', {
                system: T('Системная', 'System'),
                light: T('Светлая', 'Light'),
                dark: T('Тёмная', 'Dark')
            }, prefs.theme))) +
        '<small>' + T('Смена языка после перезапуска', 'Restart to apply language') + '</small>' +
        button('destination', T('Папка экспорта и эфиров', 'Export and recording folder'), 'on') + '<p>' + esc(prefs.output || T('Выбрать при экспорте · Эфиры в Видео/ClipForge', 'Ask on export · Streams in Videos/ClipForge')) + '</p>' +
        duo(check('defManual', T('Ручная обрезка', 'Manual trim'), state.manual) + check('defSubs', T('Субтитры', 'Captions'), state.subs) + check('defBg', T('Залипалка', 'Loop video'), state.bg) + check('defLock', T('Закрепить панели', 'Lock panels'), prefs.locked)) +
        (config.portable ? button('install', T('Установить в профиль Windows', 'Install for current Windows user')) : '') +
        '<small>' + T('Запуск анализа только по вашей команде. Ненужные модели можно выключить.', 'Analysis starts on request. Optional models can be disabled.') + '</small>')
    if (page === 'models') html += section(duo(label(T('Whisper · устройство', 'Whisper · device'), select('device', {
            auto: T('Авто · NVIDIA / CPU', 'Auto · NVIDIA / CPU'),
            cpu: 'CPU'
        }, adv().device || 'auto')) + check('lowRam', T('Экономить память', 'Low memory'), adv().low)) + Object.entries({
            e5: 'E5 · ' + T('поиск реплик', 'dialogue'),
            clip: 'CLIP · ' + T('поиск сцен', 'scenes'),
            small: 'Whisper Small',
            speech: 'Whisper · ' + T('речь', 'speech') + ' ~1.6 GB',
            ast: 'AST · ' + T('звуки', 'sounds') + ' ~350 MB',
            face: 'YuNet · ' + T('лица', 'faces') + ' ~230 KB'
        }).map(([k, n]) => check('use' + k, n + (config[k] ? ' ✓' : ' ↓'), prefs.features[k])).join('') +
        '<small>' + T('Уже установленные модели используются с диска. Новые загружаются с Hugging Face только по кнопке.', 'Installed models are reused. New weights are fetched from Hugging Face on request.') + '</small>' + button('downloadModels', T('Скачать недостающие', 'Download missing models'), 'on') + button('repairModels',T('Проверить и восстановить','Verify and repair')) + button('model', T('Выбрать папку Whisper', 'Select Whisper directory')) + button('release', T('Освободить память', 'Free memory')))
    if (page === 'providers') {
        const p = profile() || {
            name: 'OpenAI',
            type: 'openai',
            url: 'https://api.openai.com',
            model: '',
            audio: 'whisper-1'
        }
        html += section(duo(select('profilePick', [...prefs.profiles.map(p => p.name), '＋ ' + T('Новый', 'New')], prefs.selected) + select('protocol', {
                openai: 'OpenAI compatible',
                anthropic: 'Anthropic Messages'
            }, p.type)) +
            duo(button('router8','OpenRouter Free') + button('gemini8','Google Gemini')) +
            hint(T('Создаёт новый профиль для текста. Нужен ваш ключ. Для Gemini укажите доступную модель и проверьте тариф.', 'Creates a new text profile. Bring your own key. For Gemini enter an available model and check pricing.')) +
            field('providerName', T('Имя', 'Name'), p.name) + field('providerUrl', 'HTTPS URL', p.url) + duo(field('modelId', T('Модель текста', 'Text model'), p.model) + field('audioId', T('Модель речи', 'Speech model'), p.audio)) + field('secret', 'API key', sessionKeys[prefs.selected] || '', 'password', 'autocomplete="off"') +
            '<small>' + T('Ключ остаётся в памяти до выхода. Провайдер может взимать плату.', 'Session-only key. Provider charges may apply.') + '</small>' + duo(button('profileSave', T('Сохранить профиль', 'Save profile'), 'on') + button('profileRemove', T('Удалить', 'Delete'))))
    }
    show(prefs.setup4 ? T('Настройки', 'Settings') : T('Первый запуск', 'First launch'), html + section(button('done', T('Готово', 'Done'), 'prime')), 'page-' + page)
    if (page === 'base') $('appearance').onchange = () => {
        prefs.theme = val('appearance');
        theme()
    }
    if (page === 'providers') $('providerUrl').oninput = () => {
        $('secret').value = ''
    }
    if (page === 'providers') $('profilePick').onchange = () => {
        prefs.selected = +val('profilePick');
        settingsBox('providers')
    }
}

function collect() {
    if ($('locale')) {
        prefs.locale = val('locale');
        prefs.theme = val('appearance');
        state.subs = $('defSubs').checked;
        state.manual = $('defManual').checked;
        state.bg = $('defBg').checked;
        prefs.locked = $('defLock').checked
        prefs.defaults = {
            bg: state.bg,
            subs: state.subs
        }
    }
    if ($('useast')) {
        adv().device = val('device');
        adv().low = $('lowRam').checked;
        for (let k of ['ast', 'speech', 'face', 'e5', 'clip', 'small']) prefs.features[k] = $('use' + k).checked
        if (prefs.features.small) prefs.features.speech = true
        config.speech = prefs.features.small ? config.small : config.large
        if (!prefs.features.face) state.faces = false
    }
    lockBtn();
    controls();
    size();
    theme()
}
async function profileSave() {
    let p = {
        url: val('providerUrl'),
        name: val('providerName'),
        type: val('protocol'),
        model: val('modelId'),
        audio: val('audioId')
    }
    let u = new URL(p.url);
    if (u.protocol !== 'https:' || u.username || u.password || u.search || u.hash || !p.name) throw Error(T('Проверьте HTTPS URL и имя', 'Check name and HTTPS URL'))
    let k = Math.min(prefs.selected, prefs.profiles.length);
    prefs.selected = k;
    prefs.profiles[k] = p;
    sessionKeys[k] = val('secret');
    await save()
}

function applyStyle(style) {
    if (!style || typeof style !== 'object') return
    for (let k in defaults)
        if (typeof style[k] === typeof defaults[k]) state[k] = style[k]
    for (let k of Object.keys(defaults))
        if (typeof defaults[k] === 'number' && !(k in extras)) state[k] = clamp(state[k], 0, 100)
    for (let k of ['ww', 'wh', 'bw', 'bh']) state[k] = clamp(state[k], 5, 100)
    state.split = clamp(state.split, 30, 80);
    state.zoom = clamp(Number(style.zoom) || 100, 100, 200)
    if (!['h', 'v', 'q'].includes(state.shape)) state.shape = 'v'
    if (!config.face || !prefs.features.face) state.faces = false
    controls();
    size()
}

function design8() {
    show(T('Редактор шаблона','Template editor'), section(
        '<canvas id="sample8" width="270" height="480" style="display:block;margin:auto;height:32vh;max-width:100%;border-radius:8px;touch-action:none;cursor:ns-resize"></canvas>' +
        hint(T('Перетащите текст вверх или вниз. Это эскиз кадра.', 'Drag the text up or down. Layout preview only.')) +
        duo(field('label8', T('Название','Name'), '') + field('color8', T('Цвет','Color'),state.color,'color')) +
        duo(field('size8',T('Размер','Size'),state.size,'range','min="3" max="12"') +
            field('split8',T('Высота видео','Video height'),state.split,'range','min="30" max="80"')) +
        check('bg8', T('Второе видео','Second video'),state.bg) + button('apply8', T('Применить и сохранить','Apply and save'),'prime')))
    const c = $('sample8'), ctx = c.getContext('2d')
    let y = state.y
    function paint() {
        const h = $('bg8').checked ? 4.8*number('split8') : 480
        function layer(el,top,height,fill) {
            ctx.fillStyle = fill
            ctx.fillRect(0,top,270,height)
            if (el.readyState >= 2 && el.videoWidth) {
                const scale = Math.min(270/el.videoWidth,height/el.videoHeight)
                const w = el.videoWidth*scale, dh = el.videoHeight*scale
                ctx.drawImage(el,(270-w)/2,top+(height-dh)/2,w,dh)
            }
        }
        layer(video,0,h,'#252938')
        if (h<480) layer(bg,h,480-h,'#465359')
        ctx.font = 'bold '+number('size8')*3+'px Arial'
        ctx.textAlign = 'center'
        ctx.lineWidth = 4
        ctx.strokeStyle = '#111'
        ctx.fillStyle = val('color8')
        const line = T('Ваши субтитры','Your captions')
        ctx.strokeText(line,135,4.8*y,248)
        ctx.fillText(line,135,4.8*y,248)
    }
    function drag(e) {
        const r = c.getBoundingClientRect()
        y = clamp(Math.round((e.clientY-r.top)*100/r.height),8,95)
        paint()
    }
    c.onpointerdown = e => { c.setPointerCapture(e.pointerId); drag(e) }
    c.onpointermove = e => { if (c.hasPointerCapture(e.pointerId)) drag(e) }
    for (const id of ['color8','size8','split8','bg8']) $(id).oninput = paint
    paint()
    extraActions.apply8 = async () => {
        if (!val('label8')) return $('label8').focus()
        const style = {shape:'v',subs:true,fit:'contain',bgFit:'contain',bg:$('bg8').checked,split:number('split8'),size:number('size8'),color:val('color8'),y}
        prefs.presets.push({name:val('label8'),style})
        await save()
        closeBox()
        applyStyle(style)
    }
}

function presets() {
    show(T('Пресеты', 'Presets'), section(button('portrait', T('Портрет · 9:16', 'Portrait · 9:16'), 'on') + button('film', T('Кино · 16:9', 'Film · 16:9'), 'on') + button('loop', T('С залипалкой', 'Loop layout'), 'on') +
        duo(button('design8', T('Редактор шаблона','Template editor'),'on') + button('styles8', T('Обновить стили','Update styles'))) +
        (prefs.stylePack8 || []).map((r,i)=>button('pack8_'+i,r.name)).join('') +
        duo(button('pod8', T('Подкаст', 'Podcast')) + button('play8', T('Игра', 'Gaming')) + button('square8', T('Квадрат', 'Square'))) +
        check('gaps8', T('Сократить паузы между репликами от 1,2 с', 'Shorten dialogue gaps over 1.2 s'), state.cleanGaps) +
        check('fill8', T('Вырезать «эм», «ээ», «uh», «um»', 'Remove isolated filler words'), state.cleanFillers) +
        hint(T('Только при рендере по расшифровке. В паузах может быть музыка. Проверьте результат.', 'Render only. Requires transcript. Gaps may contain music. Review the result.')) +
        button('clean8', T('Применить очистку', 'Apply cleanup'), 'on') +
        prefs.presets.map((v, k) => '<div class="row"><button data-preset="' + k + '">' + esc(v.name) + '</button><button data-unpreset="' + k + '">×</button></div>').join('') + field('presetName', T('Название', 'Name')) + button('presetSave', T('Сохранить стиль', 'Save style'), 'prime')))
}

function bounds() {
    let m = current();
    if (!m) return
    show(T('Границы клипа', 'Clip boundaries'), section(duo(num('from', T('Начало, с', 'Start, s'), m.lo, 0, m.duration, .01) + num('to', T('Конец, с', 'End, s'), m.hi, 0, m.duration, .01)) +
        button('boundsSave', T('Применить', 'Apply'), 'prime') + button('fork', T('Создать отдельный клип', 'Make separate clip'), 'on') + button('restore', T('Сбросить границы', 'Reset boundaries'))))
}
async function loadProject() {
    if (rows.length && !confirm(T('Заменить текущий проект?', 'Replace current project?'))) return
    let data = await api.load_project();
    if (!data) return
    if (!data.items?.length || !data.items.every(m => typeof m.name === 'string' && typeof m.reason === 'string' && m.hi > m.lo && m.lo >= 0 && m.duration >= m.hi)) throw Error('Invalid project')
    closeBox();
    resetProject();
    at = -1;
    rows = data.items;
    cues = data.cues;
    bgId = data.background || builtin;
    bg.src = '/media/' + bgId;
    filter = 0;
    favorites = false;
    applyStyle(data.options);
    sharedStyle = {
        ...state
    };
    await choose(0)
}

function resetProject() {
    removed11=[]
    plan6 = null;
    marked6.clear();
    chosen6.clear();
    cuts6 = {};
    sharedStyle = null;
    ++job;
    queue = [];
    bgId = builtin;
    bg.src = '/media/' + builtin
    rows = [];
    at = 0;
    cues = {};
    levels = [];
    sheets = {};
    chat = [];
    video.pause();
    delete video.dataset.id;
    video.removeAttribute('src');
    video.load()
    $('frame').hidden = true;
    $('empty').hidden = false;
    $('now').textContent = 'ClipForge';
    $('strip').style.backgroundImage = 'none';
    $('ruler').textContent = '';
    $('clock').textContent = '';
    $('clockTotal').textContent = ''
    for (let k of ['begin', 'end']) $(k).style.width = '0'
    list();
    setView(0)
}

function focusView() {
    let large = body.classList.toggle('focus');
    $('full').innerHTML = ico(large ? 'close' : 'max');
    size()
}

function toggle(k) {
    state[k] = !state[k];
    controls();
    size();
    if (k === 'manual') save()
    if (k === 'faces' && state.faces) return face()
}
async function action(a) {
    if (busy && !['pauseAnalysis6', 'queue', 'pause', 'min', 'max', 'quit', 'close', 'volume', 'stop', 'broadcast'].includes(a)) return
    if (a === 'schedule') return schedule()
    if (/^(watch|forget)\d+$/.test(a)) return watchChange(+a.match(/\d+/)[0], a.startsWith('forget'))
    if (/^pack8_\d+$/.test(a)) {
        const r = prefs.stylePack8[Number(a.slice(6))]
        closeBox()
        return applyStyle({shape:r.shape,color:r.color,size:r.size,stroke:r.stroke,y:r.y,subs:true})
    }
    if (Object.hasOwn(extraActions, a)) return extraActions[a]()
    switch (a) {
        case 'min':
        case 'max':
            return api.chrome(a)
        case 'quit':
            if (!(stream || busy) || confirm(T('Остановить текущие задачи и выйти?', 'Stop current tasks and quit?'))) return api.chrome('close');
            break
        case 'open':
            return openBox()
        case 'file': {
            let data = await api.pick();
            if (data) await ingest([data]);
            break
        }
        case 'episodes':
            return ingest(await api.directory())
        case 'link':
            return show(T('Запись по ссылке', 'Recording URL'), section(field('url', 'YouTube · Twitch · Kick · VK · TikTok', '', 'url') + duo(num('linkFrom', T('С секунды', 'From second'), 0, 0, 500000) + num('linkTo', T('До секунды · 0 = всё', 'Until second · 0 = all'), 0, 0, 500000)) + button('fetch', T('Загрузить', 'Download'), 'prime')))
        case 'fetch': {
            let url = val('url'),
                limits = number('linkTo') ? [number('linkFrom'), number('linkTo')] : null;
            let result;
            await run(T('Загрузка', 'Downloading'), async () => {
                result = await api.link(url, limits)
            });
            if (result) {
                const n=rows.length
                await ingest([result])
                if(rows.length>n) {rows[n].sourceUrl11=publicSource11(url); rows[n].sourceOffset11=limits?.[0]||0}
            }
            break
        }
        case 'about':
            return project()
        case 'saveProject':
            if (rows.length) {
                rememberStyle();
                let p = await api.save_project({
                    portable:confirm(T('Скопировать все материалы рядом с проектом? Отмена — только временные файлы.','Copy all media beside the project? Cancel copies temporary files only.')),
                    items: rows,
                    cues,
                    options: state,
                    background: bgId
                });
                if (p) {
                    status(p);
                    closeBox()
                }
            }
            break
        case 'load':
            return loadProject()
        case 'resetProject':
            if (confirm(T('Очистить проект?', 'Clear project?'))) {
                closeBox();
                resetProject()
            }
            break
        case 'remove':
            closeBox();
            rows.splice(at, 1);
            if (rows.length) await choose(Math.min(at, rows.length - 1));
            else resetProject();
            break
        case 'audio':
            return audioBox()
        case 'convert': {
            let m = current(),
                n = +val('audioTrack');
            await run(T('Конвертирую', 'Converting'), async () => {
                let id = await api.prepare(m.id, n);
                rows.push(newItem(id, m.name + ' · ' + (n + 1), m.duration));
                await choose(rows.length - 1)
            });
            break
        }
        case 'broadcast':
            return broadcastBox()
        case 'record':
            return record()
        case 'share':
            return shareBox()
        case 'send':
            return sendClip()
        case 'find':
            return findBox()
        case 'detect':
            return detect()
        case 'importChat':
            $('chat').click();
            break
        case 'ai': {
            let m = current(),
                lines = allCues().filter(line => inCut(line))
            if (!lines.length) return captionBox()
            if (!confirmCloud(T('Отправить субтитры', 'Send captions'))) return
            let prompt = val('keywords') || 'Best highlight'
            await run(T('Поиск через API', 'AI search'), async () => {
                let [s, e] = await api.highlight(lines, sessionKeys[prefs.selected], prompt, profile())
                if (s < m.lo || e > m.hi) throw Error('Invalid provider timestamps')
                rows.push(newItem(m.id, m.name, m.duration, s, e, 'AI · ' + prompt, false));
                filter = 0;
                favorites = false;
                await choose(rows.length - 1)
            });
            break
        }
        case 'face':
            if (!config.face) return settingsBox('models');
            return face()
        case 'speech':
            return captionBox()
        case 'transcribe':
            return transcribe()
        case 'srtIn':
            $('srt').click();
            break
        case 'srtOut':
            return srtOut()
        case 'edit':
            closeBox();
            setView(2);
            break
        case 'addLine':
            if (current()) cueEdit(-1);
            break
        case 'lineSave':
        case 'lineDel':
            lineSave(a === 'lineDel');
            break
        case 'release':
            await api.release();
            status(T('Память освобождена', 'Model released'));
            break
        case 'model':
            config.large = config.speech = !!await api.model(true);
            prefs.features.small = false;
            prefs.features.speech = config.speech;
            await save();
            settingsBox('models');
            break
        case 'theme':
        case 'settings':
            return settingsBox()
        case 'models':
        case 'providers':
            return settingsBox(a)
        case 'page-base':
        case 'page-models':
        case 'page-providers':
            collect();
            await save();
            settingsBox(a.slice(5));
            break
        case 'router8':
        case 'gemini8': {
            const router = a === 'router8'
            prefs.selected = prefs.profiles.length
            settingsBox('providers')
            $('secret').value = ''
            $('protocol').value = 'openai'
            $('providerName').value = router ? 'OpenRouter Free' : 'Google Gemini'
            $('providerUrl').value = router ? 'https://openrouter.ai/api/v1' : 'https://generativelanguage.googleapis.com/v1beta/openai'
            $('modelId').value = router ? 'openrouter/free' : ''
            $('audioId').value = ''
            $(router ? 'secret' : 'modelId').focus()
            return
        }
        case 'profileSave':
            await profileSave();
            settingsBox('providers');
            break
        case 'profileRemove':
            prefs.profiles.splice(prefs.selected, 1);
            sessionKeys.splice(prefs.selected, 1);
            prefs.selected = 0;
            await save();
            settingsBox('providers');
            break
        case 'done':
            if ($('secret') && (val('secret') || profile())) await profileSave()
            collect();
            prefs.setup4 = true;
            await save();
            closeBox();
            break
        case 'destination': {
            collect();
            let folder = await api.destination();
            if (folder) {
                prefs.output = folder;
                await save()
            }
            settingsBox();
            break
        }
        case 'repairModels':
        case 'downloadModels': {
            if(a==='repairModels'&&!confirm(T('Проверить выбранные модели ClipForge и скачать недостающие файлы? Внешние модели не изменятся. До 3,6 ГБ.','Verify and download selected ClipForge weights? External files stay unchanged. Up to 3.6 GB.'))) break;
            collect();
            await save();
            let names = ['speech', 'ast', 'face', 'clip', 'e5', 'small'].filter(k => prefs.features[k] && (a==='repairModels'||!config[k]) && !(k === 'speech' && prefs.features.small))
            if (!names.length) {
                $('notice').textContent = T('Все выбранные модели доступны', 'Selected models available');
                break
            }
            await run(T('Загружаю модели', 'Downloading models'), async () => {
                config = await api.install_models(names);
                controls();
                settingsBox('models')
            });
            break
        }
        case 'install': {
            let path = await api.install_app();
            $('notice').textContent = path;
            break
        }
        case 'export':
            return exportBox()
        case 'single':
            return run(T('Сохраняю', 'Rendering'), async () => {
                let p = await api.export(exportOpts(current()));
                if (p) status(p)
            })
        case 'addQueue':
            queue.push(exportOpts(current()));
            queueBox();
            break
        case 'favorites':
        case 'batch': {
            let matches = rows.filter(m => a === 'favorites' ? m.fav : !m.original)
            if (!matches.length) throw Error(T('Нет клипов', 'No clips'))
            queue.push(...matches.map(exportOpts));
            queueBox();
            break
        }
        case 'queue':
            return queueBox()
        case 'runQueue':
            return flushQueue()
        case 'pause':
            paused = true;
            closeBox();
            break
        case 'folder':
            if (!await api.open_output()) status(T('Сначала выберите папку в настройках', 'Choose a folder in Settings first'));
            break
        case 'close':
            closeBox();
            break
        case 'lock':
            prefs.locked = !prefs.locked;
            controls();
            lockBtn();
            await save();
            break
        case 'resetLayout':
            layout = {};
            $('strip').style.height = '';
            $('trackA').style.height = '';
            layoutNow();
            controls();
            closeBox();
            await save();
            break
        case 'full':
            focusView();
            break
        case 'quick':
            show(T('Настройки кадра', 'Frame settings'), '', 'quick');
            controls();
            break
        case 'reset':
            applyStyle(defaults);
            break
        case 'star':
            favorites = !favorites;
            list();
            break
        case 'sort':
            sortTime = !sortTime;
            list();
            break
        case 'all':
            filter = 0;
            favorites = false;
            list();
            break
        case 'play':
        case 'frame':
            play();
            break
        case 'prev':
            return choose(at - 1)
        case 'next':
            return choose(at + 1)
        case 'back':
            seek(video.currentTime - 2);
            break
        case 'nextSec':
            seek(video.currentTime + 2);
            break
        case 'speed':
            video.playbackRate = bg.playbackRate = ({
                1: 1.5,
                1.5: 2,
                2: .5,
                .5: 1
            })[video.playbackRate] || 1;
            $('speed').textContent = video.playbackRate + '×';
            break
        case 'volume':
            video.muted = !video.muted;
            $('volume').textContent = video.muted ? '×' : '♪';
            break
        case 'subtitles':
            return toggle('subs')
        case 'untrim':
            return toggle('manual')
        case 'bounds':
            return bounds()
        case 'restore': {
            let m = current();
            m.lo = m.a;
            m.hi = m.b;
            closeBox();
            await choose(at);
            break
        }
        case 'fork':
        case 'boundsSave': {
            let m = current(),
                s = number('from'),
                e = number('to')
            if (e <= s) throw Error(T('Проверьте время', 'Check times'))
            closeBox();
            state.manual = true
            if (a === 'fork') {
                filter = 0;
                favorites = false;
                rows.push(newItem(m.id, m.name, m.duration, s, e, T('Вручную', 'Manual'), false));
                await choose(rows.length - 1)
            } else {
                m.lo = s;
                m.hi = e;
                m.a = Math.min(s, m.a);
                m.b = Math.max(e, m.b);
                await choose(at)
            }
            break
        }
        case 'builtin':
        case 'own': {
            let picked = a === 'own' ? await api.pick() : [builtin]
            if (picked) {
                state.loopChoice = '';
                bgId = picked[0];
                bg.src = '/media/' + bgId;
                state.bg = true;
                controls();
                size()
            }
            break
        }
        case 'presets':
            return presets()
        case 'portrait':
        case 'film':
        case 'loop':
            closeBox();
            applyStyle({
                shape: a === 'film' ? 'h' : 'v',
                fit: a === 'film' ? 'contain' : 'cover',
                bg: a === 'loop'
            });
            break
        case 'probe9':
            return probeStream9()
        case 'styles8': {
            const pack = await api.style_pack()
            if (!pack.length) { $('notice').textContent = T('Нет доступных стилей на GitHub','No style pack on GitHub yet'); return }
            prefs.stylePack8 = pack
            await save()
            return presets()
        }
        case 'design8':
            return design8()
        case 'clean8':
            state.cleanGaps = $('gaps8').checked
            state.cleanFillers = $('fill8').checked
            closeBox()
            return
        case 'pod8':
        case 'play8':
        case 'square8':
            closeBox()
            applyStyle({
                pod8: {shape:'v', fit:'contain', subs:true, bg:false, color:'#ffffff', y:68, size:6, stroke:3},
                play8: {shape:'v', fit:'contain', subs:true, bg:true, split:60, bgFit:'contain', color:'#daff57', y:50, size:7, stroke:5},
                square8: {shape:'q', fit:'cover', subs:true, bg:false, color:'#ffe097', y:81, size:6, stroke:3}
            }[a])
            return
        case 'presetSave':
            state.cleanGaps = $('gaps8').checked
            state.cleanFillers = $('fill8').checked
            if (val('presetName')) {
                prefs.presets.push({
                    name: val('presetName'),
                    style: {
                        ...state
                    }
                });
                await save();
                presets()
            }
            break
    }
}


document.addEventListener('click', async e => {
    try {
        let b = e.target.closest('button,#frame');
        if (!b) return
        let d = b.dataset
        if (d.stop) {
            let c = channels().find(x => x.url === streams.get(d.stop)?.url)
            if (c) {
                c.enabled = false;
                await save()
            }
            await api.stop_stream(d.stop);
            closeBox();
            return
        }
        if (b.id || d.act) return await action(d.act || b.id)
        if (busy) return
        if ('view' in d) setView(+d.view)
        if ('filter' in d) {
            filter = +d.filter;
            list()
        }
        if ('pick' in d) await choose(+d.pick)
        if ('fav' in d) {
            let m = rows[+d.fav];
            m.fav = !m.fav;
            if (m.fav) enqueueAuto(m, 'fav');
            list()
        }
        if ('sw' in d) await toggle(d.sw)
        if ('tab' in d) {
            tab = +d.tab;
            controls()
        }
        if ('ratio' in d) {
            state.shape = 'vhq' [+d.ratio];
            controls();
            size()
        }
        if ('seek' in d) seek(allCues()[+d.seek][0])
        if ('time' in d) cueEdit(+d.time)
        if ('move' in d) moveBlock(d.move, !layout.left?.includes(d.move))
        if ('preset' in d) {
            applyStyle(prefs.presets[+d.preset].style);
            closeBox()
        }
        if ('unpreset' in d) {
            prefs.presets.splice(+d.unpreset, 1);
            save();
            presets()
        }
        if ('drop' in d) {
            queue.splice(+d.drop, 1);
            queueBox()
        }
    } catch (e) {
        error(e)
    }
})
document.addEventListener('input', e => {
    const el = e.target,
        k = el.dataset.range
    if (k) {
        state[k] = +el.value;
        el.style.setProperty('--n', (el.value - el.min) * 100 / (el.max - el.min) + '%');
        el.parentElement.querySelector('output').textContent = el.value + '%';
        size()
    }
    if (el.id.startsWith('opt_')) {
        state[el.id.slice(4)] = el.value;
        size();
        if (el.id === 'opt_fit') controls()
    }
    if ('line' in el.dataset) {
        allCues()[+el.dataset.line][2] = el.value;
        paint()
    }
})
$('clipselect').onchange = e => choose(+e.target.value).catch(error)
$('modal').onclose = () => {
    if ($('modal').open) return;
    activePage = '';
    $('content').replaceChildren();
    controls()
}
$('status').onclick = () => show('ClipForge', section('<p>' + esc(statusText) + '</p>'))
document.addEventListener('keydown', e => {
    if ($('modal').open || e.target.matches('input,select,textarea') || e.metaKey || e.ctrlKey || e.altKey || busy) return
    if (e.key === 'Escape' && body.classList.contains('focus')) focusView()
    if (['1', '2', '3'].includes(e.key)) setView(+e.key - 1)
    if (e.key === ' ' || (e.key === 'Enter' && e.target === $('frame'))) {
        e.preventDefault();
        play()
    }
    if (current() && ['ArrowLeft', 'ArrowRight'].includes(e.key)) {
        let d = e.key === 'ArrowLeft' ? -.1 : .1,
            m = current();
        e.preventDefault()
        let edge = e.target.closest('.edge')?.id
        if (e.shiftKey && state.manual) {
            d = clamp(d, m.a - m.lo, m.b - m.hi);
            m.lo += d;
            m.hi += d;
            seek(video.currentTime + d);
            updateTrim()
        } else trim(edge, (edge === 'begin' ? m.lo : edge === 'end' ? m.hi : video.currentTime) + d)
    }
})
async function init() {
    api = window.pywebview.api;
    config = await api.config();
    prefs = config.prefs
    if (en) {
        let pairs = {
            'Открыть': 'Open',
            'Эфир': 'Live',
            'Экспорт': 'Export',
            'Моменты': 'Moments',
            'Найти моменты': 'Find highlights',
            'Субтитры': 'Captions',
            'Настройки': 'Settings',
            'Видео': 'Video',
            'Звук': 'Audio',
            'Проект': 'Project',
            'Очередь': 'Queue',
            'Папка': 'Folder',
            'Открыть видео': 'Open a video',
            'Выбрать файл': 'Choose file',
            'Вставить ссылку': 'Paste URL',
            'Папка с сериями': 'Episode folder'
        }
        pairs['Открыть видео'] = 'Open a video';
        for (let el of document.querySelectorAll('button,h2,.lanes .row'))
            for (let node of el.childNodes)
                if (node.nodeType === 3)
                    for (let [r, u] of Object.entries(pairs).sort((a, b) => b[0].length - a[0].length)) node.textContent = node.textContent.replace(r, u)
        let titles = ['Theme', 'Setup', 'Favorites', 'Frame settings', 'Expand', 'Reset style', 'Previous', 'Back 2s', 'Play / pause', 'Forward 2s', 'Next', 'Playback rate', 'Captions', 'Manual trim', 'Start', 'End', 'Close']
        document.querySelectorAll('button[title]').forEach((el, k) => el.title = titles[k] || '')
        $('track').title = 'Click to seek. Shift + drag to move a manual selection.'
    }
    $('untrim').title = T('Ручная обрезка', 'Manual trim')
    $('volume').title = T('Включить / выключить звук', 'Toggle sound')
    document.querySelector('#transcript .filters').innerHTML = button('addLine', T('Добавить', 'Add')) + button('speech', T('Распознать', 'Transcribe')) + button('words11',T('Слова','Words')) + button('srtOut', 'SRT ↓')
    prefs.locale = en ? 'en' : 'ru';
    prefs.profiles ??= [];
    prefs.presets ??= [];
    prefs.selected = clamp(+prefs.selected || 0, 0, prefs.profiles.length)
    prefs.features = {
        ast: config.ast,
        clip: config.clip,
        e5: config.e5,
        small: false,
        speech: config.speech,
        face: config.face,
        ...(prefs.setup4 ? prefs.features : {})
    }
    prefs.locked ??= true;
    layout = prefs.layout4 || {}
    if (!prefs.setup4 || !['light', 'dark', 'system'].includes(prefs.theme)) prefs.theme = 'system'
    state = {
        ...defaults,
        ...prefs.defaults,
        manual: prefs.setup4 && !!prefs.manual || false
    }
    theme();
    layoutNow();
    resetProject();
    status(T('Готово', 'Ready'))
    $('lib6').textContent = T('Библиотека', 'Library');
    $('pause6').textContent = T('Пауза', 'Pause');
    initAutomation();
    initExtensions();
    if (!prefs.setup4) settingsBox()
}
window.addEventListener('pywebviewready', () => init().catch(error), {
    once: true
})

// Optional analysis, library and channel controls for ClipForge 0.6
const group6 = (title, html, open = false) => '<details ' + (open ? 'open' : '') + '><summary>' + esc(title) + '</summary>' + html + '</details>'
const btn6 = (id, n, css = 'on') => button(id, n, css)
const entries6 = (id, options, value) => select(id, Object.fromEntries(options.map(([k, a, b]) => [k, T(a, b)])), value)
let plan6 = null,
    hold6 = false,
    scanning6 = false,
    chosen6 = new Set(),
    marked6 = new Set(),
    cuts6 = {},
    lastSearch6 = null

function search6(f) {
    return '<div id="genres6">' + label(T('Тип сцены', 'Scene type'), entries6('sceneKind', [
            ['dialogue', 'Диалог', 'Dialogue'],
            ['humor', 'Юмор', 'Humor'],
            ['conflict', 'Конфликт', 'Conflict'],
            ['intrigue', 'Интрига', 'Intrigue'],
            ['emotion', 'Эмоции', 'Emotion'],
            ['action', 'Экшен', 'Action']
        ], f.category)) + genres11(f) + '</div>' +
        group6(T('Длительность и рейтинг', 'Length and ranking'), duo(check('adapt6', T('Гибкие границы', 'Adaptive bounds'), f.adaptive !== false) + check('snap6', T('Делить по паузам', 'Split near pauses'), f.snap !== false)) +
            duo(num('min6', T('Минимум, с', 'Min, s'), f.minimum || 10, 1, 180) + num('max6', T('Максимум, с', 'Max, s'), f.maximum || 45, 4, 180)) +
            duo(num('score6', T('Отбор от 1 до 10', 'Minimum score (1–10)'), f.minScore || 1, 1, 10) + check('prefer6', T('Фразы в приоритете', 'Prioritize phrases'), f.prioritize !== false)) +
            check('unique8', T('Пропускать похожие реплики', 'Skip repeated dialogue'), f.unique !== false) +
            check('history6', T('Исключать прошлые нарезки этого файла', 'Skip previous cuts across projects'), f.history === true) +
            hint(T('Оценка учитывает начало, речь, реакции и звук. Для поиска реплик включите Whisper или загрузите SRT.', 'Score combines opening, speech, reactions and sound. Use Whisper or SRT for phrases.'))) +
        duo(btn6('series6', T('Выбрать серии', 'Select episodes')) + btn6('phrase6', T('Прослушать совпадения', 'Audition phrases')))
}

function setSearch6(f) {
    Object.assign(f, {
        smart: true,
        gameVision: !!$('gameMotion11')?.checked,
        unique: $('unique8').checked,
        adaptive: $('adapt6').checked,
        minimum: number('min6'),
        maximum: number('max6'),
        minScore: number('score6'),
        snap: $('snap6').checked,
        prioritize: $('prefer6').checked,
        history: $('history6').checked,
        category: val('sceneKind'),
        categories: [...new Set([val('sceneKind'), ...Array.from(document.querySelectorAll('#genres6 input:checked'), el=>el.id.slice(8))])],
        visual: !!prefs.features.clip && config.clip,
        meaning: !!prefs.features.e5 && config.e5
    })
    if (f.adaptive && f.maximum < f.minimum) throw Error(T('Проверьте диапазон длительности', 'Check duration range'))
    if (f.adaptive) f.minimum = Math.min(f.minimum, f.seconds)
}
async function series6() {
    let list = rows.filter(m => m.original)
    if (!list.length) return openBox()
    show(T('Серии и повторы', 'Episodes and repeats'), section(btn6('scan6', T('Сравнить первые 4 минуты', 'Compare first four minutes')) + check('credits11',T('Сравнить также последние 4 минуты','Also compare last four minutes'),false) + list.map((m, i) => check('ep6' + i, m.name, chosen6.size ? chosen6.has(m.id) : !rows.some(x => x.id === m.id && !x.original)) + '<div id="ex6' + i + '"></div>').join('') + btn6('apply6', T('К поиску', 'Continue'), 'prime')), 'series6', true)

    function draw() {
        list.forEach((m, i) => $('ex6' + i).innerHTML = (cuts6[m.id] || []).map(([a, b], k) => check('cut6_' + i + '_' + k, T('Пропустить ', 'Skip ') + fmt(a) + ' – ' + fmt(b), true)).join(''))
    }
    draw()
    extraActions.scan6 = async () => {
        $('notice').textContent = T('Сравниваю серии…', 'Comparing episodes…')
        const endings=$('credits11').checked
        const intervals = await api.intro(list.map(m => m.id))
        if (endings) (await api.endings(list.map(m=>m.id))).forEach((ranges,i)=>{
            for(const r of ranges)if(!intervals[i].some(x=>x[0]===r[0]&&x[1]===r[1]))intervals[i].push(r)
        })
        if (activePage !== 'series6') return
        list.forEach((m, i) => cuts6[m.id] = intervals[i]);
        draw();
        $('notice').textContent = T('Интервалов ', 'Intervals ') + intervals.flat().length
    }
    extraActions.apply6 = () => {
        chosen6 = new Set(list.filter((m, i) => $('ep6' + i).checked).map(m => m.id))
        if (!chosen6.size) throw Error(T('Выберите серии', 'Select episodes'))
        list.forEach((m, i) => {
            if (cuts6[m.id]) cuts6[m.id] = cuts6[m.id].filter((r, k) => $('cut6_' + i + '_' + k).checked)
        })
        findBox();
        $('scope').value = 'picked';
        $('intro').checked = false
    }
}
async function phrase6() {
    let m = current(),
        q = val('keywords'),
        length = number('seconds')
    if (!q) throw Error(T('Введите фразу в запрос', 'Enter a phrase first'))
    if (!allCues().length && $('autoSpeech').checked) {
        await run(T('Распознаю речь', 'Transcribing'), async () => {
            cues[m.id] = await api.speech_range(m.id, 0, m.duration, prefs.lang || '')
        })
    }
    if (!allCues().length) throw Error(T('Сначала распознайте речь или загрузите SRT', 'Transcribe or load SRT first'))
    let found = await api.matches(allCues(), q)
    show(T('Совпадения', 'Matches') + ' · ' + found.length, section('<video id="audition6" controls style="width:100%;max-height:30vh" src="/media/' + m.id + '"></video>' + found.map(([i, s], k) => '<div class="row">' + btn6('listen' + k, '▶ ' + stamp(s)) + '<small class="grow">' + esc(allCues()[i][2]) + '</small>' + btn6('cut' + k, T('В клип', 'Cut')) + '</div>').join('')), 'audition', true)
    found.forEach(([i, t], k) => {
        extraActions['listen' + k] = () => {
            let player = $('audition6');
            player.currentTime = Math.max(0, t - .65);
            player.play()
        }
        extraActions['cut' + k] = () => {
            let start = Math.max(0, Math.min(m.duration - length, t - 1));
            rows.push(newItem(m.id, m.name, m.duration, start, Math.min(m.duration, start + length), allCues()[i][2], false));
            closeBox();
            choose(rows.length - 1)
        }
    })
}

function makePlan6(f, extra, scope, exclude, targets) {
    let tasks = targets.map(m => ({
        id: m.id,
        a: scope === 'cut' ? m.lo : 0,
        b: scope === 'cut' ? m.hi : m.duration,
        omit: scope === 'picked' ? cuts6[m.id] || [] : []
    }))
    return {
        taskId11: crypto.randomUUID(),
        f,
        extra,
        exclude,
        tasks
    }
}
async function process6(plan) {
    if (!plan || busy || scanning6) return
    if (plan6 && plan !== plan6 && plan6.tasks.length && !confirm(T('Сохранить текущий анализ отдельным черновиком и начать новый?', 'Save the current queue as a draft and start another?'))) return
    if (plan6 && plan6 !== plan && plan6.tasks.length && !plan6.stored) await checkpoint(true,'new',plan6, T('Пауза · ','Paused · ') + (current()?.name || ''))
    plan6 = plan;
    hold6 = false;
    scanning6 = true;
    $('pause6').hidden = false
    const {
        f,
        extra,
        exclude,
        tasks
    } = plan
    lastSearch6 = {
        f,
        extra
    }
    try {
        await run(T('Анализирую', 'Analyzing'), async () => {
            let start = rows.length,
                n = tasks.length
            if (adv().purgeDays > 0) await api.cache_report(+adv().purgeDays)
            if (f.intro && tasks.length > 1 && !plan.compared) {
                let open = await api.intro(tasks.map(m => m.id))
                tasks.forEach((task, i) => task.omit.push(...open[i]));
                plan.compared = true
            }
            let persistent = n > 1 || plan.stored || plan.channel11 || tasks.some(t=>t.b-t.a>300)
            if (persistent) {
                plan.stored = true;
                await checkpoint(true, 'analysis', plan)
            }
            while (tasks.length && !hold6) {
                let {
                    id,
                    a,
                    b,
                    omit
                } = tasks[0], m = rows.find(x => x.id === id && x.original) || rows.find(x => x.id === id)
                if (!m) throw Error(T('Исходник не найден', 'Missing source'))
                let avoid = exclude ? rows.filter(x => x.id === id && !x.original).map(x => [x.lo, x.hi]) : []
                if (f.history) avoid.push(...await api.prior(id))
                avoid.push(...omit)
                let hits = await scanTask11(plan, tasks[0], avoid, n)
                if (hits === null) break
                for (let [s, e, r] of hits) {
                    if (en) r = r.replace('Всплеск', 'Peak').replace('Громче фона на', 'Above background').replace('дБ', 'dB').replace('Часть', 'Part').replace('Фраза', 'Phrase')
                    let cut = newItem(id, m.name, m.duration, s, e, r, false)
                    cut.sourceUrl11 = m.sourceUrl11
                    cut.sourceOffset11 = m.sourceOffset11
                    if (m.channelStyle) cut.style = {
                        ...m.channelStyle
                    }
                    rows.push(cut);
                    enqueueAuto(cut, 'cuts')
                }
                if (hits.length) await api.prior(id, hits.map(([a, b]) => [a, b]))
                tasks.shift()
                if (persistent && tasks.length) await checkpoint(true, 'analysis', plan)
                analysisStep(n - tasks.length, n)
            }
            if (!tasks.length) {
                if (plan.channel11) await finishChannel11(plan.channel11)
                if (plan.stored) await api.forget_draft('analysis');
                plan.complete11 = true
                plan6 = null
            }
            if (rows.length > start) {
                favorites = false;
                filter = 1;
                await choose(start);
                $('thumb' + start)?.scrollIntoView({
                    block: 'nearest'
                })
            } else list()
            status((tasks.length ? T('Пауза · осталось ', 'Paused · remaining ') : T('Новых клипов ', 'New clips ')) + (tasks.length || rows.length - start))
        })
    } finally {
        scanning6 = false;
        $('pause6').hidden = true
    }
}

function more6(limit) {
    if (!current()) return openBox()
    let f = {
        mode: 'peaks',
        rise: 2,
        volume: 1,
        speech: 2,
        seconds: 30,
        smart: true,
        ...(lastSearch6?.f || prefs.search),
        limit,
        history: true,
        entire: false,
        intro: false
    }
    return process6(makePlan6(f, lastSearch6?.extra || {}, 'source', true, [current()]))
}
async function shelf6() {
    const lib = await api.shelf()
    let html = duo(btn6('newDraft6', T('Сохранить копию', 'Save a copy')) + btn6('resume', T('Последний черновик', 'Last draft')))
    if (lib.analysis || plan6) html += btn6('resume6', T('Продолжить анализ', 'Continue analysis'), 'prime')
    if (current()) html += duo(btn6('clearPrior6', T('Сбросить историю файла', 'Reset file history')) + btn6('selection6', T('Выбор клипов', 'Select clips'))) + duo([3, 5, 10].map(n => btn6('more' + n, T('Ещё +', 'Find +') + n)).join(''))
    html += lib.drafts.map(([key, title, n, ts], i) => {
        extraActions['draft' + i] = () => resume(key)
        extraActions['forgetDraft' + i] = async () => {
            if (confirm(T('Удалить копию черновика?', 'Delete draft copy?'))) {
                await api.forget_draft(key);
                shelf6()
            }
        }
        return '<div class="row">' + btn6('draft' + i, title + ' · ' + n) + '<small class="grow">' + esc(new Date(ts * 1000).toLocaleString()) + '</small>' + btn6('forgetDraft' + i, '×') + '</div>'
    }).join('')
    html += group6(T('Готовые видео', 'Exports') + ' · ' + lib.exports.length, lib.exports.map((path, i) => {
        extraActions['export6' + i] = async () => ingest([await api.open_export(path)])
        return btn6('export6' + i, path)
    }).join(''))
    show(T('Библиотека и задачи', 'Library and jobs'), section(html), 'shelf', true)
}

function selection6() {
    let items = rows.filter(m => !m.original)
    show(T('Выбор клипов', 'Select clips'), section(duo(btn6('selectionAll', T('Отметить все', 'Select all')) + btn6('selectionQueue', T('В экспорт', 'To export'), 'prime')) + batchButtons11() + items.map((m, i) => check('sel6' + i, fmt(m.lo) + ' · ' + cutLabel(m), marked6.has(m))).join('') + btn6('selectionPub', T('В публикации', 'Publish selection'))), 'selection', true)
    extraActions.selectionAll = () => items.forEach((m, i) => $('sel6' + i).checked = true)

    function pick() {
        marked6 = new Set(items.filter((m, i) => $('sel6' + i).checked));
        if (!marked6.size) throw Error(T('Отметьте клипы', 'Select some clips'))
    }
    extraActions.selectionQueue = () => {
        pick();
        queue.push(...Array.from(marked6, exportOpts));
        queueBox()
    }
    extraActions.rebuild11 = () => {
        pick()
        rememberStyle()
        const jobs = Array.from(marked6,exportOpts)
        queue = queue.filter(o=>!jobs.some(j=>j.id===o.id && j.start===o.start && j.end===o.end))
        queue.push(...jobs)
        queueBox()
    }
    extraActions.selectionPub = () => {
        pick();
        pubBox();
        if (pubService !== 'tiktok') $('targets').value = 'marked'
    }
}
Object.assign(extraActions, {
    series6,
    phrase6,
    shelf6,
    selection6,
    newDraft6: () => {
        if (!rows.length) return openBox();
        show(T('Новый черновик', 'New draft'), section(field('draftName', T('Название', 'Name'), current().name) + btn6('saveDraft6', T('Сохранить', 'Save'), 'prime')))
    },
    saveDraft6: async () => {
        await checkpoint(true, 'new', plan6, val('draftName'));
        shelf6()
    },
    clearPrior6: async () => {
        await api.prior(current().id, []);
        closeBox()
    },
    resume6: async () => {
        if (!plan6) {
            if (!await resume('analysis')) return
        }
        return process6(plan6)
    },
    pauseAnalysis6: () => {
        hold6 = true;
        status(T('Пауза после блока', 'Pausing after block'))
    }
})
for (let n of [3, 5, 10]) extraActions['more' + n] = () => more6(n)


function channelOptions6() {
    let presets = Object.fromEntries(prefs.presets.map((p, i) => [i, p.name]))
    return duo(label(T('Задача', 'Monitor'), entries6('watchKind', [
            ['live', 'Эфиры', 'Live streams'],
            ['archive', 'Twitch / Kick · после эфира', 'Twitch / Kick · after stream'],
            ['feed', 'YouTube · новые записи', 'YouTube · new uploads']
        ], 'live')) + label(T('Оформление', 'Style'), select('watchStyle', {
            '-1': T('Общее', 'Default'),
            ...presets
        }, '-1'))) +
        resolution11() + check('watchGame11',T('Игры · движение и звук','Games · motion and audio'),false) +
        check('archiveSounds11',T('Записи · подробный анализ AST (медленнее)','Replays · detailed AST analysis (slower)'),false)+
        duo(num('top6', T('Итоговых клипов', 'Final clips'), 10, 1, 100) + check('whole6', T('Итоговый отбор за эфир', 'Rank entire session'), true)) +
        hint(T('Итоговый отбор сохраняет полную копию записи. Для канала YouTube отсчёт начинается с момента подписки в приложении.', 'Final ranking keeps a full recording copy. YouTube monitoring starts from the current channel list.'))
}
let importing6 = false
async function watchUploads(c, entry) {
    const archive = c.kind === 'archive'
    let videos = await channelItems11(c)
    if (!c.enabled || !channels().includes(c)) return
    if (!c.seen) {
        c.seen = videos.map(v => v[0]);
        await save();
        entry.state = T('Ожидание', 'Waiting');
        return
    }
    let next = videos.slice().reverse().find(([key]) => !c.seen.includes(key))
    if (!next) {
        entry.state = T('Нет новых', 'Up to date');
        return
    }
    const count = videos.filter(v => !c.seen.includes(v[0])).length
    if (archive) {
        const live = await api.stream_probe(c.url.replace(/\/videos\/?$/, ''))
        if (live === 'online') {
            entry.state = T('Жду завершения эфира', 'Waiting for stream end')
            if (c.pending11) { c.pending11 = null; await save() }
            return
        }
        if (['access','quota','timeout','connection','invalid'].includes(live)) {
            entry.state=liveLabel(live)
            return
        }
        if (c.pending11?.key !== next[0]) {
            c.pending11 = {key: next[0], after: Date.now() + 120000}
            await save()
        }
        if (Date.now() < c.pending11.after) {
            entry.state = T('Жду готовности архива', 'Waiting for archive')
            return
        }
    }
    if (!c.enabled || !channels().includes(c)) return
    if (await api.pending_analysis()) {
        entry.state=T('Продолжите задачу в библиотеке','Resume task in Library')
        return
    }
    if (busy || importing6 || scanning6 || plan6) {
        entry.state = T('Анализ занят · ожидают ', 'Analyzer busy · pending ') + count
        return
    }
    importing6 = true
    try {
        entry.state = T('Загрузка', 'Downloading')
        let source
        await run(entry.state, async () => {
            source = archive ? await api.archive_video(c.url, next[0],c.height11||1080) : await api.channel_video(next[0])
        })
        if (!source || !c.enabled || !channels().includes(c)) {
            entry.state=T('Запись недоступна · повтор позже','Recording unavailable · retry later')
            return
        }
        let [id, name] = source, meta = await api.inspect(id), m = newItem(id, name, meta.duration)
        m.sourceUrl11 = archive ? archiveAddress11(c.url, next[0]) : 'https://www.youtube.com/watch?v=' + next[0]
        m.style = m.channelStyle = c.style
        rows.push(m);
        if (rows.length === 1) await choose(0);
        else list()
        const opts = {
            mode: 'peaks',
            gameVision: !!c.gameVision,
            rise: 2,
            volume: 1,
            speech: 2,
            limit: c.total || 10,
            seconds: 30,
            adaptive: true,
            smart: true,
            autoSpeech: c.autoSpeech && config.speech && prefs.features.speech
        }
        if (config.ast && prefs.features.ast && c.archiveSounds!==false) Object.assign(opts, {
            laugh: 1,
            game: 1,
            shot: 1,
            hit: 1,
            shout: 1
        })
        let events = []
        if (!archive && c.replay11) {
            entry.state=T('Читаю метки чата','Reading chat timestamps')
            events=await api.replay_chat(next[0]).catch(()=>[])
            opts.chatWeight=c.chatWeight
            opts.delay=c.delay
        }
        const job = makePlan6(opts, {chat:events}, 'source', true, [m])
        job.channel11 = {url:c.url, key:next[0], name, archive}
        await process6(job)
        if (job.tasks.length || !job.complete11) { entry.state = T('Ожидает продолжения', 'Resume analysis'); return }
        entry.state = name + (c.replay11 && !archive ? T(' · меток чата ', ' · chat marks ')+events.length : '') + (count > 1 ? T(' · осталось ', ' · pending ') + (count-1) : '')
        if (count > 1) entry.backlog = true
    } finally {
        importing6 = false
    }
}

function addSession6(streamId, result) {
    const sess = streams.get(streamId)
    let modified = false
    for (const [id, name, duration, hits, lines, stage] of result.clips) {
        if (lines?.length) cues[id] = lines
        if (stage === 'final' && hits.length) {
            const selected = current()
            rows = rows.filter(m => m.session !== streamId || !m.provisional || m.fav || m === selected || m.edited)
            at = Math.max(0, rows.indexOf(selected))
        }
        let source = newItem(id, stage === 'final' ? T('Итог · ', 'Final · ') + name : name, duration)
        source.style = source.channelStyle = sess.style
        rows.push(source)
        for (const [s, e, label] of hits) {
            const provisional = sess.whole && stage !== 'final'
            const cut = newItem(id, name, duration, s, e, (provisional ? T('Черновой · ', 'Preview · ') : '') + label, false)
            Object.assign(cut, {
                provisional,
                session: streamId,
                style: sess.style ? {
                    ...sess.style
                } : undefined
            })
            rows.push(cut)
            if (!provisional) enqueueAuto(cut, 'live')
        }
        modified = true
    }
    return modified
}


Object.assign(extras, {
    autoCam: false,
    camFit: 'auto',
    camHeight: 100,
    autoLabels: false,
    cinema: false,
    barTop: false,
    randomLoop: false,
    fps60: false,
    bounce: false,
    finale: false,
    hitVolume: 40,
    logoSize: 13,
    logoX: 50,
    logoY: 76,
    adTimes: '',
    adAlign: false,
    adFreeze: false,
    adTone: 'none',
    adSize: 50,
    adX: 50,
    adY: 50,
    adVolume: 100,
    adSpeed: 100,
    autoBlur: false,
    moveMask11: false,
    moveCam11: false,
    masks: [],
    titleX: 50,
    titleSize: 9,
    lowerText: '',
    lowerSize: 6,
    lowerX: 50,
    lowerY: 85,
    lowerTime: 0,
    textEdge: '#101010',
    partSeparate: false,
    partX: 75,
    partY: 10,
    vary: false,
    varyangle: 3,
    varyhue: 14,
    varyzoom: 6,
    loopChoice: ''
})
let gallery6 = {}

function cameraOptions6() {
    return duo(boolField('cinema', 'Умное кино', 'Smart cinema') + boolField('autoCam', 'Искать вебку в каждом клипе', 'Detect camera per cut') + boolField('moveCam11','Отслеживать найденную вебку','Track detected camera') + boolField('autoLabels', 'Текст вне вебки', 'Adapt text placement') + boolField('barTop', 'Прогресс сверху', 'Top progress strip')) +
        duo(numberField('camHeight', 'Высота вебки, %', 'Camera height, %', 5, 100) + label(T('Поля вебки', 'Camera padding'), entries6('fx_camFit', [
            ['auto', 'Авто', 'Auto'],
            ['black', 'Чёрные', 'Black'],
            ['blur', 'Размытые', 'Blur']
        ], state.camFit))) +
        hint(T('Умное кино чередует общий план и кадр по лицу. Проверьте результат в тестовом рендере.', 'Smart cinema switches between a wide view and a face crop. Check the test render.')) +
        group6(T('Разные эффекты для клипов', 'Vary effects across clips'), boolField('vary', 'Случайные значения в пределах', 'Randomize within range') + duo(numberField('varyangle', 'Угол ±', 'Tilt ±', 0, 8) + numberField('varyhue', 'Цвет ±', 'Hue ±', 0, 90) + numberField('varyzoom', 'Масштаб +', 'Zoom +', 0, 50)))
}

function textOptions6() {
    return group6(T('Дополнительные надписи', 'Extra titles'),
        duo(numberField('titleSize', 'Размер верхней', 'Title size', 2, 18) + field('fx_textEdge', T('Обводка', 'Outline'), state.textEdge, 'color')) +
        field('fx_lowerText', T('Текст снизу', 'Lower title'), state.lowerText) +
        duo(numberField('lowerSize', 'Размер', 'Size', 2, 18) + numberField('lowerTime', 'Длительность, с', 'Duration, s', 0, 180)) +
        boolField('partSeparate', 'Номер отдельно от заголовка', 'Separate part number'), true) + btn6('layout6', T('Разместить на кадре', 'Position on frame'))
}

function adOptions6() {
    return group6(T('Время и вид вставок', 'Insert timing and appearance'),
            field('fx_adTimes', T('Моменты через запятую, например 5, 0:18', 'Times separated by commas, e.g. 5, 0:18'), state.adTimes) +
            duo(boolField('adAlign', 'В конце фразы', 'Near phrase end') + boolField('adFreeze', 'Стоп-кадр с продолжением', 'Pause then resume')) +
            duo(numberField('adSize', 'Размер, %', 'Size, %', 5, 100) + numberField('adSpeed', 'Скорость, %', 'Speed, %', 50, 200) + numberField('adVolume', 'Громкость, %', 'Volume, %', 0, 200) + label(T('Фон', 'Backdrop'), entries6('fx_adTone', [
                ['none', 'Без эффекта', 'Original'],
                ['dim', 'Затемнить', 'Dim'],
                ['blur', 'Размыть', 'Blur']
            ], state.adTone))) + btn6('layout6', T('Переместить на кадре', 'Move on frame'))) +
        boolField('autoBlur', 'Автопроверка рекламы · 3 кадра на клип', 'Auto-scan banners · 3 frames per cut') +
        boolField('moveMask11','Обновлять автомаску по ходу видео · до 16 проб','Refresh auto mask across video · up to 16 samples') +
        duo(btn6('addMask6', T('Запомнить область', 'Keep current blur')) + btn6('clearMasks6', T('Убрать все области', 'Clear all blur regions'))) + hint(T('Сохранено областей · ', 'Saved regions · ') + state.masks.length + ' / 8')
}

function galleryView6() {
    const names = ['Орбита', 'Волны', 'Пульс', 'Лабиринт', 'Лепестки', 'Каскад', 'Спираль', 'Метеор', 'Подъём']
    const cards = Object.entries(gallery6).map(([name, key], i) => {
        extraActions['motion' + i] = () => {
            updateFx();
            state.loopChoice = name;
            bgId = key;
            bg.src = '/media/' + key;
            state.bg = true;
            closeBox();
            controls();
            size()
        }
        return '<button class="' + (bgId === key ? 'on' : '') + '" data-act="motion' + i + '"><video muted playsinline loop preload="metadata" src="/media/' + key + '#t=0.1"></video>' + T(names[i], name) + '</button>'
    }).join('')
    return '<div class="loopGallery v6">' + cards + '</div>' + duo(boolField('randomLoop', 'Случайный на каждый клип', 'Shuffle per clip') + boolField('fps60', 'Экспорт 60 кадров/с', 'Export 60 fps') + boolField('finale', 'Заканчивать полным циклом', 'End at cycle boundary') + boolField('bounce', 'Прыгающий логотип', 'Bouncing logo') + numberField('hitVolume', 'Громкость ударов', 'Pulse volume', 0, 100) + btn6('layout6', T('Разместить логотип', 'Place logo')))
}
document.addEventListener('pointerover', e => {
    if (e.target.matches('.loopGallery video')) e.target.play().catch(() => {})
})
document.addEventListener('pointerout', e => {
    if (e.target.matches('.loopGallery video')) e.target.pause()
})

function layout6() {
    if (!current()) return openBox()
    if (activePage === 'fx') updateFx()
    const box = $('frame'),
        ratio = box.clientWidth / Math.max(1, box.clientHeight)
    const layers = [
        ['title', state.title || T('Заголовок', 'Title')],
        ['lower', state.lowerText || T('Текст снизу', 'Lower title')],
        ['part', T('Часть 1', 'Part 1')],
        ['logo', 'Logo'],
        ['ad', T('Вставка', 'Overlay')]
    ]
    show(T('Положение слоёв', 'Layer placement'), section(hint(T('Перетащите слой. Колесо меняет размер. Пустые слои показаны для настройки.', 'Drag a layer. Scroll to resize. Empty layers are shown for positioning.')) + '<div id="canvas6"><canvas></canvas></div>' + btn6('place6', T('Применить', 'Apply'), 'prime')), 'layout', true)
    const frame = $('canvas6')
    let w = Math.min(570, innerHeight * .54 * ratio),
        h = w / ratio
    frame.style.width = w + 'px';
    frame.style.height = h + 'px'
    const canvas = frame.querySelector('canvas');
    canvas.width = Math.round(w);
    canvas.height = Math.round(h)
    let ctx = canvas.getContext('2d')
    for (let el of [video, bg])
        if (!el.hidden && el.readyState >= 2) {
            let b = el.getBoundingClientRect(),
                r = box.getBoundingClientRect(),
                x = (b.left - r.left) * w / r.width,
                y = (b.top - r.top) * h / r.height
            let width = b.width * w / r.width,
                height = b.height * h / r.height
            if (getComputedStyle(el).objectFit === 'contain') {
                let s = Math.min(width / el.videoWidth, height / el.videoHeight);
                x += (width - s * el.videoWidth) / 2;
                y += (height - s * el.videoHeight) / 2;
                width = s * el.videoWidth;
                height = s * el.videoHeight
            }
            ctx.drawImage(el, x, y, width, height)
        }
    let edits = {
        ...state
    }
    for (let [key, caption] of layers) {
        const item = document.createElement('span');
        frame.append(item);
        item.textContent = caption;
        item.className = 'position6'
        const media = key === 'logo' || key === 'ad',
            token = key === 'logo' ? state.logo : state.promo
        if (media && token) {
            let img = document.createElement('video');
            img.muted = true;
            img.src = '/media/' + token;
            img.onerror = () => {
                let image = new Image();
                image.src = img.src;
                item.replaceChildren(image)
            };
            item.replaceChildren(img)
        }
        let X = key + 'X',
            Y = key + 'Y',
            S = key + 'Size'

        function place() {
            const x = edits[X] ?? 50,
                y = edits[Y] ?? 50
            Object.assign(item.style, {
                left: x + '%',
                top: y + '%',
                transform: media ? 'translate(-' + x + '%,-' + y + '%)' : 'translate(-50%,-50%)',
                width: media ? edits[S] + '%' : 'auto',
                fontSize: media ? '12px' : Math.max(9, (edits[S] || state.titleSize) * Math.min(w, h) / 100) + 'px'
            })
        }
        place()
        item.onpointerdown = e => {
            const b = frame.getBoundingClientRect(),
                dx = e.clientX,
                dy = e.clientY,
                sx = edits[X],
                sy = edits[Y]
            drag(item, e, ev => {
                edits[X] = Math.round(clamp(sx + 100 * (ev.clientX - dx) / Math.max(10, b.width - (media ? item.clientWidth : 0)), 0, 100));
                edits[Y] = Math.round(clamp(sy + 100 * (ev.clientY - dy) / Math.max(10, b.height - (media ? item.clientHeight : 0)), 0, 100));
                place()
            })
        }
        item.onwheel = e => {
            e.preventDefault();
            if (key === 'part') return;
            edits[S] = clamp(edits[S] - Math.sign(e.deltaY), media ? 5 : 2, media ? 90 : 18);
            place()
        }
    }
    extraActions.place6 = () => {
        state = edits;
        rememberStyle();
        closeBox();
        controls();
        size()
    }
}
Object.assign(extraActions, {
    layout6,
    addMask6: () => {
        if (!state.mask || state.masks.length >= 8) throw Error(T('Сначала выделите область. Максимум 8', 'Select a region first. Maximum 8'))
        updateFx();
        state.masks = [...state.masks, [state.bx, state.by, state.bw, state.bh]];
        state.mask = false;
        adBox()
    },
    clearMasks6: () => {
        updateFx();
        state.masks = [];
        state.mask = false;
        adBox();
        size()
    }
})


let pausedDelivery6 = [],
    writes6 = Promise.resolve(),
    inFlight6 = null,
    loadedDelivery6 = false

function insideWindow6(p, now = new Date()) {
    if (!p.from || !p.to || p.from === p.to) return true
    let clock = pad(now.getHours()) + ':' + pad(now.getMinutes())
    return p.from < p.to ? clock >= p.from && clock < p.to : clock >= p.from || clock < p.to
}

function scheduleControls6(tg, yt) {
    return group6(T('Окно отправки и автодобавление', 'Delivery hours and automation'), duo(field('from6', T('С', 'From'), '00:00', 'time') + field('to6', T('До', 'Until'), '00:00', 'time')) + hint(T('Местное время. Одинаковые часы — круглосуточно.', 'Local time. Matching times allow all hours.')) +
            (yt ? check('autoY6', T('Все новые нарезки · только приватно', 'New cuts and live highlights · private only'), false) : '') +
            (tg ? duo(btn6('pair6', T('Открыть бота · Старт', 'Open bot · Start')) + btn6('botTest6', T('Тест доставки', 'Test delivery'))) + hint(T('Для подключения нужен токен собственного бота без вебхука.', 'Pairing requires your own bot token with no webhook.')) : '')) +
        btn6('manage6', T('Управление очередью', 'Manage transfers'))
}

function persist6() {
    if (!loadedDelivery6) return
    const tasks = [...pausedDelivery6, ...(inFlight6 ? [inFlight6] : []), ...delivery]
    let doc = {
        slot: 'publishing',
        items: [],
        queue: tasks.map(t => t.opts),
        options: {},
        keep: true,
        logs: historyLog.slice(0, 100),
        sent11: sent11.slice(0,500),
        plans: tasks.map(t => ({
            title: t.title,
            key11: t.key11,
            dest: t.dest,
            service: t.service,
            options: t.options,
            interval: t.interval,
            from: t.from,
            to: t.to,
            when: t.when,
            uncertain: t === inFlight6 || !!t.uncertain
        }))
    }
    writes6 = writes6.catch(() => {}).then(() => api.snapshot(doc))
    writes6.catch(() => status(T('Не удалось сохранить очередь', 'Could not save transfers')))
    return writes6
}
async function loadDelivery6() {
    try {
        let doc = await api.resume('publishing')
        if (doc) {
            historyLog = doc.logs || []
            sent11 = doc.sent11 || []
            pausedDelivery6 = doc.plans.map((t, i) => ({
                ...t,
                opts: doc.queue[i]
            }))
            if (pausedDelivery6.length) status(T('Есть отложенные отправки · Публикации', 'Pending transfers · Publishing'))
        }
        loadedDelivery6 = true
    } catch {
        status(T('Проверьте исходники очереди публикаций', 'Check pending transfer files'))
    }
}

function manage6() {
    if (sending) throw Error(T('Дождитесь текущей отправки', 'Wait for the current transfer'))
    const tasks = [...pausedDelivery6, ...delivery]
    let html = tasks.map((p, i) => {
        let paused = pausedDelivery6.includes(p)
        extraActions['editSend' + i] = () => {
            let token = pubSessions[p.service] || ''
            show(p.service, section(hint(p.dest || p.options.privacy || 'Inbox') + field('editCaption', T('Название', 'Title'), p.title) + field('resumeToken', 'Token', token, 'password', 'autocomplete="off"') + duo(field('editFrom', 'From', p.from || '00:00', 'time') + field('editTo', 'Until', p.to || '00:00', 'time')) + num('editGap', T('Интервал, с', 'Interval, s'), p.interval, 1, 86400) + btn6('proceed6', T('Подтвердить отправку', 'Review and resume'), 'prime')), 'editTransfer')
            extraActions.proceed6 = () => {
                if (!val('resumeToken')) throw Error('Token required')
                if (!confirm([p.uncertain ? T('Сначала проверьте, не доставлен ли уже клип. Повторить?', 'Check for an existing upload first. Retry?') : T('Отправить?', 'Send?'), p.service, p.dest, p.options.creator, p.when ? 'PUBLIC · ' + p.when : p.options.privacy, val('editCaption'), p.options.direct ? 'I agree to TikTok’s Music Usage Confirmation and posting requirements' : ''].filter(Boolean).join('\n'))) return
                Object.assign(p, {
                    token: val('resumeToken'),
                    title: val('editCaption'),
                    interval: number('editGap'),
                    from: val('editFrom'),
                    to: val('editTo'),
                    uncertain: false,
                    retries: 0
                })
                pausedDelivery6 = pausedDelivery6.filter(t => t !== p)
                if (!delivery.includes(p)) delivery.push(p)
                persist6();
                manage6()
            }
        }
        extraActions['removeSend' + i] = () => {
            pausedDelivery6 = pausedDelivery6.filter(t => t !== p);
            delivery = delivery.filter(t => t !== p);
            persist6();
            manage6()
        }
        extraActions['upSend' + i] = () => {
            delivery = [p, ...delivery.filter(t => t !== p)];
            persist6();
            manage6()
        }
        return section(hint((p.uncertain ? T('Проверьте доставку · ','Verify delivery · '):paused ? T('Пауза · ','Paused · '):T('Ожидает · ','Pending · ')) + p.service + ' · ' + p.title + ' · ' + (p.from || '00:00') + ' – ' + (p.to || '00:00')) + duo(btn6('editSend' + i, paused ? T('Возобновить', 'Resume') : T('Править', 'Edit')) + btn6('removeSend' + i, T('Убрать', 'Remove'))) + (!paused ? btn6('upSend' + i, T('В начало', 'Move first')) : ''))
    }).join('')
    show(T('Отправки', 'Transfers') + ' · ' + tasks.length, btn6('pub', T('К публикациям', 'Publishing')) + html + section(historyLog.slice(0, 30).map(h => '<p>' + esc(h) + '</p>').join('') + btn6('clearLog6', T('Очистить историю', 'Clear history'))), 'transfers', true)
}
Object.assign(extraActions, {
    manage6,
    clearLog6: () => {
        historyLog = [];
        sent11 = []; list()
        persist6();
        manage6()
    },
    pair6: async () => {
        if (!val('access')) throw Error('Token required')
        let el = $('chatDest');
        $('notice').textContent = T('Нажмите Старт в Telegram', 'Tap Start in Telegram');
        el.value = await api.telegram_pair(val('access'))
    },
    botTest6: async () => {
        const dest = val('chatDest')
        if (confirm(T('Отправить тест в ', 'Send a test to ') + dest + '?')) $('notice').textContent = await api.bot_test(val('access'), dest) ? '✓' : '×'
    },
    relocate6: async () => {
        if (!confirm(T('Скопировать ClipForge и его модели в другую папку? После перезапуска модели будут читаться оттуда. Оригиналы останутся.', 'Copy the EXE and ClipForge models? The new model folder takes effect on restart. Originals are preserved.'))) return
        await run(T('Копирую и проверяю файлы', 'Copying and verifying'), async () => {
            let path = await api.relocate();
            if (path) status(path)
        })
    }
})

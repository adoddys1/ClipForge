// Optional controls for local analysis and live channel monitoring.
const monitors = new Map(),
    connectionTokens = new Map()
const adv = () => prefs.advanced ??= {}
const channels = () => prefs.channels ??= []
const hint = t => '<small>' + esc(t) + '</small>'

function ensureChannel(url) {
    const u = new URL(url)
    if (u.protocol !== 'https:' || u.username || u.password || u.search || u.hash) throw Error(T('Сохраните публичный адрес канала без параметров', 'Save a public channel URL without parameters'))
    return u.href
}

function monitorPanel() {
    const f = adv()
    return '<details><summary>' + T('Автоматизация каналов', 'Channel monitoring') + ' · ' + channels().length + '</summary>' +
        hint(T('Пока ClipForge открыт. Токен чата действует до выхода.', 'While ClipForge is open. Chat token expires on exit.')) +
        channels().map((c, k) => '<div class="row"><small class="grow">' + esc(c.url) + ' · ' + esc(monitors.get(c.url)?.state || '—') + '</small>' + button('watch' + k, c.enabled ? T('Отключить', 'Disable') : T('Включить', 'Enable'), 'on') + button('forget' + k, '×') + '</div>').join('') +
        channelOptions6() + duo(num('poll', T('Проверять раз в, мин', 'Poll every, min'), f.poll || 5, 1, 180) + num('hour', T('Клипов в час', 'Clips per hour'), f.hour || 10, 1, 120)) +
        duo(num('liveWeight', T('Вес чата', 'Chat weight'), 4, 0, 10) + num('liveDelay', T('Сдвиг чата, с', 'Chat offset, s'), -3, -60, 60)) +
        check('replay11', T('YouTube · загрузить доступные метки чата','YouTube · import available chat replay times'),false) +
        check('after', T('Анализировать после эфира', 'Analyze when recording ends'), false) +
        check('liveSpeech', T('Учитывать речь Whisper', 'Include Whisper speech'), false) +
        button('schedule', T('Сохранить канал и следить', 'Save and monitor'), 'on') + '</details>'
}

function streamPlan() {
    adv().stream11={interval:number('interval'),minutes:number('minutes')};save()
    return {
        url: val('url'),
        kind: val('watchKind'),
        style: prefs.presets[+val('watchStyle')]?.style || null,
        total: number('top6'),
        whole: $('whole6').checked,
        replay11: $('replay11').checked,
        height11: +val('resolution11'),
        gameVision: $('watchGame11').checked,
        archiveSounds: $('archiveSounds11').checked,
        interval: number('interval'),
        minutes: number('minutes'),
        poll: number('poll'),
        hour: number('hour'),
        chatWeight: number('liveWeight'),
        delay: number('liveDelay'),
        after: $('after').checked,
        autoSpeech: $('liveSpeech').checked,
        scan: $('autoStream').checked || $('after').checked || $('liveSpeech').checked
    }
}

function connectChat() {
    if (!val('ircKey')) return null
    return {
        login: val('login'),
        channel: val('channel') || val('url').match(/^https:\/\/(?:www\.)?twitch\.tv\/(\w+)/i)?.[1] || '',
        token: val('ircKey').replace(/^oauth:/i, '')
    }
}
function liveLabel(code) {
    const labels = {
        checking: T('Проверяю…','Checking…'),
        online: T('Эфир доступен','Stream available'),
        offline: T('Канал не в эфире','Channel offline'),
        ended: T('Запись недоступна или эфир завершён. Попробуйте ссылку канала /live.','Recording unavailable or stream ended. Try the channel /live URL.'),
        access: T('Доступ ограничен. Проверьте публичность эфира.','Access denied. Check stream visibility.'),
        quota: T('Слишком много запросов. Повторите позже.','Rate limit reached. Try later.'),
        invalid: T('Проверьте HTTPS-ссылку на эфир','Check the HTTPS stream URL'),
        timeout: T('Сервис не ответил вовремя','Service timed out'),
        connection: T('Не удалось подключиться или связь прервалась','Connection failed or lost'),
        segment: T('Пропущен повреждённый фрагмент. См. capture.log','Damaged segment skipped. See capture.log'),
        scan: T('Записано без анализа','Recorded without analysis'),
        assembly: T('Не получилось объединить. Части сохранены','Assembly failed. Segments kept'),
        space: T('Мало места. Запись остановлена.','Recording stopped. Low disk space.'),
        scanning: T('Анализ записи…','Analyzing recording…'),
        reconnecting: T('Восстанавливаю соединение…','Reconnecting…'),
        connecting: T('Подключение…','Connecting…'),
        recording: T('Идёт запись','Recording'),
        done: T('Завершено','Finished')
    }
    return labels[code] || labels.connection
}

async function probeStream9() {
    const field = $('url'), result = $('probeResult9'), url = field.value.trim()
    if (!url) { field.focus(); return }
    result.textContent = liveLabel('checking')
    field.oninput = () => { result.textContent = '' }
    let code
    try { code = await api.stream_probe(url) }
    catch { code = 'connection' }
    if (result.isConnected && field.value.trim() === url) result.textContent = liveLabel(code)
}

async function watchChannel(c) {
    let entry = monitors.get(c.url)
    if (!c.enabled || entry?.busy || entry?.next > Date.now() || Array.from(streams.values()).some(x => x.url === c.url)) return
    entry = {
        state: T('Проверяю', 'Checking'),
        busy: true
    }
    monitors.set(c.url, entry)
    try {
        if (['feed','archive'].includes(c.kind)) return await watchUploads(c, entry)
        const probe = await api.stream_probe(c.url)
        if (!c.enabled || !channels().includes(c)) return
        entry.state = liveLabel(probe)
        if (probe === 'online') await launchStream(c, connectionTokens.get(c.url) || null, true)
    } catch {
        entry.state = T('Нет доступа', 'Unavailable')
    } finally {
        entry.next = Date.now() + (entry.backlog ? 10000 : c.poll * 60000);
        entry.busy = false
    }
}

function checkChannels() {
    for (let c of channels()) watchChannel(c)
}
async function schedule() {
    let c = streamPlan();
    c.url = ensureChannel(c.url);
    c.enabled = true;
    c.scan = true
    if (['feed','archive'].includes(c.kind)) {
        if (!confirm(T('Скачивать и анализировать новые публичные записи канала при открытом приложении?', 'Download and analyze new public uploads while the app is open?') + '\n' + c.url)) return
        const items = await channelItems11(c)
        c.seen = items.map(x => x[0])
        if (c.kind === 'archive' && items.length && confirm(T('Также обработать последнюю запись целиком, включая начало?', 'Include the latest full archive, including its beginning?') + '\n' + items[0][1])) c.seen.shift()
        c.pending11 = null
    } else if (!confirm(T('Автоматически записывать этот канал, пока ClipForge открыт, включая следующие запуски?', 'Automatically record this channel while ClipForge is open, including future launches?') + '\n' + c.url)) return
    let old = channels().find(x => x.url === c.url)
    if (old) {
        Object.assign(old, c);
        c = old
    } else channels().push(c)
    connectionTokens.set(c.url, connectChat());
    adv().poll = c.poll;
    adv().hour = c.hour
    await save();
    closeBox();
    await watchChannel(c);
    broadcastBox()
}
async function watchChange(k, remove) {
    let c = channels()[k];
    if (!c) return
    c.enabled = !remove && !c.enabled
    if (remove) {
        connectionTokens.delete(c.url);
        channels().splice(k, 1)
    }
    if (!c.enabled) monitors.delete(c.url)
    await save();
    broadcastBox();
    if (c.enabled) watchChannel(c)
}
async function launchStream(c, irc, auto) {
    let opts = c.scan ? {
        mode: 'peaks',
        smart: true,
        gameVision: !!c.gameVision,
        whole: !!c.whole,
        total: c.total || 10,
        adaptive: true,
        rise: 2,
        volume: 1,
        speech: 2,
        limit: Math.min(5, c.hour),
        seconds: Math.min(24, c.interval),
        hour: c.hour,
        chatWeight: c.chatWeight,
        delay: c.delay,
        after: c.after,
        autoSpeech: c.autoSpeech && config.speech && prefs.features.speech,
        lang: prefs.lang || ''
    } : null
    if (opts && prefs.features.ast && config.ast) Object.assign(opts, {
        laugh: 1,
        shout: 1,
        game: 1,
        shot: 1,
        hit: 1
    })
    if (irc && !opts) throw Error(T('Включите поиск моментов', 'Enable scanning'))
    let [id, path] = await api.start_stream(c.url, c.interval, c.minutes, opts, irc)
    streams.set(id, {
        path,
        url: c.url,
        whole: !!opts?.whole,
        style: c.style,
        state: '…',
        auto
    });
    stream = true;
    livePath = path
    if (!auto) closeBox()
    $('broadcast').classList.add('live');
    pollStream(id)
}
async function record() {
    if(val('watchKind')!=='live') return schedule()
    return launchStream(streamPlan(), connectChat(), false)
}

function searchExtras(f) {
    return field('keywords', T('Запрос · кадр, смысл или точная фраза', 'Query · visual, meaning or exact phrase')) +
        hint(T('CLIP лучше понимает английский. Для смысла нужны субтитры или Whisper.', 'CLIP works best in English. Semantic search needs captions or Whisper.')) +
        duo(label(T('Точность', 'Quality'), select('precision', {
            fast: T('Быстро', 'Fast'),
            balanced: T('Баланс', 'Balanced'),
            deep: T('Подробно', 'Detailed')
        }, f.precision || 'balanced')) + num('chatWeight', T('Вес чата', 'Chat weight'), f.chatWeight ?? 2, 0, 10)) +
        duo(check('autoSpeech', T('Сначала Whisper', 'Run Whisper first'), f.autoSpeech && config.speech) + check('gambling', T('Пропустить казино', 'Exclude gambling'), f.gambling) + check('intro', T('Пропустить общие заставки', 'Skip shared intros'), f.intro) + check('rate', T('Оценить части', 'Rank parts'), f.rate)) +
        check('entire', T('По длительности без лимита частей', 'Split entire file by duration'), false)
}

function fetchOptions(f) {
    f.precision = val('precision')
    f.step = {
        fast: 10,
        balanced: 4,
        deep: 1
    } [f.precision]
    f.deep = f.deep || f.precision === 'deep';
    f.chatWeight = number('chatWeight')
    for (let k of ['intro', 'rate', 'entire', 'gambling', 'autoSpeech']) f[k] = $(k).checked
    if ((f.mode === 'clip' || f.mode === 'e5') && (!config[f.mode] || !prefs.features[f.mode])) throw Error(T('Включите модель в настройках', 'Enable the model in Settings'))
    if (f.autoSpeech && (!config.speech || !prefs.features.speech)) throw Error(T('Сначала подключите Whisper', 'Enable Whisper first'))
    if (f.mode === 'clip' && !val('keywords')) throw Error(T('Опишите нужную сцену', 'Describe the desired scene'))
    if (f.mode === 'e5' && !val('keywords')) throw Error(T('Введите тему реплики', 'Enter a topic'))
    if (f.precision === 'fast')
        for (let k in events()) f[k] = 0
}
async function initAutomation() {
    checkChannels();
    setInterval(checkChannels, 30000)
}

// ClipForge 1.1 • local workflows
function channelItems11(c) {
    return c.kind === 'archive' ? api.archive_feed(c.url) : api.channel_feed(c.url)
}
function archiveAddress11(url, id) {
    const u = new URL(url)
    return u.hostname.endsWith('twitch.tv') ? 'https://www.twitch.tv/videos/' + id :
        'https://kick.com/' + u.pathname.split('/')[1] + '/videos/' + id
}
async function finishChannel11({url, key, name, archive}) {
    await checkpoint(true,'new',null,(archive ? T('Запись','Archive') : 'YouTube') + ' · ' + name)
    const c = channels().find(c => c.url === url)
    if (!c) return
    c.seen = [key,...(c.seen || []).filter(k=>k!==key)].slice(0,500)
    c.pending11 = null
    await save()
}
function genres11(f) {
    return group6(T('Добавить категории','Add scene types'),duo(['dialogue','humor','conflict','intrigue','emotion','action'].map((k,i)=>
        check('genre11_'+k,T(['Диалог','Юмор','Конфликт','Интрига','Эмоции','Экшен'][i],k),k!==f.category && !!f.categories?.includes(k))).join('')))
}
function rankWindows11(hits, f, lines) {
    const grade = h=> +(h[2].match(/(\d+(?:\.\d+)?)\/10$/)?.[1]||0) + (/^Фраза/.test(h[2]) ? 12 : 0)
    const selected = [], seen = new Set()
    const pending=hits.slice().sort((x,y)=>grade(y)-grade(x))
    while(pending.length){
        // Equal ratings are spread across the recording, avoiding a first-hour bias.
        let best=0, spacing=-1
        if(selected.length) for(let j=0;j<pending.length && grade(pending[j])===grade(pending[0]);j++){
            const distance=Math.min(...selected.map(x=>Math.abs(x[0]-pending[j][0])))
            if(distance>spacing){spacing=distance;best=j}
        }
        const hit=pending.splice(best,1)[0]
        const [a,b] = hit
        if (selected.some(([x,y])=>Math.min(y,b)>Math.max(x,a)||Math.abs(a-x)<(f.gap||0))) continue
        if (f.unique !== false && !/^Фраза/.test(hit[2])) {
            const text = lines.filter(l=>a<=l[0]&&l[0]<b).map(l=>l[2]).join(' ').toLowerCase().replace(/[^\p{L}\d]+/gu,' ').trim()
            if (text.split(' ').length>=5) {
                if (seen.has(text)) continue
                seen.add(text)
            }
        }
        selected.push(hit)
        if (selected.length >= f.limit) break
    }
    return selected
}
async function scanTask11(plan,task,avoid,n) {
    const {id,a,b} = task, {f,extra,tasks} = plan
    const base = n-tasks.length
    const savePart = async()=> { if (plan.stored) await checkpoint(true,'analysis',plan) }
    const lines = () => cues[id] || []
    if (task.speech11 == null) task.speech11 = f.autoSpeech && !lines().some(l=>l[0]<b && l[1]>a) ? a : b
    while (task.speech11 < b) {
        const stop = Math.min(b,task.speech11+300)
        const part = await api.speech_range(id,task.speech11,stop,prefs.lang||'')
        cues[id] = [...lines(),...part].sort((x,y)=>x[0]-y[0])
        task.speech11 = stop
        await savePart()
        if (hold6) return null
    }
    const detect = (x,y,i,count) => api.detect(id,x,y, {
        ...f, ...extra, chat:(extra.chat||f.chat||[]).filter(t=>t>=x-120&&t<=y+120), batch:[base*count+i,n*count],exclude:avoid
    },lines().filter(r=>r[0]<y && r[1]>x))
    if (b-a<=300 || f.mode!=='peaks') return detect(a,b,0,1)
    const count = Math.ceil((b-a)/300)
    const margin = Math.min(180,Math.max(f.maximum||0,f.seconds||30))
    task.parts11 ??= []
    while(task.parts11.length<count) {
        const i = task.parts11.length
        const lo = a+i*300, hi = Math.min(b,lo+300)
        const hits = await detect(Math.max(a,lo-margin),Math.min(b,hi+margin),i,count)
        task.parts11.push(hits)
        await savePart()
        if (hold6) return null
    }
    return rankWindows11(task.parts11.flat(),f,lines())
}
async function encoder11() {
    const {available,last} = await api.encoder_status()
    show(T('Кодирование видео','Video encoding'),section(label(T('Экспорт и новые эфиры','Export and new streams'),
        select('gpu11',{auto:T('Автоматически','Automatic'),cpu:'CPU · x264',nvenc:'NVIDIA · NVENC',qsv:'Intel · Quick Sync',amf:'AMD · AMF'},adv().encoder11||'auto'))+
        hint(T('Пробное кодирование прошли ','Probe passed · ')+[...available,'CPU'].join(', ').toUpperCase())+
        hint(T('Последний экспорт · ','Last export · ')+last)+
        hint(T('При сбое экспорта или старта записи повторим на CPU. Фильтры и анализ работают отдельно.','Falls back to CPU on export or recording startup failure. Filters and analysis use separate settings.'))+
        btn6('setEncoder11',T('Сохранить','Save'),'prime')))
}
Object.assign(extraActions,{encoder11,setEncoder11: async()=>{adv().encoder11=val('gpu11');await save();closeBox()}})

function seconds11(x) { return Number(x.toFixed(3)) }
function timing11(line) {
    const [a,b,text,ticks] = line, words = text.trim().split(/\s+/)
    return words.map((word,i)=>[word,...(ticks?.length===words.length ? ticks[i] :
        [a+(b-a)*i/words.length,a+(b-a)*(i+1)/words.length])])
}
function words11(index) {
    const m=current()
    if (!m) return openBox()
    const lines=allCues(), t=video.currentTime
    const ix=lines.map((l,i)=>i).filter(i=>inCut(lines[i],m))
    if (!ix.length) return cueEdit(-1)
    if (!ix.includes(index)) index=ix.find(i=>lines[i][1]>t) ?? ix.at(-1)
    const line=lines[index], words=timing11(line)
    show(T('Слова в реплике','Caption words'),section(
        label(T('Реплика','Caption'),select('pickLine11',Object.fromEntries(ix.map(i=>[i,fmt(lines[i][0])+' · '+lines[i][2]])),index))+
        hint(T('Очистите слово для удаления. Время в исходнике, с. Изменения видны во всех клипах из этого файла.','Clear a word to delete it. Source time in seconds. Edits apply to all clips from this source.'))+
        words.map(([word,a,b],i)=>'<div class="word11">'+field('w11_'+i,T('Слово','Word'),word)+
        num('wa11_'+i,'A',a,0,m.duration,.001)+num('wb11_'+i,'B',b,0,m.duration,.001)+
        btn6('seek11_'+i,'▶')+'</div>').join('')+
        duo(field('insert11',T('Вставить на курсоре','Insert at playhead'))+num('pos11',T('Курсор, с','Playhead, s'),seconds11(t),0,m.duration,.001))+
        btn6('saveWords11',T('Сохранить','Save'),'prime')), 'words11',true)
    $('pickLine11').onchange=()=>words11(+val('pickLine11'))
    words.forEach((v,i)=>extraActions['seek11_'+i]=()=>{
        const a=number('wa11_'+i)
        seek(a); $('pos11').value=a
    })
    extraActions.saveWords11=()=>{
        const parts=words.map((_,i)=>[val('w11_'+i),number('wa11_'+i),number('wb11_'+i)]).filter(x=>x[0])
        const extra=val('insert11')
        if (extra) {
            const a=number('pos11')
            const inside=parts.find(x=>x[1]<=a&&a<x[2])
            const next=parts.find(x=>x[1]>a)?.[1]??Math.min(m.hi,lines[index+1]?.[0]??m.hi)
            let end=Math.min(next,a+.35)
            if (inside) {
                if (inside[1]===a) {end=(a+inside[2])/2;inside[1]=end}
                else {end=inside[2];inside[2]=a}
            }
            parts.push([extra,a,end]); parts.sort((x,y)=>x[1]-y[1])
        }
        let last=lines[index-1]?.[1] ?? 0
        for (const [word,a,b] of parts) {
            if (/\s/.test(word)||!(a>=last-.001&&b>a&&b<= (lines[index+1]?.[0]??m.duration)+.001))
                throw Error(T('По одному слову. Проверьте порядок и пересечения времени.','One word per field. Check order and overlapping times.'))
            last=b
        }
        if (parts.length) lines[index]=[parts[0][1],parts.at(-1)[2],parts.map(r=>r[0]).join(' '),parts.map(r=>r.slice(1))]
        else lines.splice(index,1)
        closeBox();transcript();paint()
    }
}
function trims11() {
    const m=current()
    if(!m) return openBox()
    const o=optionsFor(m), length=m.hi-m.lo
    let cuts=structuredClone(o.manualCuts), marks=o.adTimes ? o.adTimes.split(',').filter(s=>s.trim()).map(s=>s.split(':').reduce((n,v)=>60*n+Number(v),0)) : [Number(o.adTime??1)]
    let pos=Math.min(length,Math.max(0,video.currentTime-m.lo))
    let revision=0
    function opts() {return {...o,manualCuts:cuts,adTimes:marks.join(',')}}
    async function summary() {
        const token=++revision
        const plan=await api.cut_timeline(opts())
        if(token===revision && $('metrics11')) $('metrics11').textContent=T('После монтажа · ','Final length · ')+seconds11(plan.duration)+' s'+(plan.times.length?'  /  '+plan.times.map(seconds11).join(', ')+' s':'')
    }
    function render() {
        show(T('Вырезки и вставки','Cuts and inserts'),section(
            hint(T('Время от начала клипа. Исходный файл сохраняется.','Seconds from clip start. Source file stays intact.'))+
            '<div id="metrics11" role="status"></div><div class="trim11">'+cuts.map(([x,y])=>'<i style="left:'+Math.max(0,(x-m.lo)*100/length)+'%;width:'+(y-x)*100/length+'%"></i>').join('')+'</div>'+
            field('cursor11',T('Курсор','Playhead'),pos,'range','min="0" max="'+length+'" step=".01"')+
            duo(num('ca11',T('От, с','From, s'),seconds11(pos),0,length,.001)+num('cb11',T('До, с','To, s'),seconds11(Math.min(length,pos+1)),0,length,.001))+
            duo(btn6('a11',T('Курсор → начало','Cursor → start'))+btn6('b11',T('Курсор → конец','Cursor → end')))+
            btn6('addCut11',T('Вырезать интервал','Remove range'))+
            cuts.map(([a,b],i)=>btn6('undoCut11_'+i,'↶  '+seconds11(a-m.lo)+' – '+seconds11(b-m.lo)+' s')).join('')+
            (o.promo ? group6(T('Маркеры вставок','Insert markers'),marks.map((x,i)=>'<div class="row">'+
              field('mark11_'+i,'#'+(i+1),x,'range','min="0" max="'+Math.max(.01,length-.05)+'" step=".01"')+
              '<output id="out11_'+i+'">'+seconds11(x)+'</output>'+ (marks.length>1?btn6('removeMark11_'+i,'×'):'')+'</div>').join('')+
              btn6('insertMark11',T('Вставка на курсоре','Insert at cursor')),true) : '')+
            duo(btn6('words11',T('Слова','Words'))+btn6('applyCuts11',T('Применить','Apply'),'prime'))),'trims11',true)
        $('cursor11').oninput=e=>{pos=+e.target.value;seek(m.lo+pos)}
        extraActions.a11=()=>$('ca11').value=seconds11(pos)
        extraActions.b11=()=>$('cb11').value=seconds11(pos)
        cuts.forEach((_,i)=>extraActions['undoCut11_'+i]=()=>{cuts.splice(i,1);render()})
        extraActions.addCut11=async()=>{
            const a=number('ca11'), b=number('cb11')
            if (!(0<=a && a<b && b<=length+.001)) throw Error(T('Проверьте границы','Check range'))
            const proposed=[...cuts,[m.lo+a,Math.min(m.hi,m.lo+b)]].sort((a,b)=>a[0]-b[0])
            await api.cut_timeline({...opts(),manualCuts:proposed})
            cuts=proposed;render()
        }
        if(o.promo) marks.forEach((_,i)=>{
            $('mark11_'+i).oninput=e=>{
                marks[i]=+e.target.value
                $('out11_'+i).textContent=marks[i]
                seek(m.lo+marks[i]);summary().catch(error)
            }
            extraActions['removeMark11_'+i]=()=>{marks.splice(i,1);render()}
        })
        extraActions.insertMark11=()=>{if(marks.length<12) {marks.push(seconds11(pos)); render()}}
        extraActions.applyCuts11=async()=>{
            await summary()
            m.cuts11=cuts;m.edited=true
            if (o.promo) {state.adTimes=marks.join(',');m.style={...state}}
            closeBox();list();paint()
        }
        summary().catch(error)
    }
    render()
}
video.addEventListener('timeupdate',()=>{
    const m=current()
    if(!m || video.paused || video.seeking) return
    const cut=m.cuts11?.find(([a,b])=>video.currentTime>=a && video.currentTime<b)
    if(cut) seek(Math.min(cut[1],m.hi))
})
Object.assign(extraActions,{words11:()=>words11(),trims11})

let removed11=[], sent11=[]
function batchButtons11(){
    return duo(btn6('rebuild11',T('Пересобрать отмеченные','Rebuild marked'))+
        btn6('prune11',T('Оставить избранные','Keep favorites')))+
        (removed11.length?btn6('undoPrune11',T('Вернуть клипы','Undo removal')):'')
}
async function prune11(undo=false) {
    const active=current()
    const drop=rows.map((m,i)=>[m,i]).filter(([m])=>!m.original&&!m.fav)
    if(!undo && (!drop.length || !confirm(T('Убрать из проекта без удаления файлов? Клипов · ','Remove cuts from project and keep files? Clips · ')+drop.length))) return
    rememberStyle()
    if(undo) {
        for(const [m,i] of removed11) if(!rows.includes(m)) rows.splice(i,0,m)
        removed11=[]
    } else {
        removed11=drop
        rows=rows.filter(m=>m.original||m.fav)
        marked6=new Set([...marked6].filter(m=>rows.includes(m)))
    }
    at=rows.indexOf(active)
    if(at<0 && rows.length) await choose(0)
    else {list();transcript()}
    selection6()
}
function warnings11(o) {
    const issues=[], labels=[]
    if(o.title) labels.push([T('Заголовок','Title'),o.titleY|| (o.bg?o.split:75)])
    if(o.subs.length) labels.push([T('Субтитры','Captions'),o.y])
    if(o.lowerText) labels.push([T('Надпись','Lower title'),o.lowerY])
    const h=o.camFit==='auto'? (o.camWidth||34) : o.camHeight||100
    const top=(100-h)*(o.camY||0)/100
    for (const [label,y] of labels) {
        if(y>=79 && o.shape==='v') issues.push(label+' · '+T('зона описания TikTok','TikTok description area'))
        if((o.camera||o.autoCam) && y>top-5 && y<top+h+5) issues.push(label+' · '+T('возможна вебка','possible camera overlap'))
    }
    if(labels.some((l,i)=>labels.slice(i+1).some(r=>Math.abs(l[1]-r[1])<8))) issues.push(T('Надписи могут пересекаться','Text may overlap'))
    return issues.length?hint('⚠ '+issues.join(' / ')):''
}
function identity11(m,plan) {
    return JSON.stringify([plan.service,plan.dest||'',m.sourceUrl11||m.name,Math.round(m.duration*100),Math.round(m.lo*100),Math.round(m.hi*100),m.sourceOffset11||0])
}
function unique11(key,manual) {
    const pending=[...delivery,...pausedDelivery6,inFlight6].some(t=>t?.key11===key)
    if(pending) {status(T('Клип уже в очереди','Already queued'));return false}
    if(sent11.includes(key)) return manual && confirm(T('Этот фрагмент уже отправлялся. Повторить?','Already sent. Send again?'))
    return true
}
function rememberSend11(key) {
    if(key) sent11=[key,...sent11.filter(v=>v!==key)].slice(0,500)
}
function deliveryBadge11(m) {
    const tail=JSON.parse(identity11(m,{})).slice(2)
    const states=new Map()
    function add(key,label) {
        if (!key) return
        let data
        try {data=JSON.parse(key)} catch {return}
        if(!Array.isArray(data))return
        if(tail.every((v,i)=>data[i+2]===v)) states.set(data[0],label)
    }
    sent11.forEach(k=>add(k,'✓'))
    pausedDelivery6.forEach(p=>add(p.key11,p.uncertain?'?':'Ⅱ'))
    delivery.forEach(p=>add(p.key11,'…'))
    add(inFlight6?.key11,'↑')
    return states.size?'<small class="badge11">'+esc(Array.from(states,([s,l])=>s+' '+l).join(' · '))+'</small>':''
}
function accountHelp11(service) {
    const help=service==='telegram'?T('В @BotFather создайте бота. Введите токен и нажмите «Старт» в разделе отправки. Проверьте получателя перед тестом.','Create a bot in @BotFather. Enter its token, open Start under delivery and verify the recipient before testing.'):
        (service==='youtube'?T('Нужен собственный OAuth-клиент Google с YouTube Data API. Видео по умолчанию приватные.','Use your own Google OAuth client with YouTube Data API. Uploads default to private.'):
        T('Нужно приложение TikTok с доступом к загрузке. Сначала отправьте в черновики.','Use a TikTok app with upload access. Start with inbox drafts.'))+
        T(' Укажите адрес возврата из раздела входа. Для повторного входа откройте его снова.',' Register the callback shown under sign-in. Reopen it to reconnect.')
    return group6(T('Подключение · ','Connect · ')+service,hint(help)+btn6('connect11',T('Перейти к подключению','Go to connection')))
}
function publicSource11(url) {
    const u=new URL(url)
    const v=u.searchParams.get('v')
    u.hash='';u.search=''
    if(v && u.hostname.endsWith('youtube.com')) u.searchParams.set('v',v)
    return u.href
}
async function start11(profile) {
    if(!current()) {
        const d=await api.pick()
        if(!d)return
        await ingest([d])
    }
    if(current())findBox(profile)
}
Object.assign(extraActions,{
    prune11:()=>prune11(),undoPrune11:()=>prune11(true),
    videoStart11:()=>start11('video11'),filmStart11:()=>start11('film11'),
    source11:()=>api.source_moment(current().sourceUrl11,(current().sourceOffset11||0)+video.currentTime),
    connect11:()=>{
        const el=$(pubService==='telegram'?'access':'appKey')
        if(el.closest('details'))el.closest('details').open=true
        el.focus()
    },
    log11:async()=>show(T('Локальные ошибки','Local issues'),section(hint(T('Только время, версия и раздел.','Time, version and area only.'))+'<pre>'+esc((await api.issue_log()).join('\n')||'—')+'</pre>')),
    update11:async()=>{
        if (streams.size||sending||delivery.length||plan6) throw Error(T('Сначала завершите задачи','Finish active tasks first'))
        if(!confirm(T('Проверить обновление и при наличии новой версии перезапустить приложение?','Check for updates and restart if available?')))return
        await run(T('Проверка обновлений','Checking updates'),async()=>{
            if(rows.length)await checkpoint(true)
            if(!await api.restart_update()) status(T('Новых версий нет','Up to date'))
        })
    }
})

let lastArchive11=''
function resolution11(){
    return label(T('Архив Twitch / Kick · максимум','Twitch / Kick replay · up to'),select('resolution11',{160:'160p',360:'360p',480:'480p',720:'720p',1080:'1080p'},1080))
}
function archiveButton11(){
    return btn6('archiveList11',lastArchive11 ? T('Добрать запись · ','Recover replay · ')+lastArchive11 : T('Открыть архив Twitch / Kick','Open Twitch / Kick archive'))
}
extraActions.archiveList11=async()=>{
    const url=ensureChannel(val('url')||lastArchive11)
    $('notice').textContent=T('Ищу записи…','Loading archives…')
    const items=await api.archive_feed(url)
    if(!items.length) throw Error(T('Нет доступных записей','No available archives'))
    if(activePage!=='live') return
    show(T('Архив','Archive'),section(hint(T('Скачайте полную запись отдельным исходником, чтобы восстановить начало или пропуски.','Download the full replay as a separate source to recover gaps or a missed start.'))+
        label(T('Запись','Recording'),select('pickArchive11',Object.fromEntries(items.map(([key,name],i)=>[i,name+' · '+key])),0))+
        resolution11()+btn6('loadArchive11',T('Скачать и открыть поиск','Download and open search'),'prime')))
    extraActions.loadArchive11=async()=>{
        const key=items[+val('pickArchive11')][0]
        const cap=+val('resolution11')
        let source
        await run(T('Загружаю запись','Fetching replay'),async()=>{source=await api.archive_video(url,key,cap)})
        if(!source)return
        const n=rows.length
        await ingest([source])
        if(rows.length<=n)return
        rows[n].sourceUrl11=archiveAddress11(url,key)
        await choose(n)
        findBox('video11')
    }
}

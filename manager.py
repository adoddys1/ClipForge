"""ClipForge Manager. Local build, verification and explicit GitHub handoff."""
import hashlib, json, os, queue, re, shutil, subprocess, sys, tempfile, threading, webbrowser
from pathlib import Path

FROZEN=getattr(sys,'frozen',False)
ROOT=Path(sys.executable if FROZEN else __file__).resolve().parent
if FROZEN and ROOT.name=="dist" and (ROOT.parent/"release.py").exists():
    ROOT=ROOT.parent
DIST=ROOT/"dist"
PY=ROOT/".venv/Scripts/python.exe"
LOG=ROOT/"manager.log"
WEB="https://github.com/adoddys1/ClipForge"
SOURCE="""LICENSE README.md Run.cmd Setup.ps1 acceleration.py advanced.py app.ico automation.js banner.py broadcast.py build.ps1 clipforge.py compositor.py connections.py discovery.py editor.css editor.html editor.js engine.py extensions.js finishing.py intelligence.py library6.py motion.py perception.py production.py providers.py requirements.txt rings.mp4 rings.py semantic.py settings.py sharing.py studio6.js test_app.py test_media.py test_v5.py test_v6.py release.py modelcheck.py storage.py weights_manifest.py test_v7.py test_v8.py test_v9.py test_patch.py test_v11.py gameplay.py archives.py encoding11.py studio11.js styles.json manager.py requirements-lock.txt Manager.cmd NOTES.md .github/workflows/release.yml .gitignore MANAGER-RU.md test_manager.py""".split()+["motion/"+n+".mp4" for n in "cascade maze orbit petals pulse spiral weave drop vault".split()]
events=queue.Queue()


def stamp():
    source=(ROOT/"release.py").read_text("utf-8-sig")
    version=re.search(r'^VERSION = "(\d+\.\d+\.\d+)"',source,re.M)[1]
    beta=re.search(r'^BETA = (True|False)',source,re.M)[1]=="True"
    return version,beta


def identity():
    v,b=stamp()
    return "v"+v+("-beta" if b else ""),"ClipForge-"+("0.7" if v=="0.7.0" and b else v)+".exe"


def digest(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def sources():
    return {f:digest(ROOT/f) for f in SOURCE}


def log(s):
    events.put(s)
    if not FROZEN and sys.stdout:
        try: print(s,flush=True)
        except UnicodeEncodeError: print(ascii(s),flush=True)
    with LOG.open('a',encoding='utf8') as f:f.write(s+'\n')


def run(*args,timeout=2400):
    env=dict(os.environ,PYTHONUTF8='1',PYINSTALLER_RESET_ENVIRONMENT='1')
    env['PATH']=str(PY.parent)+';'+env['PATH']
    p=subprocess.run([str(x) for x in args],cwd=ROOT,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                     creationflags=subprocess.CREATE_NO_WINDOW,timeout=timeout)
    out=p.stdout.decode('utf8','replace').strip()
    if out:
        with LOG.open('a',encoding='utf8') as f:f.write(out+'\n')
    if p.returncode:
        raise RuntimeError(f"{Path(args[0]).name} ({p.returncode})\n"+out[-350:]+"\nСм. manager.log")
    return out


def setup():
    if not PY.exists():
        run("py","-3.12","-m","venv",".venv")
    run(PY,"-m","pip","install","-r","requirements-lock.txt")
    if not (ROOT/"ffmpeg.exe").exists():
        ff=run(PY,"-c","import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())")
        shutil.copyfile(ff,ROOT/"ffmpeg.exe")


def freeze(*args):
    # Never reuse Python bytecode collected by an interrupted or rejected build.
    work = ROOT / "build"
    work.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=work, prefix="package-") as fresh:
        run(PY, "-m", "PyInstaller", "--workpath", fresh, *args)


def package():
    libs=run(PY,"-c","import av,pathlib;print(pathlib.Path(av.__file__).resolve().parent.parent/'av.libs')")
    args = ['--noconfirm', '--onefile', '--windowed', '--name', '$exe', '--icon', 'app.ico', '--add-data', 'editor.html:.', '--add-data', 'editor.css:.', '--add-data', 'editor.js:.', '--add-data', 'automation.js:.', '--add-data', 'extensions.js:.', '--add-data', 'studio6.js:.', '--add-data', 'studio11.js:.', '--add-data', 'rings.mp4:.', '--add-data', 'motion:motion', '--add-binary', 'ffmpeg.exe:.', '--hidden-import', 'webview.platforms.edgechromium', '--hidden-import', 'webview.platforms.winforms', '--hidden-import', 'clr', '--hidden-import', 'pythonnet', '--collect-all', 'pythonnet', '--collect-all', 'clr_loader', '--exclude-module', 'tkinter', '--exclude-module', 'PyQt6', '--collect-all', 'ctranslate2', '--collect-data', 'faster_whisper', '--collect-all', 'av', '--add-binary', '$avlibs/*.dll:av.libs', '--collect-binaries', 'onnxruntime', '--copy-metadata', 'faster-whisper', '--collect-submodules', 'onnxruntime.capi', '--exclude-module', 'torch', '--exclude-module', 'tensorflow', '--exclude-module', 'transformers', '--exclude-module', 'matplotlib', '--exclude-module', 'PySide6', '--exclude-module', 'gi', '--exclude-module', 'qtpy', 'clipforge.py']
    args=[a.replace("$avlibs",libs).replace("$exe",identity()[1][:-4]) for a in args]
    freeze(*args)


def test():
    if not shutil.which("node"):
        raise ValueError("Установите Node.js LTS с nodejs.org и снова откройте Manager.")
    if not PY.exists() or not (ROOT/'ffmpeg.exe').exists():
        log("Первая настройка · требуется Python 3.12 и интернет")
        setup()
    log("Проверка Python, JS и монтажа…")
    run(PY,'-m','pip','check')
    for f in SOURCE:
        if f.endswith(".js"):run('node','--check',f)
    result=run(PY,'-m','unittest','discover','-v')
    log(' · '.join(result.splitlines()[-3:]))


def verify():
    try:
        receipt=json.loads((DIST/'verified.json').read_text('utf8'))
        if (not isinstance(receipt, dict) or not isinstance(receipt.get("exe"), dict)
                or not isinstance(receipt.get("source"), dict) or not isinstance(receipt.get("tag"), str)):
            raise ValueError()
    except (OSError,ValueError):
        raise ValueError("Нет проверенной сборки. Нажмите «1 Проверить и собрать».") from None
    tag,name=identity()
    if receipt['tag']!=tag or receipt['source']!=sources() or any(
        not (DIST/f).is_file() or digest(DIST/f)!=receipt['exe'].get(f) for f in (name,"ClipForge-Manager.exe")):
        raise ValueError("Файлы изменились. Сначала соберите версию заново.")


def build():
    tag,name=identity()
    before=sources()
    DIST.mkdir(exist_ok=True)
    (DIST/'verified.json').unlink(missing_ok=True)
    test()
    log("Сборка редактора · несколько минут…")
    package()
    log("Проверка MP4 в собранном EXE…")
    run(DIST/name,"--smoke-test",timeout=240)
    log("Сборка Manager…")
    # Keep the running manager outside dist during the rebuild.
    if FROZEN and Path(sys.executable).parent==DIST:
        raise RuntimeError("Запустите Manager.cmd из исходников.")
    freeze("--noconfirm","--onefile","--windowed","--icon","app.ico","--name","ClipForge-Manager","manager.py")
    run(DIST/"ClipForge-Manager.exe","--smoke-test",timeout=120)
    if before!=sources():raise ValueError("Код изменился во время сборки. Повторите.")
    hashes={f:digest(DIST/f) for f in (name,"ClipForge-Manager.exe")}
    (DIST/"SHA256SUMS.txt").write_text(''.join(f"{h}  {f}\n" for f,h in hashes.items()),encoding='ascii',newline='\n')
    (DIST/"metadata.txt").write_text(tag+" "+name+"\n",encoding="ascii",newline="\n")
    (DIST/"verified.json").write_text(json.dumps(dict(tag=tag,source=before,exe=hashes)),encoding='utf8')
    verify()
    log("Готово · "+name)


def git(*args):
    return run("git",*args,timeout=300)


def changes():
    verify()
    if not (ROOT/'.git').exists() or git('branch','--show-current')!='main':
        raise ValueError("Запустите Manager из рабочей копии Git, ветка main.")
    if git("remote","get-url","--push","origin").removesuffix(".git")!=WEB:
        raise ValueError("Неверный адрес GitHub.")
    if git('diff','--cached','--name-only'):
        raise ValueError("Уже есть подготовленные изменения Git. Проверьте их отдельно.")
    if git('ls-remote','origin','refs/tags/'+identity()[0]):
        raise ValueError("Версия уже опубликована. Выберите новый номер.")
    files=git('status','--porcelain','--',*SOURCE)
    head=git('rev-parse','HEAD')
    remote=git('ls-remote','origin','refs/heads/main').split()[0]
    retry=git("log","-1","--format=%s")=="[draft] "+identity()[0] and git("rev-parse","HEAD^")==remote if head!=remote and not files else False
    if remote!=head and not retry:raise ValueError("Ветки расходятся. Автоперезапись отключена.")
    if not files and not retry:raise ValueError("Изменений нет. Повторный запуск доступен в Actions → Run workflow.")
    return files or "Повторить отправку "+head


def push(expected):
    if changes()!=expected:raise ValueError("Изменения обновились. Проверьте список.")
    if expected.startswith("Повторить отправку "):
        log("Повтор отправки")
    else:
        git("add","--",*SOURCE)
        git("commit","-m","[draft] "+identity()[0],"--",*SOURCE)
    verify()
    git("push","origin","HEAD:refs/heads/main")
    log("Исходники отправлены. Проверьте результат в Actions → Release.")
    webbrowser.open(WEB+"/actions/workflows/release.yml")


def bump(index,beta):
    path=ROOT/"release.py"
    v,old=stamp()
    parts=list(map(int,v.split('.')))
    if index is not None:
        parts[index]+=1
        for j in range(index+1,3):parts[j]=0
    elif not old or beta:raise ValueError("Уже стабильная версия")
    new='.'.join(map(str,parts))
    text=path.read_text("utf-8-sig").replace(f'VERSION = "{v}"',f'VERSION = "{new}"').replace("BETA = "+str(old),"BETA = "+str(beta))
    tmp=path.with_suffix(".version-tmp")
    tmp.write_text(text,"utf8",newline="\n")
    tmp.replace(path)


def gui(smoke=False):
    import tkinter as tk
    from tkinter import messagebox as box
    root=tk.Tk()
    if smoke:root.withdraw()
    root.title("ClipForge Manager")
    if (ROOT/"app.ico").exists():root.iconbitmap(str(ROOT/"app.ico"))
    root.geometry("765x630")
    root.minsize(720,580)
    bg="#10131b";fg="#edf0fc";accent="#d2ff60"
    root.configure(bg=bg)
    def label(text,size,color=fg):
        v=tk.Label(root,text=text,font=("Segoe UI",size,"bold" if size>14 else "normal"),fg=color,bg=bg,anchor="w")
        v.pack(fill='x',padx=28,pady=4)
        return v
    def row():
        f=tk.Frame(root,bg=bg)
        f.pack(fill="x",padx=25,pady=6)
        return f
    actions=[]
    def btn(frame,text,fn,primary=False):
        b=tk.Button(frame,text=text,command=fn,bg=accent if primary else "#252c3e",fg=bg if primary else fg,relief="flat",font=("Segoe UI",10,"bold"),padx=13,pady=9,cursor="hand2")
        b.pack(side="left",padx=3)
        actions.append(b)
    if not (ROOT/'release.py').exists():
        if smoke:raise RuntimeError("Missing source checkout")
        if box.askyesno("ClipForge","Manager работает из папки исходников. Открыть инструкцию на GitHub?"):
            webbrowser.open(WEB+"/blob/main/MANAGER-RU.md")
        root.destroy()
        return
    root.configure(pady=14)
    header=label("ClipForge   /   "+identity()[0],22,accent)
    label("Локальная сборка  •  Windows x64  •  adoddys1/ClipForge",10)
    def version(i):
        current,beta=stamp()
        if i is None and not beta:
            box.showinfo("Версия","Эта версия уже стабильная.")
            return
        parts=list(map(int,current.split(".")))
        if i is not None:
            parts[i]+=1
            parts[i+1:]=[0]*(2-i)
        target=".".join(map(str,parts))+("-beta" if i is not None else "")
        if box.askyesno("Версия",f"{identity()[0]} → v{target}\nОбновить номер и заголовок NOTES.md?"):
            notes=ROOT/"NOTES.md"
            body=notes.read_text("utf-8-sig")
            heading="## ClipForge "+target.replace("-beta"," Beta")
            updated=re.sub(r"^## ClipForge [^\n]+",heading,body,count=1)
            if updated==body and not body.startswith(heading):
                updated=heading+"\n\n"+body
            notes.write_text(updated,"utf8")
            bump(i,i is not None)
            header.config(text="ClipForge   /   "+identity()[0])
            log("Обновите NOTES.md перед сборкой.")
    line=row()
    btn(line,"+ Исправление",lambda:version(2))
    btn(line,"+ Функции",lambda:version(1))
    btn(line,"Из беты в стабильную",lambda:version(None))
    btn(line,"Текст релиза",lambda:subprocess.Popen(['notepad.exe',str(ROOT/'NOTES.md')]))
    busy=False
    def job(fn):
        nonlocal busy
        if busy:return
        busy=True
        for b in actions:b.config(state='disabled')
        def work():
            try:fn()
            except Exception as e:events.put("Ошибка · "+str(e))
            finally:events.put(None)
        threading.Thread(target=work,daemon=True).start()
    def prepare():
        events.put(("confirm",changes()))
    line=row()
    btn(line,"1   Проверить и собрать",lambda:job(build),True)
    btn(line,"2   На GitHub в черновик",lambda:job(prepare))
    btn(line,"3   Релизы ↗",lambda:webbrowser.open(WEB+"/releases"))
    label("GitHub Actions повторно тестирует сборку. Публикация вручную через Publish release.",10)
    line=row()
    def recheck():
        verify()
        log("Проверены исходники и обе контрольные суммы · "+identity()[0])
    btn(line,"Сверить EXE",lambda:job(recheck))
    btn(line,"Только тесты",lambda:job(test))
    btn(line,"Папка EXE",lambda:os.startfile(DIST if DIST.exists() else ROOT))
    btn(line,"Статус Actions ↗",lambda:webbrowser.open(WEB+"/actions"))
    btn(line,"Инструкция",lambda:subprocess.Popen(['notepad.exe',str(ROOT/'MANAGER-RU.md')]))
    area=tk.Text(root,height=11,bg="#191e2a",fg=fg,relief='flat',wrap="word",font=("Consolas",10),padx=12,pady=12)
    area.pack(fill='both',expand=True,padx=28,pady=10)
    def poll():
        nonlocal busy
        while not events.empty():
            item=events.get()
            if item is None:
                busy=False
                for b in actions:b.config(state='normal')
            elif isinstance(item,tuple):
                if box.askyesno("Публичный GitHub",f"Отправить исходники в {WEB} (main) и запустить создание черновика {identity()[0]}?\n\n"+item[1]):
                    root.after(100,lambda data=item[1]:job(lambda:push(data)))
            else:
                area.insert("end",item+"\n");area.see("end")
        root.after(150,poll)
    events.put("Готов к работе. Сначала проверьте текст релиза и нажмите «1».\nСборка не меняет файлы предыдущей версии с другим номером.")
    poll()
    root.protocol("WM_DELETE_WINDOW",lambda:box.showinfo("ClipForge","Дождитесь окончания операции.") if busy else root.destroy())
    if smoke:
        root.update_idletasks()
        root.destroy()
    else:root.mainloop()


if __name__=="__main__":
    os.chdir(ROOT)
    if FROZEN and len(sys.argv)==1 and PY.exists() and (ROOT/"manager.py").exists():
        subprocess.Popen([str(PY.with_name("pythonw.exe")),str(ROOT/"manager.py")],cwd=ROOT)
        sys.exit(0)
    if "--package" in sys.argv:package()
    elif "--build" in sys.argv:build()
    else:gui("--smoke-test" in sys.argv)


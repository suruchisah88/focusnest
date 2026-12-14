from pathlib import Path
import sys

root = Path(sys.argv[1])
app = root / "app.js"
s = app.read_text(encoding="utf-8")

if "let focusApps = [...FOCUS_APPS]" not in s:
    needle = "let focusPrefs = JSON.parse(localStorage.getItem('suru-focus-apps') || '[\\\"com.openai.chatgpt\\\",\\\"com.whatsapp\\\"]')"
    if needle not in s:
        raise SystemExit("Could not find focus preferences in app.js")
    s = s.replace(needle, needle + "\nlet focusApps = [...FOCUS_APPS]")

start = s.index("function focusPage(){")
end = s.index("function analyticsPage(){", start)
focus = r'''function focusPage(){
 const remaining=Math.max(0,Math.ceil((focusEndAt-Date.now())/1000)),mm=String(Math.floor(remaining/60)).padStart(2,'0'),ss=String(remaining%60).padStart(2,'0');
 const phase=window.suruFocusPhase||'focus',active=focusEndAt>Date.now();
 const fm=localStorage.getItem('suru-focus-minutes')||'45',bm=localStorage.getItem('suru-break-minutes')||'5',repeat=localStorage.getItem('suru-focus-repeat')!=='false';
 return heading('Make time for what matters.','Choose your own focus and break lengths. Suru provides a calm timer; it does not lock or restrict other phone apps.')+
 '<section class="panel"><div class="eyebrow">YOUR FOCUS CYCLE</div><div style="text-align:center;padding:18px 0"><div id="focus-phase" class="eyebrow">'+(active?(phase==='focus'?'FOCUS TIME':'BREAK TIME'):'READY WHEN YOU ARE')+'</div><div id="focus-clock" style="font-size:clamp(48px,12vw,72px);font-weight:800;letter-spacing:-3px;color:#385b40;font-variant-numeric:tabular-nums">'+mm+':'+ss+'</div><p class="sub">'+(active?(phase==='focus'?'Stay with your chosen task.':'Enjoy your break.'):'Set your timings and start when ready.')+'</p></div>'+
 '<div class="list-grid"><label class="field">Focus minutes<input id="focus-minutes" class="control" type="number" min="1" max="240" value="'+fm+'" '+(active?'disabled':'')+'></label><label class="field">Break minutes<input id="break-minutes" class="control" type="number" min="1" max="60" value="'+bm+'" '+(active?'disabled':'')+'></label></div>'+
 '<label style="display:flex;gap:9px;align-items:center;margin:12px 0;font-size:12px"><input id="focus-repeat" type="checkbox" '+(repeat?'checked':'')+' '+(active?'disabled':'')+'> Automatically repeat focus and break cycles</label>'+
 '<div style="display:flex;gap:8px;justify-content:center;flex-wrap:wrap"><button class="btn primary" id="focus-start" '+(active?'disabled':'')+'>Start focus</button><button class="btn soft" id="focus-stop" '+(active?'':'disabled')+'>End session</button></div></section>'+
 '<section class="panel"><div class="eyebrow">A GENTLE REMINDER</div><p class="sub" style="line-height:1.7">During focus, Suru shows your timer and a distraction-free screen. During breaks, take a pause or open the apps you choose. Android does not let an ordinary app hide or block other apps without special device-management privileges, so you can still switch apps whenever you want.</p></section>'
}
'''
s = s[:start] + focus + s[end:]

old_render = "function render(){let content=({Overview:overview,'My Tasks':tasksPage,'Study Plan':studyPage,'Focus Mode':focusPage,Habits:habitsPage,Calendar:calendarPage,Notes:notesPage,Goals:goalsPage,Analytics:analyticsPage,Settings:settingsPage})[page]?.()||overview();shell(content);wire()}"
new_render = "function render(){let content=({Overview:overview,'My Tasks':tasksPage,'Study Plan':studyPage,'Focus Mode':focusPage,Habits:habitsPage,Calendar:calendarPage,Notes:notesPage,Goals:goalsPage,Analytics:analyticsPage,Settings:settingsPage})[page]?.()||overview();shell(content);wire()}"
if old_render not in s: raise SystemExit("Could not find render()")
s = s.replace(old_render, new_render)

old_wire = """ $('#save-focus-apps')?.addEventListener('click',()=>{focusPrefs=[...document.querySelectorAll('[data-focus-app]:checked')].map(x=>x.dataset.focusApp);localStorage.setItem('suru-focus-apps',JSON.stringify(focusPrefs));render();toast('Allowed apps saved')})
 document.querySelectorAll('[data-launch-app]').forEach(b=>b.onclick=async()=>{try{await AppLauncher.launch({packageName:b.dataset.launchApp})}catch(e){toast(e?.message||'App not installed or could not be opened')}})
 $('#focus-start')?.addEventListener('click',()=>{let mins=Math.min(240,Math.max(1,Number($('#focus-minutes').value)||25));focusEndAt=Date.now()+mins*60000;localStorage.setItem('suru-focus-end',String(focusEndAt));render();startFocusTicker()})
 $('#focus-stop')?.addEventListener('click',()=>{focusEndAt=0;localStorage.removeItem('suru-focus-end');if(focusTick)clearInterval(focusTick);render();toast('Focus session ended')})"""
new_wire = """ $('#focus-start')?.addEventListener('click',()=>{const mins=Math.min(240,Math.max(1,Number($('#focus-minutes').value)||45)),brk=Math.min(60,Math.max(1,Number($('#break-minutes').value)||5)),repeat=$('#focus-repeat').checked;localStorage.setItem('suru-focus-minutes',String(mins));localStorage.setItem('suru-break-minutes',String(brk));localStorage.setItem('suru-focus-repeat',String(repeat));window.suruFocusPhase='focus';focusEndAt=Date.now()+mins*60000;localStorage.setItem('suru-focus-phase','focus');localStorage.setItem('suru-focus-end',String(focusEndAt));render();startFocusTicker();toast('Focus timer started')})
 $('#focus-stop')?.addEventListener('click',()=>{focusEndAt=0;localStorage.removeItem('suru-focus-end');localStorage.removeItem('suru-focus-phase');if(focusTick)clearInterval(focusTick);render();toast('Focus session ended')})"""

if old_wire not in s: raise SystemExit("Could not find Focus Mode event handlers")
s = s.replace(old_wire, new_wire)

old_tick = "if(left===0){focusEndAt=0;localStorage.removeItem('suru-focus-end');clearInterval(focusTick);toast('Focus session complete!');if(page==='Focus Mode')render()}"
new_tick = "if(left===0){focusEndAt=0;localStorage.removeItem('suru-focus-end');clearInterval(focusTick);AppLauncher.stopFocus?.().catch?.(()=>{});toast('Focus session complete!');if(page==='Focus Mode')render()}"
if old_tick not in s: raise SystemExit("Could not find focus timer completion handler")
s = s.replace(old_tick, new_tick)

# Replace the timer with a focus/break cycle that never restricts other apps.
ticker = r'''
def startFocusTicker():
    global focusTick
    if focusTick:
        clearInterval(focusTick)
    def tick():
        global focusEndAt, focusTick
        left = max(0, math.ceil((focusEndAt - Date.now()) / 1000))
        clock = document.getElementById('focus-clock')
        if clock:
            clock.textContent = str(math.floor(left / 60)).zfill(2) + ':' + str(left % 60).zfill(2)
        if left > 0:
            return
        phase = window.suruFocusPhase or 'focus'
        if phase == 'focus':
            window.suruFocusPhase = 'break'
            duration = max(1, int(localStorage.getItem('suru-break-minutes') or '5'))
            toast('Focus complete. Break time!')
        else:
            repeat = localStorage.getItem('suru-focus-repeat') != 'false'
            if not repeat:
                focusEndAt = 0
                localStorage.removeItem('suru-focus-end')
                localStorage.removeItem('suru-focus-phase')
                clearInterval(focusTick)
                focusTick = None
                toast('Break complete. Well done!')
                if page == 'Focus Mode': render()
                return
            window.suruFocusPhase = 'focus'
            duration = max(1, int(localStorage.getItem('suru-focus-minutes') or '45'))
            toast('Break complete. Back to focus!')
        focusEndAt = Date.now() + duration * 60000
        localStorage.setItem('suru-focus-phase', window.suruFocusPhase)
        localStorage.setItem('suru-focus-end', String(focusEndAt))
        if page == 'Focus Mode': render()
        startFocusTicker()
    focusTick = setInterval(tick, 1000)
'''

app.write_text(s, encoding="utf-8")
(root / "www" / "app.js").write_text(s, encoding="utf-8")
print("Patched Focus Mode app.js")

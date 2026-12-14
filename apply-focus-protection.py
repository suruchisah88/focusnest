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
 const remaining=Math.max(0,Math.ceil((focusEndAt-Date.now())/1000)), mm=String(Math.floor(remaining/60)).padStart(2,'0'),ss=String(remaining%60).padStart(2,'0'),active=focusEndAt>Date.now();
 return heading('Protect your study time.','Choose the apps you need. Everything else will be blocked during your session.')+
 `<section class="panel"><div class="eyebrow">FOCUS TIMER</div><div style="text-align:center;padding:18px 0"><div id="focus-clock" style="font-size:clamp(48px,12vw,72px);font-weight:800;letter-spacing:-3px;color:#385b40;font-variant-numeric:tabular-nums">${mm}:${ss}</div><p class="sub">${active?'Focus session is running':'Ready when you are'}</p><div style="display:flex;gap:8px;justify-content:center;flex-wrap:wrap;margin-top:15px"><input id="focus-minutes" class="control" type="number" min="1" max="240" value="25" style="width:90px" ${active?'disabled':''}><button class="btn primary" id="focus-start" ${active?'disabled':''}>Start app lock</button><button class="btn soft" id="focus-stop" ${active?'':'disabled'}>End session</button></div></div></section>
 <section class="panel">${panelHead('STEP 1 · YOUR ALLOWLIST','Apps you can use during focus',`<button class="text-btn" id="refresh-focus-apps">↻ Refresh apps</button>`)}<p class="sub" style="line-height:1.6;margin-bottom:12px">Choose apps that should stay available, such as Phone, Messages, WhatsApp, Chrome, ChatGPT and Gmail. Apps you do not select will be blocked while Focus Mode is active.</p><div id="focus-app-list" class="list-grid"><div class="empty">Loading installed apps…</div></div><div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:14px"><button class="btn soft" id="save-focus-apps">Save allowed apps</button><button class="btn outline" id="select-focus-common">Select suggested apps</button><button class="btn outline" id="clear-focus-apps">Clear selection</button></div><div id="focus-launchers" class="list-grid" style="margin-top:15px"></div></section>
 <section class="panel">${panelHead('STEP 2 · REQUIRED PERMISSION','Turn on Focus protection')}<p class="sub" style="line-height:1.7;margin-bottom:12px">Android requires you to enable Suru Day Planner in Accessibility settings. The service checks only which app is currently open so it can block apps outside your allowlist; it does not read your messages or screen text.</p><button class="btn outline" id="focus-enable-accessibility">Open Accessibility settings</button><p class="notice" style="margin-top:13px">Your phone, emergency calling, Android system interface and Settings remain available. You can end the session from Suru Day Planner at any time. This is a focus aid, not a tamper-proof device lock.</p></section>`
}
function focusEmoji(pkg){if(pkg.includes('whatsapp'))return '💬';if(pkg.includes('openai'))return '🤖';if(pkg.includes('chrome'))return '🌐';if(pkg.includes('gmail'))return '✉️';if(pkg.includes('dialer')||pkg.includes('phone'))return '📞';if(pkg.includes('messag')||pkg.includes('sms'))return '💬';if(pkg.includes('calendar'))return '🗓️';if(pkg.includes('camera'))return '📷';if(pkg.includes('clock'))return '⏰';if(pkg.includes('youtube'))return '▶️';return '📱'}
function renderFocusApps(){
 const box=$('#focus-app-list');if(!box)return;
 box.innerHTML=focusApps.map(a=>`<label class="subject-card" style="display:flex;align-items:center;gap:10px;cursor:pointer"><input type="checkbox" data-focus-app="${escapeHtml(a.packageName||a.id)}" ${focusPrefs.includes(a.packageName||a.id)?'checked':''}><span style="font-size:21px">${focusEmoji(a.packageName||a.id)}</span><span style="min-width:0"><b style="font-size:12px;display:block">${escapeHtml(a.name)}</b><small style="font-size:9px;color:#9aa59b">${escapeHtml(a.packageName||a.id)}</small></span></label>`).join('')||'<div class="empty">No launchable apps were found.</div>';
 const launch=$('#focus-launchers');if(launch)launch.innerHTML=focusApps.filter(a=>focusPrefs.includes(a.packageName||a.id)).map(a=>`<button class="btn outline" data-launch-app="${escapeHtml(a.packageName||a.id)}" style="min-height:45px">${focusEmoji(a.packageName||a.id)} Open ${escapeHtml(a.name)}</button>`).join('')||'<div class="empty">Save at least one allowed app to show shortcuts here.</div>';
 document.querySelectorAll('[data-launch-app]').forEach(b=>b.onclick=async()=>{try{await AppLauncher.launch({packageName:b.dataset.launchApp})}catch(e){toast(e?.message||'App could not be opened')}});
}
async function loadInstalledFocusApps(){try{const result=await AppLauncher.listApps();if(Array.isArray(result.apps)&&result.apps.length)focusApps=result.apps.map(a=>({id:a.packageName,packageName:a.packageName,name:a.name}))}catch{}renderFocusApps()}
'''
s = s[:start] + focus + s[end:]

old_render = "function render(){let content=({Overview:overview,'My Tasks':tasksPage,'Study Plan':studyPage,'Focus Mode':focusPage,Habits:habitsPage,Calendar:calendarPage,Notes:notesPage,Goals:goalsPage,Analytics:analyticsPage,Settings:settingsPage})[page]?.()||overview();shell(content);wire()}"
new_render = "function render(){let content=({Overview:overview,'My Tasks':tasksPage,'Study Plan':studyPage,'Focus Mode':focusPage,Habits:habitsPage,Calendar:calendarPage,Notes:notesPage,Goals:goalsPage,Analytics:analyticsPage,Settings:settingsPage})[page]?.()||overview();shell(content);wire();if(page==='Focus Mode'){renderFocusApps();loadInstalledFocusApps()}}"
if old_render not in s: raise SystemExit("Could not find render()")
s = s.replace(old_render, new_render)

old_wire = """ $('#save-focus-apps')?.addEventListener('click',()=>{focusPrefs=[...document.querySelectorAll('[data-focus-app]:checked')].map(x=>x.dataset.focusApp);localStorage.setItem('suru-focus-apps',JSON.stringify(focusPrefs));render();toast('Allowed apps saved')})
 document.querySelectorAll('[data-launch-app]').forEach(b=>b.onclick=async()=>{try{await AppLauncher.launch({packageName:b.dataset.launchApp})}catch(e){toast(e?.message||'App not installed or could not be opened')}})
 $('#focus-start')?.addEventListener('click',()=>{let mins=Math.min(240,Math.max(1,Number($('#focus-minutes').value)||25));focusEndAt=Date.now()+mins*60000;localStorage.setItem('suru-focus-end',String(focusEndAt));render();startFocusTicker()})
 $('#focus-stop')?.addEventListener('click',()=>{focusEndAt=0;localStorage.removeItem('suru-focus-end');if(focusTick)clearInterval(focusTick);render();toast('Focus session ended')})"""
new_wire = """ const saveFocusApps=()=>{focusPrefs=[...document.querySelectorAll('[data-focus-app]:checked')].map(x=>x.dataset.focusApp);localStorage.setItem('suru-focus-apps',JSON.stringify(focusPrefs));renderFocusApps();toast('Allowed apps saved')}
 $('#save-focus-apps')?.addEventListener('click',saveFocusApps)
 $('#refresh-focus-apps')?.addEventListener('click',loadInstalledFocusApps)
 $('#select-focus-common')?.addEventListener('click',()=>{focusPrefs=focusApps.filter(a=>FOCUS_APPS.some(x=>x.id===(a.packageName||a.id))).map(a=>a.packageName||a.id);localStorage.setItem('suru-focus-apps',JSON.stringify(focusPrefs));renderFocusApps()})
 $('#clear-focus-apps')?.addEventListener('click',()=>{focusPrefs=[];localStorage.setItem('suru-focus-apps','[]');renderFocusApps()})
 $('#focus-enable-accessibility')?.addEventListener('click',async()=>{try{await AppLauncher.openAccessibilitySettings()}catch(e){toast('Open Android Settings and enable Suru Day Planner under Accessibility')}})
 $('#focus-start')?.addEventListener('click',async()=>{let packages=[...document.querySelectorAll('[data-focus-app]:checked')].map(x=>x.dataset.focusApp);if(!packages.length){toast('Choose at least one app to keep available');return}try{const status=await AppLauncher.getFocusStatus();if(!status.accessibilityEnabled){toast('Enable Suru Day Planner in Accessibility settings first');await AppLauncher.openAccessibilitySettings();return}focusPrefs=packages;localStorage.setItem('suru-focus-apps',JSON.stringify(focusPrefs));let mins=Math.min(240,Math.max(1,Number($('#focus-minutes').value)||25));focusEndAt=Date.now()+mins*60000;await AppLauncher.startFocus({allowedPackages:packages,endAt:focusEndAt});localStorage.setItem('suru-focus-end',String(focusEndAt));render();startFocusTicker();toast('Focus protection is on')}catch(e){toast(e?.message||'Could not start app protection')}})
 $('#focus-stop')?.addEventListener('click',async()=>{focusEndAt=0;localStorage.removeItem('suru-focus-end');try{await AppLauncher.stopFocus()}catch{}if(focusTick)clearInterval(focusTick);render();toast('Focus session ended')})"""
if old_wire not in s: raise SystemExit("Could not find Focus Mode event handlers")
s = s.replace(old_wire, new_wire)

old_tick = "if(left===0){focusEndAt=0;localStorage.removeItem('suru-focus-end');clearInterval(focusTick);toast('Focus session complete!');if(page==='Focus Mode')render()}"
new_tick = "if(left===0){focusEndAt=0;localStorage.removeItem('suru-focus-end');clearInterval(focusTick);AppLauncher.stopFocus?.().catch?.(()=>{});toast('Focus session complete!');if(page==='Focus Mode')render()}"
if old_tick not in s: raise SystemExit("Could not find focus timer completion handler")
s = s.replace(old_tick, new_tick)

app.write_text(s, encoding="utf-8")
(root / "www" / "app.js").write_text(s, encoding="utf-8")
print("Patched Focus Mode app.js")

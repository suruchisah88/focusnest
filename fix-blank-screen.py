from pathlib import Path
import re, sys

root = Path(sys.argv[1])
www = root / "www"
www.mkdir(exist_ok=True)

# The planner must render offline. Keep cloud and native bridge modules lazy.
app = root / "app.js"
s = app.read_text(encoding="utf-8")
s = "\n".join(
    line for line in s.splitlines()
    if not line.startswith("import { createClient }")
    and not line.startswith("import { registerPlugin }")
    and not line.startswith("const AppLauncher = registerPlugin(")
) + "\n"

bootstrap = """let createClient = null;
async function loadSupabaseClient(){
 if(createClient) return createClient;
 const mod = await import('https://esm.sh/@supabase/supabase-js@2');
 createClient = mod.createClient;
 return createClient;
}
const AppLauncher = {
 async launch(args){
  const native = window.Capacitor?.Plugins?.AppLauncher;
  if(native?.launch) return native.launch(args);
  throw new Error('App launching is available in the installed Android app only.');
 }
};
"""
if "async function loadSupabaseClient()" not in s:
    s = bootstrap + s

s = s.replace("supa=createClient(url,key)", "supa=await (await loadSupabaseClient())(url,key)")
if "supa=await (await loadSupabaseClient())(url,key)" not in s:
    raise SystemExit("Could not convert Supabase startup to lazy loading")

# Older Android System WebView versions may not implement these newer APIs.
s = s.replace("const uid = () => crypto.randomUUID()",
"""const uid = () => (globalThis.crypto && typeof globalThis.crypto.randomUUID === 'function'
 ? globalThis.crypto.randomUUID()
 : 'id-' + Date.now().toString(36) + '-' + Math.random().toString(36).slice(2))""")
if "const clone = value =>" not in s:
    s = s.replace("function loadState(){",
"""const clone = value => (typeof structuredClone === 'function'
 ? structuredClone(value)
 : JSON.parse(JSON.stringify(value)));
function loadState(){""", 1)
s = s.replace("structuredClone(seed)", "clone(seed)")

# Save exactly the same startup bundle in both the source and Capacitor webDir.
app.write_text(s, encoding="utf-8")
(www / "app.js").write_text(s, encoding="utf-8")

# Native reminders use Capacitor's already-registered bridge; no CDN import at startup.
reminders = root / "focusnest-reminders.js"
if reminders.exists():
    r = reminders.read_text(encoding="utf-8")
    r = r.replace("import { registerPlugin } from 'https://esm.sh/@capacitor/core@7.4.3';\nconst NativeReminders=registerPlugin('ReminderScheduler');",
"""const NativeReminders = {
 requestNotificationPermission: async () => {
  const p = window.Capacitor?.Plugins?.ReminderScheduler;
  if (!p?.requestNotificationPermission) throw new Error('Native reminder permission API unavailable');
  return p.requestNotificationPermission();
 },
 schedule: async args => {
  const p = window.Capacitor?.Plugins?.ReminderScheduler;
  if (!p?.schedule) throw new Error('Native reminder scheduler unavailable');
  return p.schedule(args);
 },
 cancel: async args => {
  const p = window.Capacitor?.Plugins?.ReminderScheduler;
  if (!p?.cancel) throw new Error('Native reminder scheduler unavailable');
  return p.cancel(args);
 }
};""")
    reminders.write_text(r, encoding="utf-8")
    (www / "focusnest-reminders.js").write_text(r, encoding="utf-8")

# Show a readable error instead of leaving the user staring at an empty WebView.
diagnostic = """<script>
(function(){
 function showStartupError(message){
  var host=document.getElementById('app');
  if(!host || host.querySelector('[data-startup-error]')) return;
  var panel=document.createElement('main');
  panel.setAttribute('data-startup-error','1');
  panel.style.cssText='max-width:560px;margin:12vh auto;padding:24px;font:15px system-ui;color:#26372d;background:#fff;border:1px solid #e5ebe3;border-radius:16px;box-shadow:0 8px 30px #26372d12';
  var title=document.createElement('h2'); title.textContent='FocusNest could not start';
  var body=document.createElement('p'); body.textContent='Please share this message with support: '+String(message||'Unknown startup error');
  panel.append(title,body); host.replaceChildren(panel);
 }
 window.addEventListener('error',function(e){showStartupError(e.message||'A startup script failed to load')});
 window.addEventListener('unhandledrejection',function(e){showStartupError(e.reason&&e.reason.message||e.reason||'A startup task failed')});
})();
</script>
"""
for index in (root / "index.html", www / "index.html"):
    if not index.exists():
        continue
    h = index.read_text(encoding="utf-8")
    if "data-startup-error" not in h:
        h = h.replace('<script type="module" src="app.js"></script>', diagnostic + '\n<script type="module" src="app.js" onerror="document.getElementById(\'app\').textContent=\'FocusNest could not load its app script. Please share a screenshot.\'"></script>', 1)
    index.write_text(h, encoding="utf-8")

print("Patched app and Capacitor webDir together; added compatibility fallbacks and startup diagnostics.")

from pathlib import Path
import re, sys

root = Path(sys.argv[1])
app = root / "app.js"
s = app.read_text(encoding="utf-8")

# Do not make the entire planner depend on fetching remote ES modules at startup.
s = re.sub(r"^import \\{ createClient \\} from 'https://esm\\.sh/@supabase/supabase-js@2'\\n", "", s, count=1, flags=re.M)
s = re.sub(r"^import \\{ registerPlugin \\} from 'https://esm\\.sh/@capacitor/core@7\\.4\\.3'\\n", "", s, count=1, flags=re.M)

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
  const mod = await import('https://esm.sh/@capacitor/core@7.4.3');
  return mod.registerPlugin('AppLauncher').launch(args);
 }
};
"""
if "async function loadSupabaseClient()" not in s:
    s = bootstrap + s

s = s.replace("supa=createClient(url,key)", "supa=await (await loadSupabaseClient())(url,key)")
if "supa=await (await loadSupabaseClient())(url,key)" not in s:
    raise SystemExit("Could not convert Supabase startup to lazy loading")

app.write_text(s, encoding="utf-8")
www = root / "www"
www.mkdir(exist_ok=True)
(www / "app.js").write_text(s, encoding="utf-8")
print("Patched app.js: core planner no longer waits for remote Supabase/Capacitor modules at startup.")

from pathlib import Path
import sys

root = Path(sys.argv[1])
app = root / "app.js"
s = app.read_text(encoding="utf-8")

# Keep backups portable across older Android WebViews and schema updates.
old_export = """ $('#export-data')?.addEventListener('click',()=>{let blob=new Blob([JSON.stringify(state,null,2)],{type:'application/json'}),a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='suru-day-planner-backup.json';a.click();URL.revokeObjectURL(a.href)})
 $('#import-data')?.addEventListener('change',async e=>{let f=e.target.files[0];if(!f)return;try{state={...structuredClone(seed),...JSON.parse(await f.text())};save();render();toast('Backup restored')}catch{toast('That backup file could not be read')}})"""
new_export = """ $('#export-data')?.addEventListener('click',async()=>{
  try{
   const payload={format:'focusnest-backup',version:1,exportedAt:new Date().toISOString(),data:state};
   const blob=new Blob([JSON.stringify(payload,null,2)],{type:'application/json'});
   const file=new File([blob],'focusnest-backup.json',{type:'application/json'});
   if(navigator.canShare?.({files:[file]}) && navigator.share){
    await navigator.share({title:'FocusNest backup',files:[file]});
    toast('Backup ready to save');
   }else{
    const url=URL.createObjectURL(blob),a=document.createElement('a');
    a.href=url;a.download='focusnest-backup.json';a.style.display='none';
    document.body.append(a);a.click();a.remove();
    setTimeout(()=>URL.revokeObjectURL(url),1500);
    toast('Backup downloaded');
   }
  }catch(err){if(err?.name!=='AbortError')toast('Could not export backup: '+(err?.message||'try again'))}
 })
 $('#import-data')?.addEventListener('change',e=>{
  const file=e.target.files?.[0];if(!file)return;
  const read=typeof file.text==='function'?file.text():new Promise((resolve,reject)=>{
   const reader=new FileReader();reader.onload=()=>resolve(reader.result);reader.onerror=()=>reject(reader.error);reader.readAsText(file);
  });
  read.then(raw=>{
   const parsed=JSON.parse(raw);
   const incoming=parsed?.format==='focusnest-backup'?parsed.data:parsed;
   if(!incoming||typeof incoming!=='object'||Array.isArray(incoming))throw new Error('This is not a planner backup');
   const keys=['tasks','habits','logs','subjects','sessions','notes','goals','settings'];
   for(const key of ['tasks','habits','subjects','sessions','notes','goals']){
    if(incoming[key]!==undefined&&!Array.isArray(incoming[key]))throw new Error('Invalid '+key+' data');
   }
   const restored={...clone(seed),...incoming};
   restored.settings={...seed.settings,...(incoming.settings||{})};
   if(!restored.logs||typeof restored.logs!=='object'||Array.isArray(restored.logs))restored.logs={};
   state=restored;save();render();toast('Backup restored successfully');
  }).catch(err=>toast('Could not restore this file: '+(err?.message||'invalid backup')))
   .finally(()=>{e.target.value=''});
 })"""
if old_export not in s:
    raise SystemExit("Could not find original backup handlers; refusing to overwrite unknown code.")
s=s.replace(old_export,new_export,1)
# Keep the existing file picker available and explicit on Android.
s=s.replace('accept="application/json" hidden','accept=".json,application/json,text/json" hidden',1)
app.write_text(s,encoding="utf-8")
www=root/'www'
www.mkdir(exist_ok=True)
(www/'app.js').write_text(s,encoding="utf-8")
print("Hardened FocusNest backup export/import without removing existing planner data features.")

from pathlib import Path
import sys
root=Path(sys.argv[1])
app=root/'app.js'
s=app.read_text(encoding='utf-8')

# Replace only the landing dashboard renderer; all other page renderers and features remain untouched.
dashboard = r"""
function overview(){
 const tasks=dayTasks(today()), done=tasks.filter(t=>t.done).length, total=tasks.length, pct=total?Math.round(done/total*100):0;
 const dateLabel=fmtDate(today(),{weekday:'long',day:'numeric',month:'long'});
 const week=Array.from({length:7},(_,i)=>{const d=new Date();d.setDate(d.getDate()-((d.getDay()+6)%7)+i);const key=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');const a=dayTasks(key),n=a.length?Math.round(a.filter(x=>x.done).length/a.length*100):0;return {key,label:d.toLocaleDateString('en',{weekday:'short'}),n,today:key===today()}});
 return `
 <section class="home-hero">
  <div class="home-hero-copy"><div class="home-kicker">YOUR SPACE · YOUR PACE</div><h1>Make today<br><em>count.</em></h1><p>${dateLabel} · Small steps become big progress.</p><div class="home-hero-actions"><button class="home-main-btn" data-page="My Tasks">＋ Plan my day</button><button class="home-ghost-btn" data-page="Focus Mode">Start focus session ↗</button></div></div>
  <div class="home-orbit" aria-hidden="true"><div class="orbit-ring orbit-one"></div><div class="orbit-ring orbit-two"></div><div class="orbit-core"><span>✳</span><small>ONE DAY<br>AT A TIME</small></div><i class="orbit-star star-a">✦</i><i class="orbit-star star-b">✧</i></div>
  <div class="home-hero-foot"><span>✳ A LITTLE PROGRESS EVERY DAY</span><span>SURU DAY PLANNER</span></div>
 </section>
 <section class="home-stat-grid">
  <article class="home-stat"><span class="home-stat-icon">☑</span><small>TODAY'S TASKS</small><strong>${done}<i> / ${total}</i></strong><div class="home-mini-track"><b style="width:${pct}%"></b></div><label>${pct}% completed</label></article>
  <article class="home-stat"><span class="home-stat-icon warm">◷</span><small>DAILY MOMENTUM</small><strong>${pct}<i>%</i></strong><label>Keep showing up for yourself</label></article>
  <article class="home-stat"><span class="home-stat-icon lilac">✧</span><small>FOCUS SPACE</small><strong>25<i> min</i></strong><label>Your next deep-work session</label><button data-page="Focus Mode">Open focus timer →</button></article>
 </section>
 <section class="home-lower-grid">
  <article class="home-card home-tasks-card"><div class="home-card-head"><div><span class="home-eyebrow">THE PLAN</span><h2>Today's checklist</h2><p>One checked task is one win.</p></div><button class="home-link" data-page="My Tasks">View all ↗</button></div>
   <div class="home-task-progress"><div class="home-progress-ring" style="--home-p:${pct}%"><span>${pct}%</span></div><div><b>${done===total&&total?'Beautiful work!':'You are making progress'}</b><small>${total?done+' of '+total+' tasks completed':'Add a task to start your day'}</small></div></div>
   <div class="home-task-list">${tasks.length?tasks.slice(0,5).map(t=>taskRow(t)).join(''):'<div class="home-empty">Your day is a blank page. Add your first task and make it yours.</div>'}</div>
   <button class="home-add-task" data-modal="task">＋ Add a task</button>
  </article>
  <article class="home-card home-week-card"><div class="home-card-head"><div><span class="home-eyebrow">YOUR RHYTHM</span><h2>This week</h2><p>Consistency over perfection.</p></div><span class="home-week-mark">✳</span></div>
   <div class="home-week-bars">${week.map(d=>`<div class="home-week-day"><div class="home-week-bar-wrap"><span class="${d.today?'is-today':''}" style="height:${Math.max(7,d.n)}%"></span></div><small>${d.label}</small></div>`).join('')}</div>
   <div class="home-week-note"><span>✦</span><div><b>Build your own momentum</b><small>Every day is another chance to begin again.</small></div></div>
   <button class="home-week-button" data-page="Calendar">Open calendar <span>↗</span></button>
  </article>
 </section>
 <section class="home-bottom-strip"><span class="home-bottom-symbol">✳</span><div><b>Make space for what matters.</b><small>Your planner, habits, notes and goals — all in one calm place.</small></div><button data-page="Habits">Explore habits ↗</button></section>`;
}
"""
if 'function overview(){' not in s: raise SystemExit('Could not locate dashboard renderer')
if 'home-hero' not in s:
 marker='function render(){'
 if marker not in s: raise SystemExit('Could not locate render()')
 s=s.replace(marker,dashboard+'\n'+marker,1)
app.write_text(s,encoding='utf-8')
(root/'www'/'app.js').write_text(s,encoding='utf-8')

index=root/'index.html'
h=index.read_text(encoding='utf-8')
css=r"""
/* Editorial, habit-planner inspired home dashboard */
.home-hero{position:relative;overflow:hidden;min-height:285px;border-radius:23px;padding:31px 34px 20px;background:linear-gradient(118deg,#254c3b 0%,#47785a 54%,#a8c78c 100%);color:#fff;margin:0 0 16px;box-shadow:0 18px 45px #315d4226}
.home-hero:after{content:"";position:absolute;width:390px;height:390px;border:1px solid #ffffff22;border-radius:50%;right:5%;top:-180px;box-shadow:0 0 0 28px #ffffff09,0 0 0 58px #ffffff08}
.home-hero-copy{position:relative;z-index:1;max-width:470px}.home-kicker,.home-eyebrow{font-size:9px;letter-spacing:1.8px;font-weight:850;opacity:.72}.home-hero h1{font-size:clamp(37px,5vw,57px);line-height:.98;letter-spacing:-2.6px;margin:17px 0 12px;font-weight:850}.home-hero h1 em{font-family:Georgia,serif;font-weight:500;color:#d9efb9}.home-hero-copy p{font-size:12px;color:#e2eee3;margin:0 0 20px}.home-hero-actions{display:flex;gap:9px;flex-wrap:wrap}.home-main-btn,.home-ghost-btn{border:0;border-radius:30px;padding:11px 16px;font-size:11px;font-weight:800}.home-main-btn{background:#f5f7ed;color:#345b40}.home-ghost-btn{background:#ffffff18;color:white;border:1px solid #ffffff42}.home-orbit{position:absolute;right:8%;top:25px;width:230px;height:230px;display:grid;place-items:center}.orbit-ring{position:absolute;border:1px solid #ffffff45;border-radius:50%;transform:rotate(-25deg)}.orbit-one{width:195px;height:145px}.orbit-two{width:145px;height:195px;transform:rotate(35deg)}.orbit-core{width:112px;height:112px;border-radius:50%;background:#e5f0d4;box-shadow:0 0 0 12px #ffffff12;display:grid;place-content:center;text-align:center;color:#315b40}.orbit-core span{font-size:29px}.orbit-core small{font-size:8px;letter-spacing:1.2px;font-weight:850;line-height:1.5}.orbit-star{position:absolute;color:#eff8d9;font-style:normal}.star-a{right:20px;top:30px;font-size:24px}.star-b{left:15px;bottom:32px;font-size:29px}.home-hero-foot{position:absolute;left:34px;right:34px;bottom:17px;border-top:1px solid #ffffff35;padding-top:10px;display:flex;justify-content:space-between;font-size:8px;letter-spacing:1.2px;color:#e0eddf;opacity:.8}
.home-stat-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:13px;margin-bottom:14px}.home-stat,.home-card{background:#fff;border:1px solid #e8ede5;border-radius:17px;box-shadow:0 8px 30px #26372d09}.home-stat{padding:16px 17px;min-height:136px;position:relative}.home-stat-icon{display:grid;place-items:center;width:29px;height:29px;border-radius:10px;background:#eaf2e5;color:#547d58;font-size:16px;margin-bottom:11px}.home-stat-icon.warm{background:#fbf0df;color:#ad8751}.home-stat-icon.lilac{background:#f0edf8;color:#8272a5}.home-stat>small{display:block;color:#98a298;font-size:8px;letter-spacing:1.2px;font-weight:850}.home-stat strong{display:block;font-size:25px;letter-spacing:-1px;margin:3px 0}.home-stat strong i{font-size:12px;color:#9aa59b;font-style:normal;font-weight:550}.home-stat label{font-size:10px;color:#9aa59b}.home-mini-track{height:4px;background:#edf1e9;border-radius:9px;margin:8px 0 5px;overflow:hidden}.home-mini-track b{height:100%;display:block;background:#82a87c;border-radius:9px}.home-stat>button{display:block;border:0;background:none;padding:7px 0 0;color:#64866a;font-size:10px;font-weight:800}
.home-lower-grid{display:grid;grid-template-columns:1.15fr .85fr;gap:14px}.home-card{padding:19px;margin:0}.home-card-head{display:flex;justify-content:space-between;align-items:start}.home-eyebrow{color:#92a08f;opacity:1}.home-card-head h2{font-size:18px;letter-spacing:-.5px;margin:5px 0 3px}.home-card-head p{font-size:10px;color:#9aa59b;margin:0}.home-link{border:0;background:#eff5ec;color:#5c805f;border-radius:20px;padding:8px 11px;font-size:9px;font-weight:800}.home-task-progress{display:flex;align-items:center;gap:12px;padding:15px 0 8px}.home-progress-ring{width:49px;height:49px;border-radius:50%;background:conic-gradient(#7fa47a var(--home-p),#edf1e9 0);display:grid;place-items:center;flex-shrink:0}.home-progress-ring span{background:white;width:39px;height:39px;border-radius:50%;display:grid;place-items:center;font-size:10px;font-weight:850}.home-task-progress b,.home-week-note b{display:block;font-size:11px}.home-task-progress small,.home-week-note small{display:block;font-size:9px;color:#9aa59b;margin-top:4px}.home-task-list .item-row{padding:9px 0}.home-task-list .item-main b{font-size:11px}.home-add-task{border:0;background:none;color:#64866a;font-size:10px;font-weight:850;padding:12px 0 0}.home-empty{padding:18px 5px;color:#9aa59b;font-size:11px;text-align:center}.home-week-mark{width:32px;height:32px;display:grid;place-items:center;border-radius:11px;background:#edf4e8;color:#658966;font-size:19px}.home-week-bars{height:150px;display:flex;align-items:end;justify-content:space-around;gap:9px;padding:13px 5px 0}.home-week-day{height:100%;flex:1;display:flex;flex-direction:column;align-items:center;justify-content:end;gap:7px}.home-week-bar-wrap{height:112px;width:100%;max-width:28px;border-radius:9px;background:#f0f3ed;display:flex;align-items:end;overflow:hidden}.home-week-bar-wrap span{width:100%;display:block;border-radius:8px;background:#b7cdb0}.home-week-bar-wrap span.is-today{background:#5d8c65}.home-week-day small{font-size:9px;color:#99a49a}.home-week-note{display:flex;align-items:center;gap:10px;background:#f5f8f1;border-radius:11px;padding:11px;margin-top:15px}.home-week-note>span{font-size:18px;color:#82a27a}.home-week-button{width:100%;display:flex;justify-content:space-between;border:0;background:none;padding:13px 2px 0;color:#64866a;font-size:10px;font-weight:850}.home-bottom-strip{margin-top:14px;background:#eef3e9;border-radius:14px;padding:13px 16px;display:flex;align-items:center;gap:11px}.home-bottom-symbol{width:31px;height:31px;border-radius:10px;background:#dce9d6;color:#5b805f;display:grid;place-items:center;font-size:18px}.home-bottom-strip div{flex:1}.home-bottom-strip b{display:block;font-size:10px}.home-bottom-strip small{display:block;color:#8e9b8f;font-size:9px;margin-top:3px}.home-bottom-strip button{border:0;background:none;color:#5e8063;font-size:9px;font-weight:850}
@media(max-width:760px){.home-hero{min-height:280px;padding:25px 21px 19px;border-radius:19px}.home-hero h1{font-size:44px}.home-hero-copy{max-width:72%}.home-hero-copy p{max-width:225px;line-height:1.5}.home-orbit{width:145px;height:145px;right:-5px;top:54px;opacity:.82}.orbit-one{width:135px;height:100px}.orbit-two{width:100px;height:135px}.orbit-core{width:77px;height:77px}.orbit-core span{font-size:21px}.orbit-core small{font-size:6px}.star-a{right:8px;top:13px}.star-b{left:4px;bottom:14px}.home-hero-foot{left:21px;right:21px;font-size:6px}.home-stat-grid{gap:7px;grid-template-columns:repeat(3,minmax(0,1fr))}.home-stat{padding:11px 9px;min-height:125px;border-radius:13px}.home-stat strong{font-size:21px}.home-stat label{font-size:8px;line-height:1.3}.home-stat>small{font-size:7px;letter-spacing:.7px}.home-stat-icon{width:25px;height:25px;margin-bottom:8px}.home-lower-grid{grid-template-columns:1fr}.home-card{padding:15px}.home-bottom-strip{padding:11px}.home-bottom-strip small{max-width:190px;line-height:1.4}.home-bottom-strip button{font-size:8px}}
"""
if 'Editorial, habit-planner inspired home dashboard' not in h:
 h=h.replace('</style>',css+'\n</style>',1)
index.write_text(h,encoding='utf-8')
print('Applied home dashboard redesign.')

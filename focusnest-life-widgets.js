(()=>{'use strict';
const ROOT='suru-video-widgets-v1';
const today=()=>{const d=new Date();return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')};
const read=()=>{try{return JSON.parse(localStorage.getItem(ROOT)||'{}')}catch{return {}}};
const write=x=>localStorage.setItem(ROOT,JSON.stringify(x));
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function data(){const all=read(),day=all[today()]||{};return {all,day}}
function render(){
 const content=document.querySelector('.content');
 if(!content||!content.querySelector('.home-hero'))return;
 if(content.querySelector('#fn-life-widgets'))return;
 const {day}=data();
 const cups=Math.max(0,Math.min(12,Number(day.cups)||0));
 const mood=day.mood||'';
 const book=day.book||'';
 const pages=Math.max(0,Number(day.pages)||0),total=Math.max(1,Number(day.total)||100);
 const pct=Math.min(100,Math.round(pages/total*100));
 const section=document.createElement('section');
 section.id='fn-life-widgets';section.className='fn-life-grid';
 section.innerHTML=`
 <article class="fn-life-card fn-water-card">
  <div class="fn-life-head"><div><span class="fn-life-kicker">A HEALTHY LITTLE HABIT</span><h3>Water tracker</h3><p>Stay hydrated through the day.</p></div><span class="fn-life-icon">♧</span></div>
  <div class="fn-water-count"><strong id="fn-cup-count">${cups}</strong><span> / 8 glasses</span></div>
  <div class="fn-water-glasses" aria-label="Glasses of water">${Array.from({length:8},(_,i)=>'<span class="'+(i<cups?'filled':'')+'">●</span>').join('')}</div>
  <div class="fn-water-actions"><button type="button" data-water="minus" ${cups===0?'disabled':''}>−</button><button type="button" data-water="plus">＋ Add a glass</button><button type="button" data-water="reset">Reset</button></div>
 </article>
 <article class="fn-life-card fn-mood-card">
  <div class="fn-life-head"><div><span class="fn-life-kicker">CHECK IN WITH YOURSELF</span><h3>How are you feeling?</h3><p>A little pause for your mood.</p></div><span class="fn-life-icon mood-icon">♡</span></div>
  <div class="fn-mood-choices">${[['😊','Good'],['😌','Calm'],['🥰','Happy'],['😴','Tired'],['😟','Low']].map(([e,n])=>'<button type="button" class="'+(mood===n?'selected':'')+'" data-mood="'+n+'"><span>'+e+'</span><small>'+n+'</small></button>').join('')}</div>
  <p class="fn-mood-saved" id="fn-mood-saved">${mood?'Today you feel '+esc(mood.toLowerCase())+'.':'Choose the mood that feels right.'}</p>
 </article>
 <article class="fn-life-card fn-reading-card">
  <div class="fn-life-head"><div><span class="fn-life-kicker">A FEW PAGES A DAY</span><h3>Reading corner</h3><p>Keep your reading journey going.</p></div><span class="fn-life-icon reading-icon">▤</span></div>
  <label class="fn-book-label" for="fn-book-title">Currently reading</label><input id="fn-book-title" maxlength="70" placeholder="Enter your book title" value="${esc(book)}">
  <div class="fn-pages-row"><label>Pages read</label><input id="fn-pages" type="number" min="0" max="100000" value="${pages}"><span>of</span><input id="fn-total" type="number" min="1" max="100000" value="${total}"></div>
  <div class="fn-reading-track"><span id="fn-reading-fill" style="width:${pct}%"></span></div>
  <div class="fn-reading-foot"><b id="fn-reading-percent">${pct}% completed</b><button type="button" id="fn-save-reading">Save progress</button></div>
 </article>
 </section>`;
 const anchor=content.querySelector('.home-lower-grid')||content.querySelector('.home-bottom-strip');
 if(anchor)content.insertBefore(section,anchor);else content.append(section);
}
function update(patch){const all=read();all[today()]={...(all[today()]||{}),...patch};write(all);const old=document.getElementById('fn-life-widgets');if(old)old.remove();render()}
function bind(){
 const root=document.getElementById('fn-life-widgets');if(!root||root.dataset.bound)return;root.dataset.bound='1';
 root.addEventListener('click',e=>{
  const water=e.target.closest('[data-water]');if(water){const {day}=data();let n=Number(day.cups)||0;if(water.dataset.water==='plus')n=Math.min(12,n+1);if(water.dataset.water==='minus')n=Math.max(0,n-1);if(water.dataset.water==='reset')n=0;update({cups:n});return}
  const mood=e.target.closest('[data-mood]');if(mood){update({mood:mood.dataset.mood});return}
  if(e.target.closest('#fn-save-reading')){const title=root.querySelector('#fn-book-title').value.trim();const pages=Math.max(0,Number(root.querySelector('#fn-pages').value)||0);const total=Math.max(1,Number(root.querySelector('#fn-total').value)||1);update({book:title,pages,total})}
 });
 root.addEventListener('input',e=>{if(e.target.id==='fn-pages'||e.target.id==='fn-total'){const p=Math.max(0,Number(root.querySelector('#fn-pages').value)||0),t=Math.max(1,Number(root.querySelector('#fn-total').value)||1),pct=Math.min(100,Math.round(p/t*100));root.querySelector('#fn-reading-fill').style.width=pct+'%';root.querySelector('#fn-reading-percent').textContent=pct+'% completed'}});
}
function start(){const app=document.getElementById('app')||document.body;const observer=new MutationObserver(()=>{render();bind()});observer.observe(app,{childList:true,subtree:true});render();bind()}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
})();
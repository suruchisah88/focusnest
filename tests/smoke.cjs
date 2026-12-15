const { chromium } = require('playwright');
const assert = require('node:assert/strict');

(async () => {
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('console', msg => { if (msg.type() === 'error') errors.push(msg.text()); });
  const checks = [];
  const check = async (name, fn) => {
    try { await fn(); checks.push({name, status:'PASS'}); }
    catch (e) { checks.push({name, status:'FAIL', error:e.message}); }
  };
  try {
    await page.goto('http://127.0.0.1:4173', {waitUntil:'domcontentloaded'});
    await page.waitForSelector('#app');
    await check('App opens and renders Overview', async () => {
      assert.match(await page.title(), /FocusNest/i);
      assert.ok(await page.locator('#app').innerText());
    });
    await check('Task create and persist', async () => {
      await page.locator('button[data-page="My Tasks"]').first().click();
      await page.locator('#task-form [name="title"]').fill('QA Test Task');
      await page.locator('#task-form button[type="submit"], #task-form button').click();
      await page.getByText('QA Test Task', {exact:true}).waitFor();
      assert.ok((await page.evaluate(() => localStorage.getItem('suru-day-planner'))) || (await page.evaluate(() => Object.keys(localStorage).join(','))));
    });
    await check('Calendar shows named task', async () => {
      await page.locator('button[data-page="Calendar"]').first().click();
      await page.getByText('QA Test Task', {exact:true}).first().waitFor();
    });
    await check('Create root and nested folders', async () => {
      await page.locator('button[data-page="My Files"]').first().click();
      page.once('dialog', d => d.accept('QA Root Folder'));
      await page.locator('[data-action="add-root"]').click();
      await page.getByText('QA Root Folder', {exact:true}).waitFor();
      await page.locator('[data-action^="open-folder:"]').filter({hasText:'QA Root Folder'}).click();
      page.once('dialog', d => d.accept('QA Nested Folder'));
      await page.locator('[data-action="add-inside"]').click();
      await page.getByText('QA Nested Folder', {exact:true}).waitFor();
    });
    await check('Manual search finds a nested folder without voice', async () => {
      await page.locator('button[data-page="Overview"]').first().click();
      await page.locator('#home-search-input').fill('QA Nested Folder');
      await page.locator('#home-search-form').evaluate(f => f.requestSubmit());
      await page.locator('#assistant-search-input').waitFor();
      await page.getByText('QA Nested Folder', {exact:true}).first().waitFor();
      assert.equal(await page.locator('#assistant-search-area').isVisible(), true);
    });
    await check('Alarm page creates and schedules a visible alarm', async () => {
      await page.evaluate(() => { window.SuruAlarm = { schedule: (id, at, title) => { window.__scheduledAlarm = {id, at, title}; }, cancel: id => { window.__cancelledAlarm = id; } }; });
      await page.locator('button[data-page="Alarms"]').first().click();
      await page.locator('#alarm-form [name="title"]').fill('QA Study Alarm');
      const d = new Date(Date.now() + 86400000);
      d.setHours(10, 0, 0, 0);
      const local = new Date(d.getTime() - d.getTimezoneOffset()*60000).toISOString().slice(0,16);
      await page.locator('#alarm-form [name="at"]').fill(local);
      await page.locator('#alarm-form button').click();
      await page.getByText('QA Study Alarm', {exact:true}).waitFor();
      assert.equal(await page.evaluate(() => window.__scheduledAlarm?.title), 'QA Study Alarm');
    });
    await check('Focus Mode is available in the mobile bottom navigation', async () => {
      const focusButton = page.locator('#mobile-nav button[data-page="Focus Mode"]');
      assert.equal(await focusButton.count(), 1);
      await focusButton.evaluate(button => button.click());
      await page.locator('#focus-minutes').waitFor();
      assert.match(await page.locator('#app').innerText(), /Study Focus/);
    });
    await check('Voice assistant searches for a spoken folder name', async () => {
      await page.evaluate(() => window.suruAssistantOpen());
      await page.locator('#assistant-search').click();
      await page.evaluate(() => window.suruVoiceResult('QA Root Folder'));
      await page.getByText('QA Root Folder', {exact:true}).first().waitFor();
      assert.match(await page.locator('#app').innerText(), /QA Root Folder/);
    });
    await check('Voice assistant collects subject, date and time for calendar', async () => {
      await page.evaluate(() => { window.suruAssistantOpen(); });
      await page.locator('#assistant-calendar').click();
      await page.evaluate(() => { window.prompt = () => '5'; window.suruVoiceResult('DSA'); });
      await page.evaluate(() => window.suruVoiceResult('tomorrow'));
      await page.evaluate(() => window.suruVoiceResult('from 5 PM to 7 PM'));
      await page.getByText('DSA', {exact:false}).first().waitFor();
      assert.match(await page.locator('#app').innerText(), /DSA/);
    });
    await check('Folder timetable creates sessions and completion toggle works', async () => {
      await page.locator('button[data-page="My Files"]').first().click();
      await page.locator('[data-action^="open-folder:"]').filter({hasText:'QA Root Folder'}).click();
      await page.locator('[data-action^="open-folder:"]').filter({hasText:'QA Nested Folder'}).click();
      await page.locator('[data-action="page:Folder Timetable"]').click();
      const d = new Date(); d.setDate(d.getDate()+1);
      const key = [d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-');
      const weekday = d.getDay();
      await page.locator('#folder-schedule-form [name="start"]').fill(key);
      await page.locator('#folder-schedule-form [name="end"]').fill(key);
      await page.locator('#folder-schedule-form [name="from"]').fill('17:00');
      await page.locator('#folder-schedule-form [name="to"]').fill('18:00');
      for (const dayBox of await page.locator('#folder-schedule-form [name="weekday"]').all()) await dayBox.uncheck();
      await page.locator('#folder-schedule-form [name="weekday"][value="'+weekday+'"]').check();
      await page.locator('#folder-schedule-form button[type="submit"]').click();
      await page.locator('.row-main b').filter({hasText:'QA Nested Folder'}).first().waitFor();
      const toggle = page.locator('[data-action^="toggle-learning-session:"]').first();
      await toggle.waitFor();
      await toggle.click();
      await page.locator('[data-action^="toggle-learning-session:"]').first().getByText('✓ Completed').waitFor().catch(async () => { await assert.match(await page.locator('#app').innerText(), /Completed/); });
      await assert.ok(await page.locator('.cal-event.done').count());
    });
    await check('Folder documents upload and list file', async () => {
      await page.locator('button[data-page="My Files"]').first().click();
      await page.locator('[data-action^="open-folder:"]').filter({hasText:'QA Root Folder'}).click();
      await page.locator('[data-action^="open-folder:"]').filter({hasText:'QA Nested Folder'}).click();
      await page.locator('[data-action="page:Folder Documents"]').click();
      await page.locator('#folder-files').setInputFiles({name:'qa-note.txt',mimeType:'text/plain',buffer:Buffer.from('FocusNest upload test')});
      await page.locator('#folder-upload-form button[type="submit"]').click();
      await page.getByText('qa-note.txt', {exact:false}).waitFor({timeout:5000});
      const fileRow = page.locator('.material-row').filter({hasText:'qa-note.txt'});
      await fileRow.locator('[data-action^="open-material:"]').click();
      await page.locator('.material-preview').waitFor({timeout:5000});
      await page.locator('[data-close-preview]').click();
      await page.evaluate(() => { window.prompt = message => /New file name/i.test(message) ? 'qa-renamed.txt' : null; });
      await page.locator('.material-row').filter({hasText:'qa-note.txt'}).locator('[data-action^="rename-material:"]').click();
      await page.getByText('qa-renamed.txt', {exact:false}).waitFor({timeout:5000});
      await page.evaluate(() => { window.confirm = () => true; });
      await page.locator('.material-row').filter({hasText:'qa-renamed.txt'}).locator('[data-action^="delete-material:"]').click();
      await page.locator('.material-row').filter({hasText:'qa-renamed.txt'}).waitFor({state:'detached',timeout:5000});
      assert.equal(await page.locator('.material-row').count(), 0);
    });
    await check('Study Plan form saves a session', async () => {
      await page.locator('button[data-page="Study Plan"]').first().click();
      await page.locator('#session-form [name="topic"]').fill('QA Study Topic');
      await page.locator('#session-form').press('Enter');
      await page.getByText('QA Study Topic', {exact:true}).waitFor();
    });
    await check('Habits add control opens and saves', async () => {
      await page.locator('button[data-page="Habits"]').first().click();
      await page.evaluate(() => { window.prompt = message => /Habit name/i.test(message) ? 'QA Habit' : null; });
      await page.locator('[data-action="add-habit"]').last().click();
      await page.getByText('QA Habit', {exact:true}).waitFor({timeout:5000});
      assert.match(await page.locator('#app').innerText(), /QA Habit/);
    });
    await check('Notes and Goals pages render', async () => {
      await page.locator('button[data-page="Notes"]').first().click();
      assert.match(await page.locator('#app').innerText(), /Notes/i);
      await page.locator('button[data-page="Goals"]').first().click();
      assert.match(await page.locator('#app').innerText(), /Goals/i);
    });
    await check('Focus timer page renders and can start', async () => {
      await page.locator('button[data-page="Focus Mode"]').first().click();
      await page.locator('#focus-minutes').fill('1');
      await page.locator('[data-action="focus-start"]').click();
      assert.ok(await page.locator('#timer').innerText());
    });
    await check('Study Advisor accepts a message', async () => {
      await page.locator('button[data-page="Study Advisor"]').first().click();
      await page.locator('#advisor-form [name="message"]').fill('How long will QA Root Folder take?');
      await page.locator('#advisor-form').press('Enter');
      await page.locator('#advisor-messages').getByText(/QA Root Folder|topics|estimate/i).last().waitFor();
    });
    await check('Settings form saves', async () => {
      await page.locator('button[data-page="Settings"]').first().click();
      await page.locator('#settings-form [name="name"]').fill('QA FocusNest');
      await page.locator('#settings-form').press('Enter');
      await page.getByText('Settings saved').waitFor();
    });
    await check('No uncaught browser JavaScript errors', async () => {
      assert.deepEqual(errors, []);
    });
  } finally {
    console.log(JSON.stringify({checks, passed:checks.filter(x=>x.status==='PASS').length, failed:checks.filter(x=>x.status==='FAIL').length}, null, 2));
    await browser.close();
  }
  if (checks.some(x=>x.status==='FAIL')) process.exit(1);
})();

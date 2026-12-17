from pathlib import Path
import shutil, sys
root=Path(sys.argv[1])
assets=Path(__file__).parent
# The packaged web app is rooted beside app.js and index.html.
shutil.copy2(assets/'focusnest-soft.css',root/'focusnest-soft.css')
shutil.copy2(assets/'focusnest-reminders.js',root/'focusnest-reminders.js')
index=root/'index.html'
html=index.read_text(encoding='utf-8')
if 'focusnest-soft.css' not in html:
    html=html.replace('</head>', '  <link rel="stylesheet" href="focusnest-soft.css">\\n</head>', 1)
if 'focusnest-reminders.js' not in html:
    html=html.replace('</body>', '  <script src="focusnest-reminders.js" defer></script>\\n</body>', 1)
index.write_text(html, encoding='utf-8')

from pathlib import Path
import shutil, sys
root=Path(sys.argv[1]); assets=Path(__file__).parent
for name in ('focusnest-soft.css','focusnest-reminders.js','focusnest-life-widgets.js'):
    shutil.copy2(assets/name,root/name)
index=root/'index.html'
html=index.read_text(encoding='utf-8')
if 'focusnest-soft.css' not in html:
    html=html.replace('</head>','  <link rel="stylesheet" href="focusnest-soft.css">\n</head>',1)
if 'focusnest-reminders.js' not in html:
    html=html.replace('</body>','  <script type="module" src="focusnest-reminders.js"></script>\n</body>',1)
if 'focusnest-life-widgets.js' not in html:
    html=html.replace('</body>','  <script src="focusnest-life-widgets.js"></script>\n</body>',1)
index.write_text(html,encoding='utf-8')

from pathlib import Path
import shutil, sys
root=Path(sys.argv[1])
assets=Path(__file__).parent
shutil.copy2(assets/'focusnest-soft.css',root/'focusnest-soft.css')
shutil.copy2(assets/'focusnest-reminders.js',root/'focusnest-reminders.js')
p=root/'index.html'
s=p.read_text(encoding='utf-8')
if 'focusnest-soft.css' not in s:
 s=s.replace('</head>','<link rel="stylesheet" href="focusnest-soft.css">\\n</head>',1)
if 'focusnest-reminders.js' not in s:
 s=s.replace('</body>','<script src="focusnest-reminders.js" defer></script>\\n</body>',1)
p.write_text(s,encoding='utf-8')

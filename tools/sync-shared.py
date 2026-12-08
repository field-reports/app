#!/usr/bin/env python3
"""קוד משותף לאפליקציה ולאתר הניהול – מקור יחיד: shared/rules.js ו-i18n/ru.js במאגר field-reports/app.
מעתיק אותם לתוך index.html של האפליקציה (בין הסימנים ==SHARED==) ואת rules.js ל-shared/rules.js של אתר הניהול
(ברירת מחדל: התיקייה admin שליד app, או ADMIN_REPO).
הרצה: python3 tools/sync-shared.py   ואחריו: sh tests/run-all.sh"""
import os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLOCKS = {'rules': 'shared/rules.js', 'ru': 'i18n/ru.js'}   # שם הבלוק -> קובץ המקור
rd = lambda p: open(p, encoding='utf-8').read()
p = os.path.join(root, 'index.html'); s = rd(p)
for name, f in BLOCKS.items():
    B, E = f'/* ==SHARED:{name}== */\n', f'/* ==/SHARED:{name}== */\n'
    a = s.index(B) + len(B); b = s.index(E, a)
    s = s[:a] + rd(os.path.join(root, f)) + s[b:]
open(p, 'w', encoding='utf-8').write(s); print('עודכן index.html')
adm = os.environ.get('ADMIN_REPO', os.path.join(os.path.dirname(root), 'admin'))
if os.path.isdir(adm):
    os.makedirs(os.path.join(adm, 'shared'), exist_ok=True)
    open(os.path.join(adm, 'shared', 'rules.js'), 'w', encoding='utf-8').write(rd(os.path.join(root, 'shared', 'rules.js')))
    print('עודכן', os.path.join(adm, 'shared', 'rules.js'))
else:
    print('אזהרה: לא נמצאה תיקיית אתר הניהול', adm)

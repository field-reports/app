#!/usr/bin/env python3
"""בונה את גרסת הניסיון test.html מתוך index.html.
הרצה מתיקיית app:  python3 tools/make-test.py
כל שינוי של סבב נכנס ל-test.html; אחרי אישור – מעתיקים את השינוי ל-index.html.
מה שונה בגרסת הניסיון (ורק בה):
  • כל דיווח נשלח עם details.test = true – אתר הניהול מסמן אותו "🧪 בדיקה" ולא סופר אותו בחיובים/סיכומים/אקסל החודשי.
  • תג סגול "גרסת ניסיון" בתחתית המסך.
  • מניפסט ואייקון נפרדים (סגול), כדי שאפשר יהיה להוסיף אותה למסך הבית ליד האפליקציה הרגילה.
  • בדיקת העדכון השקט בודקת את test.html עצמו.
"""
import pathlib, sys

root = pathlib.Path(__file__).resolve().parent.parent
src = (root / 'index.html').read_text(encoding='utf-8')
s = src

def rep(a, b):
    global s
    if s.count(a) != 1:
        sys.exit(f'❌ לא נמצא בדיוק פעם אחת: {a[:60]}')
    s = s.replace(a, b)

rep('<link rel="manifest" href="./manifest.webmanifest">', '<link rel="manifest" href="./manifest-test.webmanifest">')
rep('<link rel="apple-touch-icon" href="./icon-192.png', '<link rel="apple-touch-icon" href="./icon-test-192.png')
rep("fetch('./index.html?_v=' + Date.now()", "fetch('./test.html?_v=' + Date.now()")
rep("if (/index-new\\.html/.test(location.pathname))", "if (/(index-new|test)\\.html/.test(location.pathname))")

# שינויים בקוד עצמו שנבדקים רק בגרסת הניסיון (חיפוש-והחלפה מדויק)
rep("const steps = () => stepsRaw().map(", "const steps = () => (window.withUnits || (a => a))(stepsRaw()).map(")   # יחידות עבודה – תחזוקת HOT
rep("    if (S.wk === 'תחזוקה' && S.co === 'HOT' && S.sub === 'העתקות') delete S.sub;   // ב-HOT אין העתקות",
    "    /* ניסיון: תחזוקת HOT כמו IBC – כולל העתקות */")

# עבודות שמורות בשורות צרות (בניסיון, 13.12) – שורה אחת לכל עבודה; לחיצה פותחת את העבודה כמו קודם (שם PDF/שיתוף/עריכה/מחיקה)
rep("""          cls: 'work-card',
          onclick: () => {
            viewingWork = w;""", """          cls: 'work-card wc-row',
          'data-co': m.co || '',
          onclick: () => {
            viewingWork = w;""")
rep("          h('div', { cls: 'wc-top' },\n            m.co ? h('span', { cls: 'co-tag' }, m.co) : h('span', { cls: 'co-tag' }, 'עבודה'),\n            apprTag(w.id),\n            h('span', { cls: 'wc-date' }, ltrSpan(m.date || w.createdAt || ''))\n          ),\n          h('div', { cls: 'wc-title' }, title),\n          h('div', { cls: 'wc-sub' },\n            h('span', {}, workDesc),\n            m.address ? h('span', {}, '· ' + m.address) : null,\n            m.tk ? h('span', {}, '· טיקט #' + m.tk) : null\n          ),\n          h('div', { cls: 'wc-foot' },\n            h('div', { cls: 'wc-badges' },\n              h('span', { cls: 'mini-pill' }, svgIcon(ICONS.img, 13), pCount + ' תמונות'),\n              m.contractor ? h('span', { cls: 'mini-pill' }, m.contractor) : null\n            ),\n            h('span', { style: 'display:inline-flex;align-items:center;gap:2px;color:var(--ac);font-weight:600' },\n              'פתיחה', svgIcon(ICONS.chevLeft, 16)\n            )\n          )\n        );", "          h('span', { cls: 'wr-bar' }),\n          h('div', { cls: 'wr-main' },\n            h('div', { cls: 'wr-t' }, [m.co || 'עבודה', workDesc].join(' · ')),\n            h('div', { cls: 'wr-s' }, [m.project, m.city, m.address].filter(Boolean).join(' · ') || 'עבודה שמורה')\n          ),\n          h('div', { cls: 'wr-end' },\n            h('span', { cls: 'wc-date' }, ltrSpan(/^\\d{4}-\\d{2}-\\d{2}$/.test(m.date || '') ? m.date.slice(8, 10) + '/' + m.date.slice(5, 7) : (m.date || w.createdAt || ''))),\n            apprTag(w.id)\n          ),\n          svgIcon(ICONS.chevLeft, 18)\n        );")

# "הוחזרו לתיקון" נשאר אחרי שהדיווח תוקן ונשלח שוב (בניסיון, 13.12)
rep('      if (seen[x.report_id] !== key) fresh.push({ ...x, key });\n    });\n    if (changed) { jset(APPR_MAP', '      if (seen[x.report_id] !== key) fresh.push({ ...x, key });\n    });\n    // תיקון (בניסיון, 13.12): דיווח שתוקן ונשלח שוב חוזר בשרת ל"ממתין" – מורידים אותו מ"הוחזרו לתיקון" גם אם הסימון במכשיר נשאר\n    try {\n      const rej = Object.keys(apprMap).filter(k => apprMap[k] && apprMap[k].s === \'rejected\' && /^[\\w-]+$/.test(k));\n      if (rej.length) {\n        const r3 = await fetch(SB_URL + \'/rest/v1/reports?select=report_id,approval_status&report_id=in.(\' + rej.join(\',\') + \')\', { headers: HH });\n        if (r3.ok) (await r3.json()).forEach(x => { if (!x.approval_status && apprMap[x.report_id] && apprMap[x.report_id].s === \'rejected\') { delete apprMap[x.report_id]; changed = true; } });\n      }\n    } catch (e) {}\n    if (changed) { jset(APPR_MAP')

# הודעת אישור / אי-אישור קפצה כמה פעמים (בניסיון, 13.12)
rep('function showApprPopup(list) {\n  const x = list[0];', 'function showApprPopup(list) {\n  // ניסיון 13.12: בלי כפילויות – הודעה שכבר נלחץ עליה "הבנתי" לא קופצת שוב (גם אם בדיקה אחרת רצה במקביל)\n  { const sn = jget(APPR_SEEN, {}), u = new Set(); list = list.filter(q => sn[q.report_id] !== q.key && !u.has(q.report_id) && u.add(q.report_id)); }\n  if (!list.length || document.getElementById(\'appr-pop\')) return;\n  const x = list[0];')

TEST_JS = """<script>
/* גרסת ניסיון: כל דיווח שנשלח מכאן מסומן details.test = true (אתר הניהול לא סופר אותו בחיובים) */
(() => {
  const orig = sbFetch;
  sbFetch = function (url, opts) {
    try {
      const m = ((opts && opts.method) || 'GET').toUpperCase();
      if (/\\/rest\\/v1\\/reports(\\?|$)/.test(url) && (m === 'POST' || m === 'PATCH') && opts.body) {
        const b = JSON.parse(opts.body);
        if (b && typeof b === 'object' && !Array.isArray(b)) {
          let d = b.details;
          if (typeof d === 'string') { try { d = JSON.parse(d); } catch (e) { d = null; } }
          b.details = Object.assign({}, d && typeof d === 'object' ? d : {}, { test: true });
          opts = Object.assign({}, opts, { body: JSON.stringify(b) });
        }
      }
    } catch (e) {}
    return orig(url, opts);
  };
})();
</script>
"""
EXTRA = (root / 'tools' / 'test-extra.html')
if EXTRA.exists():
    TEST_JS += EXTRA.read_text(encoding='utf-8')   # פיצ'רים של הסבב הנוכחי – עוברים ל-index.html רק אחרי אישור
i = s.rfind('</body>')
s = s[:i] + TEST_JS + s[i:]
(root / 'test.html').write_text(s, encoding='utf-8')
print('✅ test.html נבנה מתוך index.html')

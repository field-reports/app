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

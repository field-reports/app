#!/bin/sh
# מריץ את כל הבדיקות לפני העלאה. הרצה: sh tests/run-all.sh  (אתר הניהול צריך להיות בתיקייה admin שליד app)
cd "$(dirname "$0")/.." || exit 1
ok=0
node tests/flows-check.js index.html || ok=1
node tests/shared-check.js || ok=1
ADM="${ADMIN_REPO:-../admin}"
[ -f "$ADM/tests/billing-check.js" ] && { node "$ADM/tests/billing-check.js" "$PWD/index.html" || ok=1; }
[ $ok -eq 0 ] && echo "✅ כל הבדיקות עברו" || echo "❌ יש בדיקה שנכשלה – לא להעלות"
exit $ok

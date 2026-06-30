# מנוע ראובן — אתר

אתר מקומי שמפעיל את צוות הסוכנים מהדפדפן.

## דרישות
- Python 3.11+
- Claude Code CLI מותקן (`claude --version`)
- `.env` בשורש הפרויקט עם `ANTHROPIC_API_KEY` (וגם `OPENAI_API_KEY` ליובל)

## התקנה
```bash
python3 -m pip install -r requirements.txt
```

## הרצה
```bash
python3 -m uvicorn web.app:app --port 8000
```
פתח `http://127.0.0.1:8000`, הקלד נושא מחקר, ושלח.

## בדיקות
```bash
python3 -m pytest -v
```

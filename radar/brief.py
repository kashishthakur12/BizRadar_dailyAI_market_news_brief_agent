import os, smtplib, datetime as dt
from email.message import EmailMessage
from .db import connect

def make_brief():
    since = (dt.datetime.now() - dt.timedelta(days=2)).isoformat()
    with connect() as con:
        rows = con.execute("""SELECT * FROM items WHERE briefed=0 AND first_seen>=?
            ORDER BY score DESC, id DESC LIMIT 10""", (since,)).fetchall()
    lines = [f"*BizRadar AI Market Brief, {dt.date.today():%d %b %Y}*", ""]
    for n, r in enumerate(rows, 1):
        lines += [f"{n}. *{r['title']}*",
                  f"   {r['sector']} | {r['region']} | {r['score']}/5 | {r['source']}",
                  f"   Why: {r['reason']}", f"   {r['url']}", ""]
    if not rows:
        lines.append("No new items today.")
    text = "\n".join(lines)
    with open("brief.txt", "w", encoding="utf-8") as f:
        f.write(text)
    send_email(text)
    with connect() as con:
        con.executemany("UPDATE items SET briefed=1 WHERE id=?", [(r["id"],) for r in rows])
    return text

def send_email(text):
    user, pw, to = (os.getenv(k) for k in ("SMTP_USER", "SMTP_PASS", "EMAIL_TO"))
    if not (user and pw and to):
        return
    msg = EmailMessage()
    msg["Subject"], msg["From"], msg["To"] = f"BizRadar brief {dt.date.today()}", user, to
    msg.set_content(text)
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as s:
        s.login(user, pw)
        s.send_message(msg)

import csv, json, sqlite3, statistics, sys, time, html
from groq import Groq

FACTOR = {"quintal": 1, "kg": 100, "10kg": 10}
PROMPT = """Each line is 'id: message' about Indian crop prices, in English or Telugu.
Return JSON: {"rows":[{"id":1,"crop":"tomato|onion|chilli","quality":"1st|2nd",
"market":"kurnool|adoni|nandyal","price":0,"unit":"quintal|kg|10kg"}]}
tamata means tomato, ulli means onion, mirchi means chilli.
If no unit is written, use quintal. Keep the price as written, even if it looks wrong.
Use null for anything missing."""

STYLE = """<style>
body{font:17px 'Segoe UI',sans-serif;margin:0 auto;padding:12px;max-width:800px;background:#f4f8ef;color:#1f2a22}
h2{background:#14432a;color:#fff;padding:16px;margin:0 0 12px;border-radius:10px;border-bottom:5px solid #e8a317;text-align:center}
input{box-sizing:border-box;width:100%;font-size:17px;padding:12px;border:2px solid #14432a;border-radius:8px;margin-bottom:12px}
table{width:100%;border-collapse:collapse;background:#fff;box-shadow:0 2px 8px rgba(0,0,0,.12)}
th{background:#14432a;color:#fff;padding:10px 6px;text-align:left}
td{padding:9px 6px;border-bottom:1px solid #dde6d8}
tr:nth-child(even){background:#eaf3e2}
td:last-child{font-weight:bold;color:#14432a}
</style>"""

def extract(client, batch):
    text = "\n".join(f'{r["id"]}: {r["msg"]}' for r in batch)
    for attempt in range(6):
        try:
            res = client.chat.completions.create(
                model="openai/gpt-oss-120b", temperature=0, reasoning_effort="low",
                response_format={"type": "json_object"},
                messages=[{"role": "system", "content": PROMPT},
                          {"role": "user", "content": text}])
            return json.loads(res.choices[0].message.content)["rows"]
        except Exception as e:
            print("Retrying:", e)
            time.sleep(20)
    return []

def check(row, history):
    key = (row.get("crop"), row.get("quality"), row.get("market"))
    try:
        price = float(row["price"]) * FACTOR[row["unit"]]
    except (KeyError, TypeError, ValueError):
        return None, "held"
    if key not in history:
        return price, "held"
    usual = statistics.median(history[key])
    return price, "held" if abs(price - usual) / usual > 0.3 else "published"

def save_page(name, title, heads, rows):
    head = "".join(f"<th>{h}</th>" for h in heads)
    body = "".join("<tr>" + "".join(f"<td>{html.escape(str(c))}</td>" for c in r) + "</tr>" for r in rows)
    page = f"""<!doctype html><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{STYLE}
<h2>{title}</h2>
<input placeholder="Search crop or market" oninput="find(this.value)">
<table><tr>{head}</tr>{body}</table>
<script>
function find(t) {{
  var rows = document.getElementsByTagName("tr");
  for (var i = 1; i < rows.length; i++)
    rows[i].style.display = rows[i].textContent.toLowerCase().indexOf(t.toLowerCase()) >= 0 ? "" : "none";
}}
</script>"""
    with open(name, "w", encoding="utf-8") as f:
        f.write(page)

def build_pages(db):
    groups = {}
    for c, q, m, p in db.execute("SELECT crop,quality,market,price FROM prices WHERE status='published'"):
        groups.setdefault((c, q, m), []).append(p)
    save_page("index.html", "Today's prices (₹ per quintal)", ["Crop", "Quality", "Market", "Price"],
              [(*k, round(statistics.median(v))) for k, v in sorted(groups.items())])
    held = db.execute("SELECT id,msg,price FROM prices WHERE status='held'").fetchall()
    save_page("review.html", "Held for checking", ["ID", "Message", "₹ per quintal"], held)

def main():
    db = sqlite3.connect("prices.db")

    if len(sys.argv) == 3 and sys.argv[1] == "approve":
        db.execute("UPDATE prices SET status='published' WHERE id=?", (sys.argv[2],))
        db.commit()
        build_pages(db)
        return print("Approved", sys.argv[2])

    start = time.time()
    history = {}
    for h in csv.DictReader(open("history.csv", encoding="utf-8")):
        history.setdefault((h["crop"], h["quality"], h["market"]), []).append(float(h["price"]))
    messages = list(csv.DictReader(open("messages.csv", encoding="utf-8")))

    client = Groq(api_key=open("key.txt", encoding="utf-8-sig").read().strip())
    db.execute("DROP TABLE IF EXISTS prices")
    db.execute("""CREATE TABLE prices(id INTEGER PRIMARY KEY, msg TEXT, crop TEXT,
        quality TEXT, market TEXT, raw_price REAL, unit TEXT, price REAL, status TEXT)""")

    for i in range(0, len(messages), 20):
        batch = messages[i:i + 20]
        found = {str(r.get("id")): r for r in extract(client, batch)}
        for m in batch:
            r = found.get(m["id"], {})
            price, status = check(r, history)
            db.execute("INSERT INTO prices VALUES(?,?,?,?,?,?,?,?,?)",
                       (m["id"], m["msg"], r.get("crop"), r.get("quality"), r.get("market"),
                        r.get("price"), r.get("unit"), price, status))
        db.commit()
        print("Processed", i + len(batch))

    build_pages(db)
    print(f"Done in {time.time() - start:.0f} seconds")

if __name__ == "__main__":
    main()
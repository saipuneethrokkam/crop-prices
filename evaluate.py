import csv, sqlite3

db = sqlite3.connect("prices.db")
db.row_factory = sqlite3.Row
right = total = caught = bad = wrongly_held = 0

for t in csv.DictReader(open("messages.csv", encoding="utf-8")):
    r = db.execute("SELECT * FROM prices WHERE id=?", (t["id"],)).fetchone()
    for field in ["crop", "quality", "market", "unit"]:
        right += r[field] == t[field]
        total += 1
    right += r["raw_price"] == float(t["price"])
    total += 1
    if t["bad"] == "1":
        bad += 1
        caught += r["status"] == "held"
    else:
        wrongly_held += r["status"] == "held"

print(f"Correct fields: {100 * right / total:.1f}%")
print(f"Wrong zeros caught: {caught}/{bad}")
print(f"Good prices wrongly held: {wrongly_held}")
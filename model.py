import csv, sqlite3

db = sqlite3.connect("prices.db")
db.executescript("""
DROP TABLE IF EXISTS daily_prices;
DROP TABLE IF EXISTS crops;
DROP TABLE IF EXISTS markets;
CREATE TABLE crops(id INTEGER PRIMARY KEY, name TEXT UNIQUE);
CREATE TABLE markets(id INTEGER PRIMARY KEY, name TEXT UNIQUE);
CREATE TABLE daily_prices(
    id INTEGER PRIMARY KEY, day INTEGER,
    crop_id INTEGER REFERENCES crops(id),
    market_id INTEGER REFERENCES markets(id),
    quality TEXT, price REAL, status TEXT,
    message_id INTEGER REFERENCES prices(id));
""")

def get_id(table, name):
    db.execute(f"INSERT OR IGNORE INTO {table}(name) VALUES(?)", (name,))
    return db.execute(f"SELECT id FROM {table} WHERE name=?", (name,)).fetchone()[0]

def add(day, crop, market, quality, price, status, message_id):
    db.execute("""INSERT INTO daily_prices
        (day, crop_id, market_id, quality, price, status, message_id)
        VALUES(?,?,?,?,?,?,?)""",
        (day, get_id("crops", crop), get_id("markets", market),
         quality, price, status, message_id))

for h in csv.DictReader(open("history.csv", encoding="utf-8")):
    add(int(h["day"]), h["crop"], h["market"], h["quality"], float(h["price"]), "history", None)

rows = db.execute("""SELECT id, crop, market, quality, price, status FROM prices
    WHERE crop IS NOT NULL AND market IS NOT NULL AND price IS NOT NULL""").fetchall()
for i, crop, market, quality, price, status in rows:
    add(8, crop, market, quality, price, status, i)
db.commit()

for row in db.execute("""SELECT c.name, d.status, COUNT(*)
    FROM daily_prices d JOIN crops c ON c.id = d.crop_id
    WHERE d.day = 8 GROUP BY c.name, d.status"""):
    print(row)
import csv, random
random.seed(7)

CROPS = {"tomato": (["tomato", "tamata", "టమాటా"], 1800),
         "onion": (["onion", "ulli", "ఉల్లి"], 2500),
         "chilli": (["chilli", "mirchi", "మిర్చి"], 9000)}
QUALITY = {"1st": (["1st quality", "1st", "first"], 1.0),
           "2nd": (["2nd quality", "2nd", "second"], 0.8)}
MARKETS = ["kurnool", "adoni", "nandyal"]

with open("history.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["day", "crop", "quality", "market", "price"])
    for day in range(1, 8):
        for crop, (_, base) in CROPS.items():
            for q, (_, factor) in QUALITY.items():
                for m in MARKETS:
                    w.writerow([day, crop, q, m, int(base * factor * random.uniform(0.95, 1.05))])

with open("messages.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["id", "msg", "crop", "quality", "market", "price", "unit", "bad"])
    for i in range(1, 201):
        crop = random.choice(list(CROPS))
        q = random.choice(list(QUALITY))
        m = random.choice(MARKETS)
        price = int(round(CROPS[crop][1] * QUALITY[q][1] * random.uniform(0.93, 1.07), -2))
        bad = 1 if i % 10 == 0 else 0
        style = "quintal" if bad else random.choice(["quintal", "kg", "10kg"])

        if bad:
            value, text = price // 10, str(price // 10)
        elif style == "kg":
            value, text = price // 100, f"{price // 100}/kg"
        elif style == "10kg":
            value, text = price // 10, f"{price // 10} per 10kg"
        else:
            value, text = price, str(price)

        msg = f"{random.choice(CROPS[crop][0])} {random.choice(QUALITY[q][0])} {text} {m}"
        w.writerow([i, msg, crop, q, m, value, style, bad])

print("Sample data created")
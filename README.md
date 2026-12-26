# 🌾 Crop Price AI

**Turns messy chat messages into a clean, checked crop price list.**

![Python](https://img.shields.io/badge/Python-3.11-blue)
![SQLite](https://img.shields.io/badge/SQL-SQLite-lightgrey)
![Groq](https://img.shields.io/badge/GenAI-Groq-orange)

## 📌 Problem
A farmers' cooperative receives prices as chat messages such as `tomato 1st quality 1800 kurnool`. Typing them takes four hours a day, the list arrives late, and mistakes like 180 instead of 1800 go unnoticed.

## ⚙️ How it works
```mermaid
flowchart LR
    A[Chat message] --> B[AI extracts fields]
    B --> C[Convert to ₹ per quintal]
    C --> D{Within 30% of<br>7-day median?}
    D -->|Yes| E[Price list]
    D -->|No| F[Held for checking]
```

## 📊 Results

| Measure | Target | Result |
|---|---|---|
| Correct fields | 95% | **100%** |
| Missing-zero prices caught | All | **20/20** |
| Time for 200 messages | 10 min | **94 sec** |

> Tested on script-generated sample messages, not real chats.

## 🚀 Run it
1. Create `key.txt` containing your Groq API key.
2. Run:

```bash
pip install -r requirements.txt
python make_data.py
python app.py
python evaluate.py
python model.py
```

To publish a held price after checking it: `python app.py approve 10`

## 📁 Files

| File | Purpose |
|---|---|
| `make_data.py` | Creates sample messages and price history |
| `app.py` | Extracts, checks, stores and builds the pages |
| `evaluate.py` | Measures accuracy |
| `model.py` | Builds linked SQL tables |

## 🔮 Limits and next steps
- Supports 3 crops, 3 markets and 2 qualities
- Move price history into SQL
- Test on real messages, basic phones and larger volumes

## 🔗 Live pages
- [Price list](https://saipuneethrokkam.github.io/crop-prices/)
- [Held for checking](https://saipuneethrokkam.github.io/crop-prices/review.html)

## 👤 Author
**R M Sai Puneeth**

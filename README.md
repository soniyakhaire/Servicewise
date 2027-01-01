# ServiceWise — purple & gold demo

Run on macOS from this folder in VS Code Terminal:
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open the local address shown in the terminal. Stop with Control+C. Keep your old folder as a backup. The included SQLite database is demo data; accounts in another copy do not transfer automatically.

## Where things are
- `app.py` routes and the fair price rules
- `assistant_ai.py` TF-IDF matching and the Hindi/Marathi word list
- `tips.py` "Fix it or call?" tips
- `templates/` pages (`_house.html` is the cartoon house)
- `static/` styles, scripts and drawings

## How the Fair Price Checker works
It matches the problem to a service with local TF-IDF and compares the quote with the median of all demo provider prices for that service. Up to 10% above is Fair; over 10% to 30% Slightly high; over 30% Too high. More than 30% below gets a "check what is included" warning. Area prices are shown for information.

## Limits
- "Find real providers" opens a Google Maps search. ServiceWise does not store or verify those results, and the price checker still uses demo prices.
- Provider phone numbers and emails are made-up demo values. Enquiries are saved in the database and not sent to anyone.
- All prices, providers and ratings are demo data. There are no live market prices or external AI APIs.
- Hindi/Marathi support is a keyword list, not translation.
- The visit/labour/parts breakdown is an illustrative 20/50/30 split.
- Paid-price submissions are stored separately and do not change benchmarks.
- The paint intro plays once per browser tab session.
- The AI page waits 0.6 seconds before searching so the magnifying glass can be seen.
- Local college demo only, not production hardened (for example, forms have no CSRF protection).

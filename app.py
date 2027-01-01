from flask import Flask, render_template, request, redirect, url_for, session, flash, g
from werkzeug.security import generate_password_hash, check_password_hash
from pathlib import Path
import sqlite3, os, secrets, math, statistics
from tips import TIPS, EMERGENCY

BASE = Path(__file__).resolve().parent
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', secrets.token_hex(32))

def db():
    if 'db' not in g:
        g.db = sqlite3.connect(BASE / 'servicewise.db')
        g.db.row_factory = sqlite3.Row
        g.db.execute('PRAGMA foreign_keys=ON')
    return g.db

@app.teardown_appcontext
def close_db(error):
    conn = g.pop('db', None)
    if conn is not None: conn.close()

with app.app_context():
    db().executescript('''CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL, password TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS reviews(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id), provider_id INTEGER NOT NULL REFERENCES providers(id), rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5), comment TEXT NOT NULL, UNIQUE(user_id,provider_id));
    CREATE TABLE IF NOT EXISTS paid_prices(id INTEGER PRIMARY KEY, user_id INTEGER, service_id INTEGER, area TEXT, amount REAL, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS enquiries(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, provider_id INTEGER NOT NULL, message TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP);''')

@app.template_filter('inr')
def inr(value):
    """1050.0 -> ₹1,050 and 440.5 -> ₹440.50"""
    return f'₹{value:,.0f}' if float(value).is_integer() else f'₹{value:,.2f}'

@app.context_processor
def user_context():
    user = db().execute('SELECT id,name,email FROM users WHERE id=?', (session.get('user_id'),)).fetchone()
    return dict(user=user)

@app.route('/', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email','').strip().lower()
        password = request.form.get('password','')
        user = db().execute('SELECT * FROM users WHERE email=?',(email,)).fetchone()
        if user and check_password_hash(user['password'], password):
            session.clear(); session['user_id'] = user['id']
            return redirect(url_for('home'))
        flash('Incorrect email or password. Try again.')
    return render_template('auth.html', register=False)

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        name=request.form.get('name','').strip(); email=request.form.get('email','').strip().lower(); password=request.form.get('password','')
        if not name or '@' not in email or len(password)<8:
            flash('Enter a name, valid email and password of at least 8 characters.')
        else:
            try:
                cur=db().execute('INSERT INTO users(name,email,password) VALUES(?,?,?)',(name,email,generate_password_hash(password)))
                db().commit(); session.clear(); session['user_id']=cur.lastrowid
                return redirect(url_for('home'))
            except sqlite3.IntegrityError: flash('This email is already registered.')
    return render_template('auth.html', register=True)

@app.post('/logout')
def logout():
    session.clear(); return redirect(url_for('login'))

@app.route('/home')
def home():
    services=db().execute('SELECT * FROM services ORDER BY id').fetchall()
    count=db().execute('SELECT COUNT(*) FROM providers').fetchone()[0]
    featured=db().execute('''SELECT p.*, s.name service_name FROM providers p JOIN services s ON s.id=p.service_id ORDER BY p.rating DESC,p.price ASC LIMIT 3''').fetchall()
    return render_template('home.html',services=services,count=count,featured=featured)

@app.route('/compare')
def compare():
    services=db().execute('SELECT * FROM services ORDER BY name').fetchall()
    providers=db().execute('''SELECT p.*, s.name service_name, s.estimated_price,
    (SELECT AVG(rating) FROM reviews WHERE provider_id=p.id) review_avg,
    (SELECT COUNT(*) FROM reviews WHERE provider_id=p.id) review_count
    FROM providers p JOIN services s ON s.id=p.service_id ORDER BY p.price''').fetchall()
    reviews=db().execute('''SELECT r.provider_id,r.rating,r.comment,u.name FROM reviews r JOIN users u ON u.id=r.user_id ORDER BY r.id DESC''').fetchall()
    return render_template('compare.html',services=services,providers=providers,reviews=reviews)

@app.post('/review')
def review():
    if not session.get('user_id'):
        flash('Please log in to leave a review.'); return redirect(url_for('login'))
    try:
        pid=int(request.form['provider_id']); rating=int(request.form['rating']); comment=request.form['comment'].strip()[:500]
        if rating not in range(1,6) or not comment: raise ValueError()
        db().execute('INSERT INTO reviews(user_id,provider_id,rating,comment) VALUES(?,?,?,?) ON CONFLICT(user_id,provider_id) DO UPDATE SET rating=excluded.rating,comment=excluded.comment',(session['user_id'],pid,rating,comment)); db().commit(); flash('Review saved!')
    except (ValueError, KeyError, sqlite3.IntegrityError): flash('Please check your review details.')
    provider=db().execute('SELECT service_id FROM providers WHERE id=?',(request.form.get('provider_id'),)).fetchone()
    return redirect(url_for('compare', service=provider['service_id'] if provider else None))

@app.post('/enquiry')
def enquiry():
    if not session.get('user_id'):
        flash('Please log in to send an enquiry.'); return redirect(url_for('login'))
    provider=db().execute('SELECT * FROM providers WHERE id=?',(request.form.get('provider_id'),)).fetchone()
    message=request.form.get('message','').strip()[:500]
    if not provider or not message:
        flash('Please write a short message.'); return redirect(url_for('compare'))
    db().execute('INSERT INTO enquiries(user_id,provider_id,message) VALUES(?,?,?)',(session['user_id'],provider['id'],message)); db().commit()
    flash(f"Demo enquiry to {provider['provider_name']} saved. It is not sent to anyone.")
    return redirect(url_for('compare', service=provider['service_id']))

@app.route('/assistant', methods=['GET', 'POST'])
def assistant():
    from assistant_ai import recommend
    result = None
    problem = ''
    budget = ''
    searched = False
    if request.method == 'POST':
        problem = request.form.get('problem', '').strip()[:500]
        budget = request.form.get('budget', '').strip()
        try:
            amount = float(budget) if budget else None
            if not problem or (amount is not None and (not __import__('math').isfinite(amount) or amount < 0)):
                raise ValueError()
            services = db().execute('SELECT * FROM services ORDER BY id').fetchall()
            providers = db().execute('SELECT * FROM providers').fetchall()
            result = recommend(problem, services, providers, amount)
            searched = True
        except ValueError:
            flash('Enter a problem and a valid non-negative budget.')
    return render_template('assistant.html', result=result, problem=problem, budget=budget, searched=searched)

def price_breakdown(total):
    """Illustrative split only: 20% visit, 50% labour, the rest parts."""
    visit, labour = round(total * .2), round(total * .5)
    return dict(visit=visit, labour=labour, parts=total - visit - labour)

def judge_quote(amount, median):
    """Return the difference in percent and the verdict for a quoted price."""
    diff = (amount / median - 1) * 100
    if diff > 30 + 1e-9: status, level = 'Too high', 'high'
    elif diff > 10 + 1e-9: status, level = 'Slightly high', 'slight'
    else: status, level = 'Fair', 'fair'
    low = diff < -30 - 1e-9
    # Needle position 0-100 on the meter: fair 0-55, slightly high 55-75, too high 75-100.
    needle = 55 + (diff - 10) if diff <= 30 else 75 + (diff - 30) / 2
    return dict(diff=diff, status=status, level=level, low=low, needle=max(3, min(97, needle)))

def questions_for(level, low):
    if low:
        return ['What exactly is included in this price?', 'Are parts charged separately, and are they genuine?',
                'Could there be extra charges after the work starts?', 'Is there any warranty on the work?']
    first = {'fair': [],
             'slight': ['Why is this higher than the usual price for this job?'],
             'high': ['Can you explain why this is much higher than usual?',
                      'Can you lower the price? (Also get a second quote.)']}[level]
    return first + ['Does the quote include the visit, labour and parts?',
                    'Can you give an itemised written estimate, with the MRP of each part?',
                    'Is there a warranty, and are there any extra charges?']

@app.route('/fair-price', methods=['GET','POST'])
def fair_price():
    from assistant_ai import recommend
    services=db().execute('SELECT * FROM services ORDER BY name').fetchall()
    providers=db().execute('SELECT * FROM providers').fetchall()
    areas=sorted({p['location'] for p in providers if p['location']})
    # Area-wise demo prices: {service id: {area: median price or None}}
    area_prices={}
    for s in services:
        area_prices[s['id']]={}
        for a in areas:
            found=[p['price'] for p in providers if p['service_id']==s['id'] and p['location']==a]
            area_prices[s['id']][a]=statistics.median(found) if found else None
    result=None
    problem=request.form.get('problem','').strip()[:500]
    area=request.form.get('area','')
    quote=request.form.get('quote','')
    if request.method=='POST':
        try:
            amount=float(quote)
            if not problem or area not in areas or not math.isfinite(amount) or amount<=0: raise ValueError()
            match=recommend(problem,services,providers)
            if not match: flash('No clear service match. Add the appliance or service name.')
            else:
                service=match['service']; prices=[p['price'] for p in providers if p['service_id']==service['id']]
                if not prices: raise ValueError()
                median=statistics.median(prices)
                result=judge_quote(amount, median)
                result.update(service=service, median=median, amount=amount, count=len(prices),
                              local=area_prices[service['id']][area], breakdown=price_breakdown(median),
                              questions=questions_for(result['level'], result['low']),
                              tips=TIPS.get(service['name']))
        except (ValueError,TypeError): flash('Enter a valid area, problem and positive quote.')
    return render_template('fair.html',services=services,areas=areas,area_prices=area_prices,tips=TIPS,emergency=EMERGENCY,
                           result=result,problem=problem,area=area,quote=quote)

@app.post('/paid-price')
def paid_price():
    if not session.get('user_id'):
        flash('Log in to submit a paid price.'); return redirect(url_for('login'))
    try:
        sid=int(request.form['service_id']); amount=float(request.form['amount']); area=request.form['area']
        if not math.isfinite(amount) or amount<=0 or not db().execute('SELECT 1 FROM services WHERE id=?',(sid,)).fetchone() or not db().execute('SELECT 1 FROM providers WHERE location=?',(area,)).fetchone(): raise ValueError()
        db().execute('INSERT INTO paid_prices(user_id,service_id,area,amount) VALUES(?,?,?,?)',(session['user_id'],sid,area,amount)); db().commit()
        flash('Paid price saved as a demo submission; it does not change the benchmark.')
    except (ValueError,KeyError,TypeError): flash('Please check the submission.')
    return redirect(url_for('fair_price'))

if __name__ == '__main__': app.run(debug=False)

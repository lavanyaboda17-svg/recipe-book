from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///recipes.db'
db = SQLAlchemy(app)


# ── TABLE 1: Item ──
class Item(db.Model):
    id   = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)


# ── TABLE 2: Quantity (linked to Item via Foreign Key) ──
class Quantity(db.Model):
    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(200), nullable=False)  # e.g. 1 packet maggi, butter
    people      = db.Column(db.String(100), nullable=False)  # how many people
    description = db.Column(db.Text, nullable=False)         # how to make

    # Foreign Key → links to Item
    item_id = db.Column(db.Integer, db.ForeignKey('item.id'), nullable=False)


# ── ROUTE 1: Home page ──
@app.route('/')
def home():
    items   = Item.query.all()
    message = request.args.get('message')
    return render_template('home.html', items=items, message=message)


# ── ROUTE 2: Add recipe ──
@app.route('/add_recipe', methods=['POST'])
def add_recipe():
    name        = request.form['name'].strip()
    people      = request.form['people']
    description = request.form['description']
    quantity    = request.form['quantity']

    # already exists → show message
    existing = Item.query.filter_by(name=name).first()
    if existing:
        return redirect(url_for('home', message=f'{name} already exists!'))

    # save to item table
    new_item = Item(name=name)
    db.session.add(new_item)
    db.session.commit()

    # save to quantity table with foreign key
    new_quantity = Quantity(
        name        = quantity,
        people      = people,
        description = description,
        item_id     = new_item.id    # ← Foreign Key
    )
    db.session.add(new_quantity)
    db.session.commit()

    return redirect(url_for('home'))


# ── ROUTE 3: View recipe detail ──
@app.route('/recipe/<int:item_id>')
def show_recipe(item_id):
    item     = db.session.get(Item, item_id)
    quantity = Quantity.query.filter_by(item_id=item_id).first()
    return render_template('recipe.html', item=item, quantity=quantity)


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
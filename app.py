from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///recipes.db'
db = SQLAlchemy(app)


# ── TABLE 1: Item ──
class Item(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)


# ── TABLE 2: Quantity ──
class Quantity(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    people = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)

    item_id = db.Column(db.Integer, db.ForeignKey('item.id'), nullable=False)


# ── HOME ──
@app.route('/')
def home():
    items = Item.query.all()
    message = request.args.get('message')
    return render_template('home.html', items=items, message=message)


# ── ADD RECIPE ──
@app.route('/add_recipe', methods=['POST'])
def add_recipe():
    name = request.form['name'].strip()
    people = request.form['people']
    description = request.form['description']
    quantity = request.form['quantity']

    existing = Item.query.filter_by(name=name).first()
    if existing:
        return redirect(url_for('home', message="Recipe already exists!"))

    new_item = Item(name=name)
    db.session.add(new_item)
    db.session.commit()

    new_quantity = Quantity(
        name=quantity,
        people=people,
        description=description,
        item_id=new_item.id
    )

    db.session.add(new_quantity)
    db.session.commit()

    return redirect(url_for('home'))


# ── VIEW RECIPE ──
@app.route('/recipe/<int:item_id>')
def show_recipe(item_id):
    item = db.session.get(Item, item_id)
    quantity = Quantity.query.filter_by(item_id=item_id).first()
    return render_template('recipe.html', item=item, quantity=quantity)


# ── DELETE RECIPE ──
@app.route('/delete_recipe/<int:item_id>')
def delete_recipe(item_id):
    item = db.session.get(Item, item_id)

    if item:
        Quantity.query.filter_by(item_id=item_id).delete()
        db.session.delete(item)
        db.session.commit()

    return redirect(url_for('home'))


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
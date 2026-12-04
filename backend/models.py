from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Category(db.Model):
    __tablename__ = 'categories'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False, unique=True)
    transactions = db.relationship('Transaction', backref='category', lazy=True)

    def to_dict(self):
        return {'id': self.id, 'name': self.name}

class Transaction(db.Model):
    __tablename__ = 'transactions'
    id = db.Column(db.Integer, primary_key=True)
    amount = db.Column(db.Float, nullable=False)
    type = db.Column(db.String(10), nullable=False)  # 'income' или 'expense'
    description = db.Column(db.String(200))
    date = db.Column(db.String(10), nullable=False)  # YYYY-MM-DD
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'amount': self.amount,
            'type': self.type,
            'description': self.description,
            'date': self.date,
            'category_id': self.category_id,
            'category_name': self.category.name if self.category else None
        }
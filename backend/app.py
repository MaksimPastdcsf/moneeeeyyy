from flask import Flask, request, jsonify
from flask_cors import CORS
from models import db, Category, Transaction
import os

app = Flask(__name__)
# Настройка CORS для запросов с GitHub Pages / локального фронтенда
CORS(app, resources={r"/api/*": {"origins": "*"}})

# Подключение SQLite (файл создаётся в папке backend)
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'finance.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)


# --- CRUD API ---

# GET /api/transactions — все записи (с опциональным фильтром ?type=income|expense)
@app.route('/api/transactions', methods=['GET'])
def get_transactions():
    t_type = request.args.get('type')
    query = Transaction.query
    if t_type in ('income', 'expense'):
        query = query.filter_by(type=t_type)
    transactions = query.order_by(Transaction.date.desc()).all()
    return jsonify([t.to_dict() for t in transactions])


# GET /api/transactions/<id> — одна запись
@app.route('/api/transactions/<int:id>', methods=['GET'])
def get_transaction(id):
    t = Transaction.query.get_or_404(id)
    return jsonify(t.to_dict())


# POST /api/transactions — создание
@app.route('/api/transactions', methods=['POST'])
def create_transaction():
    data = request.get_json()
    if not data or not all(k in data for k in ('amount', 'type', 'date', 'category_id')):
        return jsonify({'error': 'Необходимы поля: amount, type, date, category_id'}), 400
    if data['type'] not in ('income', 'expense'):
        return jsonify({'error': 'type должен быть income или expense'}), 400
    try:
        amount = float(data['amount'])
        if amount <= 0:
            raise ValueError
    except ValueError:
        return jsonify({'error': 'Сумма должна быть положительным числом'}), 400
    category = Category.query.get(data['category_id'])
    if not category:
        return jsonify({'error': 'Категория не найдена'}), 404
    t = Transaction(
        amount=amount,
        type=data['type'],
        description=data.get('description', ''),
        date=data['date'],
        category_id=data['category_id']
    )
    db.session.add(t)
    db.session.commit()
    return jsonify(t.to_dict()), 201


# PUT /api/transactions/<id> — редактирование
@app.route('/api/transactions/<int:id>', methods=['PUT'])
def update_transaction(id):
    t = Transaction.query.get_or_404(id)
    data = request.get_json()
    if 'amount' in data:
        try:
            val = float(data['amount'])
            if val <= 0:
                raise ValueError
            t.amount = val
        except ValueError:
            return jsonify({'error': 'Некорректная сумма'}), 400
    if 'type' in data:
        if data['type'] not in ('income', 'expense'):
            return jsonify({'error': 'Неверный тип'}), 400
        t.type = data['type']
    if 'description' in data:
        t.description = data['description']
    if 'date' in data:
        t.date = data['date']
    if 'category_id' in data:
        if not Category.query.get(data['category_id']):
            return jsonify({'error': 'Категория не найдена'}), 404
        t.category_id = data['category_id']
    db.session.commit()
    return jsonify(t.to_dict())


# DELETE /api/transactions/<id> — удаление
@app.route('/api/transactions/<int:id>', methods=['DELETE'])
def delete_transaction(id):
    t = Transaction.query.get_or_404(id)
    db.session.delete(t)
    db.session.commit()
    return jsonify({'message': 'Запись удалена'}), 200


# GET /api/summary — сводка (доходы, расходы, баланс)
@app.route('/api/summary', methods=['GET'])
def get_summary():
    incomes = db.session.query(db.func.sum(Transaction.amount)).filter_by(type='income').scalar() or 0
    expenses = db.session.query(db.func.sum(Transaction.amount)).filter_by(type='expense').scalar() or 0
    return jsonify({'total_income': incomes, 'total_expense': expenses, 'balance': incomes - expenses})


# GET /api/categories — список категорий
@app.route('/api/categories', methods=['GET'])
def get_categories():
    cats = Category.query.all()
    return jsonify([c.to_dict() for c in cats])


# --- Инициализация БД и тестовых данных (один раз при старте) ---
def create_tables():
    db.create_all()
    if Category.query.count() == 0:
        categories = ['Зарплата', 'Продукты', 'Транспорт', 'Развлечения', 'Коммунальные']
        for name in categories:
            db.session.add(Category(name=name))
        db.session.commit()

        # Тестовые транзакции (12 записей)
        sample_transactions = [
            (50000, 'income', 'Зарплата за месяц', '2025-01-10', 1),
            (1500, 'expense', 'Покупка продуктов', '2025-01-12', 2),
            (300, 'expense', 'Проездной', '2025-01-13', 3),
            (2000, 'expense', 'Кино и ужин', '2025-01-15', 4),
            (4500, 'expense', 'Оплата ЖКХ', '2025-01-20', 5),
            (10000, 'income', 'Фриланс', '2025-01-25', 1),
            (800, 'expense', 'Такси', '2025-01-26', 3),
            (1200, 'expense', 'Продукты', '2025-02-01', 2),
            (500, 'expense', 'Подписка на сервис', '2025-02-03', 4),
            (50000, 'income', 'Зарплата за февраль', '2025-02-10', 1),
            (2200, 'expense', 'Коммунальные услуги', '2025-02-15', 5),
            (600, 'expense', 'Продукты', '2025-02-18', 2),
        ]
        for amount, t_type, desc, date, cat_id in sample_transactions:
            db.session.add(Transaction(amount=amount, type=t_type, description=desc, date=date, category_id=cat_id))
        db.session.commit()


with app.app_context():
    create_tables()


if __name__ == '__main__':
    app.run(debug=True, port=5000)
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS

app = Flask(__name__)
CORS(app) # 启用CORS
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:Rzh20060707@localhost/library'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class Reader(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    reader_type_id = db.Column(db.Integer, db.ForeignKey('reader_type.id'), nullable=False)
    borrowed_count = db.Column(db.Integer, default=0)

class ReaderType(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    readers = db.relationship('Reader', backref='reader_type', lazy=True)

class Publisher(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    books = db.relationship('Book', backref='publisher', lazy=True)

class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(100), nullable=False)
    publisher_id = db.Column(db.Integer, db.ForeignKey('publisher.id'), nullable=False)
    collections = db.relationship('LibraryCollection', backref='book', lazy=True)

class LibraryCollection(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('book.id'), nullable=False)
    status = db.Column(db.String(50), default='在馆') # 在馆, 已借出

class BorrowRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    reader_id = db.Column(db.Integer, db.ForeignKey('reader.id'), nullable=False)
    collection_id = db.Column(db.Integer, db.ForeignKey('library_collection.id'), nullable=False)
    borrow_date = db.Column(db.DateTime, nullable=False)
    due_date = db.Column(db.DateTime, nullable=False)
    return_date = db.Column(db.DateTime)
    fine_amount = db.Column(db.Float, default=0.0)

class FineRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    borrow_record_id = db.Column(db.Integer, db.ForeignKey('borrow_record.id'), nullable=False)
    payment_date = db.Column(db.DateTime)

@app.route('/')
def index():
    return 'Hello, World!'

@app.route('/api/readers', methods=['GET', 'POST'])
def handle_readers():
    if request.method == 'GET':
        readers = Reader.query.all()
        output = []
        for reader in readers:
            reader_data = {
                'id': reader.id,
                'name': reader.name,
                'username': reader.username,
                'reader_type': reader.reader_type.name,
                'borrowed_count': reader.borrowed_count
            }
            output.append(reader_data)
        return jsonify(output)
    
    if request.method == 'POST':
        data = request.get_json()
        
        # 检查用户名是否已存在
        if Reader.query.filter_by(username=data['username']).first():
            return jsonify({'message': '用户名已存在'}), 409

        new_reader = Reader(
            name=data['name'],
            username=data['username'],
            password=data['password'],
            reader_type_id=data['reader_type_id']
        )
        db.session.add(new_reader)
        db.session.commit()
        return jsonify({'message': '新读者添加成功'}), 201

@app.route('/api/readertypes', methods=['GET'])
def get_reader_types():
    reader_types = ReaderType.query.all()
    output = [{'id': rt.id, 'name': rt.name} for rt in reader_types]
    return jsonify(output)

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    reader = Reader.query.filter_by(username=username).first()

    if reader and reader.password == password:
        return jsonify({'message': 'Login successful'}), 200
    else:
        return jsonify({'message': 'Invalid username or password'}), 401

if __name__ == '__main__':
    with app.app_context():
        db.create_all()

        # 添加测试数据
        if not ReaderType.query.first():
            student_type = ReaderType(name='学生')
            db.session.add(student_type)
            db.session.commit()

        if not Reader.query.filter_by(username='test').first():
            reader_type = ReaderType.query.filter_by(name='学生').first()
            test_user = Reader(name='Test User', username='test', password='password', reader_type_id=reader_type.id)
            db.session.add(test_user)
            db.session.commit()

    app.run(debug=True)

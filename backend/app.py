from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import joinedload
from flask_cors import CORS
from datetime import datetime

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
    publication_date = db.Column(db.Date, nullable=False)
    isbn = db.Column(db.String(20), nullable=False, unique=True)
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

@app.route('/api/readers/<int:reader_id>', methods=['PUT', 'DELETE'])
def handle_reader(reader_id):
    reader = Reader.query.get_or_404(reader_id)
    
    if request.method == 'PUT':
        data = request.get_json()
        
        # 检查修改后的用户名是否与其他用户冲突
        if 'username' in data and data['username'] != reader.username:
            if Reader.query.filter_by(username=data['username']).first():
                return jsonify({'message': '用户名已存在'}), 409

        reader.name = data.get('name', reader.name)
        reader.username = data.get('username', reader.username)
        if 'password' in data and data['password']: # 只有在提供了新密码时才更新
            reader.password = data['password']
        reader.reader_type_id = data.get('reader_type_id', reader.reader_type_id)
        
        db.session.commit()
        return jsonify({'message': '读者信息更新成功'})

    if request.method == 'DELETE':
        db.session.delete(reader)
        db.session.commit()
        return jsonify({'message': '读者删除成功'})

# Publisher Management
@app.route('/api/publishers', methods=['GET', 'POST'])
def handle_publishers():
    if request.method == 'GET':
        search_name = request.args.get('name')
        if search_name:
            publishers = Publisher.query.filter(Publisher.name.like(f"%{search_name}%")).all()
        else:
            publishers = Publisher.query.all()
        return jsonify([{'id': p.id, 'name': p.name} for p in publishers])
    
    if request.method == 'POST':
        data = request.get_json()
        if not data or 'name' not in data or not data['name'].strip():
            return jsonify({'message': '出版社名称不能为空'}), 400
        
        if Publisher.query.filter_by(name=data['name']).first():
            return jsonify({'message': '出版社名称已存在'}), 409
            
        new_publisher = Publisher(name=data['name'])
        db.session.add(new_publisher)
        db.session.commit()
        return jsonify({'id': new_publisher.id, 'name': new_publisher.name}), 201

@app.route('/api/publishers/<int:publisher_id>', methods=['PUT', 'DELETE'])
def handle_publisher(publisher_id):
    publisher = Publisher.query.get_or_404(publisher_id)

    if request.method == 'PUT':
        data = request.get_json()
        if not data or 'name' not in data or not data['name'].strip():
            return jsonify({'message': '出版社名称不能为空'}), 400

        # 检查修改后的名称是否与其他出版社冲突
        if data['name'] != publisher.name and Publisher.query.filter_by(name=data['name']).first():
            return jsonify({'message': '出版社名称已存在'}), 409
            
        publisher.name = data['name']
        db.session.commit()
        return jsonify({'id': publisher.id, 'name': publisher.name})

    if request.method == 'DELETE':
        db.session.delete(publisher)
        db.session.commit()
        return jsonify({'message': '出版社删除成功'})

# Book Management
@app.route('/api/books', methods=['GET', 'POST'])
def handle_books():
    if request.method == 'GET':
        query = Book.query.options(joinedload(Book.publisher))
        search_title = request.args.get('title')
        if search_title:
            query = query.filter(Book.title.like(f"%{search_title}%"))
        
        books = query.all()
        results = []
        for book in books:
            results.append({
                'id': book.id,
                'title': book.title,
                'author': book.author,
                'publisher_id': book.publisher_id,
                'publisher_name': book.publisher.name if book.publisher else '未知出版社',
                'publication_date': book.publication_date.strftime('%Y-%m-%d'),
                'isbn': book.isbn
            })
        return jsonify(results)

    if request.method == 'POST':
        data = request.get_json()
        # Basic validation
        if not all(k in data for k in ['title', 'author', 'publisher_id', 'publication_date', 'isbn']):
            return jsonify({'message': '缺少必要字段'}), 400
        
        new_book = Book(
            title=data['title'],
            author=data['author'],
            publisher_id=data['publisher_id'],
            publication_date=datetime.strptime(data['publication_date'], '%Y-%m-%d'),
            isbn=data['isbn']
        )
        db.session.add(new_book)
        db.session.commit()
        return jsonify({'message': '图书添加成功'}), 201

@app.route('/api/books/<int:book_id>', methods=['PUT', 'DELETE'])
def handle_book(book_id):
    book = Book.query.get_or_404(book_id)

    if request.method == 'PUT':
        data = request.get_json()
        book.title = data.get('title', book.title)
        book.author = data.get('author', book.author)
        book.publisher_id = data.get('publisher_id', book.publisher_id)
        book.publication_date = datetime.strptime(data.get('publication_date'), '%Y-%m-%d') if data.get('publication_date') else book.publication_date
        book.isbn = data.get('isbn', book.isbn)
        db.session.commit()
        return jsonify({'message': '图书更新成功'})

    if request.method == 'DELETE':
        # 在删除图书前，需要考虑关联数据，例如馆藏、借阅记录等。
        # 为简化起见，我们暂时直接删除。在实际项目中，可能需要更复杂的逻辑。
        db.session.delete(book)
        db.session.commit()
        return jsonify({'message': '图书删除成功'})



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

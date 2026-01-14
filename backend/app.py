from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import joinedload
from flask_cors import CORS
from datetime import datetime, timezone, timedelta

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
    borrower_name = db.Column(db.String(100), nullable=True)
    borrow_time = db.Column(db.DateTime, nullable=True)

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
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        query = Publisher.query
        search_name = request.args.get('name')
        if search_name:
            query = query.filter(Publisher.name.like(f"%{search_name}%"))
        
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        publishers = pagination.items
        
        return jsonify({
            'publishers': [{'id': p.id, 'name': p.name} for p in publishers],
            'total_pages': pagination.pages,
            'current_page': pagination.page,
            'total_items': pagination.total
        })
    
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
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        query = Book.query.options(joinedload(Book.publisher))
        search_title = request.args.get('title')
        search_author = request.args.get('author')
        search_isbn = request.args.get('isbn')

        if search_title:
            query = query.filter(Book.title.like(f"%{search_title}%"))
        if search_author:
            query = query.filter(Book.author.like(f"%{search_author}%"))
        if search_isbn:
            query = query.filter(Book.isbn.like(f"%{search_isbn}%"))
        
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        books = pagination.items
        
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
        
        return jsonify({
            'books': results,
            'total_pages': pagination.pages,
            'current_page': pagination.page,
            'total_items': pagination.total
        })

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

# Library Collection Management
@app.route('/api/collections', methods=['GET', 'POST'])
def handle_collections():
    if request.method == 'GET':
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)

        query = LibraryCollection.query.options(
            joinedload(LibraryCollection.book).joinedload(Book.publisher)
        )
        
        search_title = request.args.get('title')
        search_author = request.args.get('author')
        search_isbn = request.args.get('isbn')

        if search_title:
            query = query.filter(Book.title.like(f"%{search_title}%"))
        if search_author:
            query = query.filter(Book.author.like(f"%{search_author}%"))
        if search_isbn:
            query = query.filter(Book.isbn.like(f"%{search_isbn}%"))

        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        collections = pagination.items
        
        results = []
        for coll in collections:
            results.append({
                'id': coll.id,
                'book_id': coll.book_id,
                'book_title': coll.book.title if coll.book else '未知图书',
                'book_author': coll.book.author if coll.book else '未知作者',
                'publisher_name': coll.book.publisher.name if coll.book and coll.book.publisher else '未知出版社',
                'status': coll.status,
                'borrower_name': coll.borrower_name,
                'borrow_time': coll.borrow_time.strftime('%Y-%m-%d %H:%M:%S') if coll.borrow_time else None
            })
        
        return jsonify({
            'collections': results,
            'total_pages': pagination.pages,
            'current_page': pagination.page,
            'total_items': pagination.total
        })

    if request.method == 'POST':
        data = request.get_json()
        
        # 批量添加支持
        if 'book_ids' in data and isinstance(data['book_ids'], list):
            book_ids = data['book_ids']
            created_count = 0
            for bid in book_ids:
                if bid: # 确保id有效
                    new_collection = LibraryCollection(book_id=bid)
                    db.session.add(new_collection)
                    created_count += 1
            db.session.commit()
            return jsonify({'message': f'成功添加 {created_count} 本图书到馆藏'}), 201

        if 'book_id' not in data:
            return jsonify({'message': '缺少 book_id'}), 400
        
        new_collection = LibraryCollection(book_id=data['book_id'])
        db.session.add(new_collection)
        db.session.commit()
        return jsonify({'message': '馆藏添加成功'}), 201

@app.route('/api/collections/<int:collection_id>', methods=['PUT', 'DELETE'])
def handle_collection(collection_id):
    collection = LibraryCollection.query.get_or_404(collection_id)

    if request.method == 'PUT':
        data = request.get_json()
        if 'status' not in data:
            return jsonify({'message': '缺少 status'}), 400
        collection.status = data['status']
        db.session.commit()
        return jsonify({'message': '馆藏状态更新成功'})

    if request.method == 'DELETE':
        # 同样，实际项目中删除前需检查是否有关联的借阅记录
        db.session.delete(collection)
        db.session.commit()
        return jsonify({'message': '馆藏删除成功'})

@app.route('/api/collections/<int:collection_id>/borrow', methods=['POST'])
def borrow_collection(collection_id):
    collection = LibraryCollection.query.get_or_404(collection_id)
    if collection.status == '已借出':
        return jsonify({'message': '该书已被借出'}), 400

    data = request.get_json()
    borrower_name = data.get('borrower_name')
    if not borrower_name:
        return jsonify({'message': '缺少借阅人姓名'}), 400

    collection.status = '已借出'
    collection.borrower_name = borrower_name
    collection.borrow_time = datetime.now(timezone.utc)
    db.session.commit()
    return jsonify({'message': '借阅成功'})

@app.route('/api/collections/<int:collection_id>/return', methods=['POST'])
def return_collection(collection_id):
    collection = LibraryCollection.query.get_or_404(collection_id)
    if collection.status == '在馆':
        return jsonify({'message': '该书已在馆，无需归还'}), 400

    try:
        # 查找最新的、尚未归还的借阅记录
        borrow_record = BorrowRecord.query.filter_by(
            collection_id=collection.id,
            return_date=None
        ).order_by(BorrowRecord.borrow_date.desc()).first()

        if not borrow_record:
            # 如果找不到匹配的借阅记录，这可能是一个数据不一致的问题
            # 但为了系统的健壮性，我们仍然允许将书籍状态强制改回“在馆”
            collection.status = '在馆'
            collection.borrower_name = None
            collection.borrow_time = None
            db.session.commit()
            return jsonify({'message': '未找到匹配的借阅记录，但已强制归还'}), 200

        # 更新借阅记录
        borrow_record.return_date = datetime.now(timezone.utc)

        # 更新读者信息
        reader = Reader.query.get(borrow_record.reader_id)
        if reader and reader.borrowed_count > 0:
            reader.borrowed_count -= 1

        # 更新馆藏信息
        collection.status = '在馆'
        collection.borrower_name = None
        collection.borrow_time = None

        db.session.commit()
        return jsonify({'message': '归还成功'})

    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'服务器错误: {str(e)}'}), 500

# Fine Management
@app.route('/api/fines', methods=['GET'])
def get_unpaid_fines():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    search_reader_name = request.args.get('reader_name')

    # 基础查询：查找所有逾期且未缴纳罚款的借阅记录
    query = BorrowRecord.query.filter(
        BorrowRecord.return_date > BorrowRecord.due_date,
        ~db.session.query(FineRecord.borrow_record_id).filter(FineRecord.borrow_record_id == BorrowRecord.id).exists()
    ).options(
        joinedload(BorrowRecord.reader),
        joinedload(BorrowRecord.collection).joinedload(LibraryCollection.book)
    )

    # 如果提供了读者姓名用于搜索，则添加过滤条件
    if search_reader_name:
        query = query.join(Reader).filter(Reader.name.like(f"%{search_reader_name}%"))

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    unpaid_records = pagination.items

    results = []
    for record in unpaid_records:
        # 计算罚款金额，例如每天0.5元
        overdue_days = (record.return_date - record.due_date).days
        fine_amount = overdue_days * 0.5
        
        results.append({
            'borrow_record_id': record.id,
            'reader_name': record.reader.name if record.reader else '未知读者',
            'book_title': record.collection.book.title if record.collection and record.collection.book else '未知图书',
            'due_date': record.due_date.strftime('%Y-%m-%d'),
            'return_date': record.return_date.strftime('%Y-%m-%d'),
            'fine_amount': fine_amount
        })
        
    return jsonify({
        'fines': results,
        'total_pages': pagination.pages,
        'current_page': pagination.page,
        'total_items': pagination.total
    })

@app.route('/api/fines/<int:borrow_record_id>/pay', methods=['POST'])
def pay_fine(borrow_record_id):
    borrow_record = BorrowRecord.query.get_or_404(borrow_record_id)

    # 检查是否已缴纳罚款
    if FineRecord.query.filter_by(borrow_record_id=borrow_record.id).first():
        return jsonify({'message': '该笔罚款已缴纳'}), 400

    new_fine_record = FineRecord(
        borrow_record_id=borrow_record.id,
        payment_date=datetime.now(timezone.utc)
    )
    db.session.add(new_fine_record)
    db.session.commit()
    return jsonify({'message': '罚款缴纳成功'}), 200


@app.route('/api/borrowed-collections', methods=['GET'])
def get_borrowed_collections():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)

    query = LibraryCollection.query.filter_by(status='已借出').options(
        joinedload(LibraryCollection.book).joinedload(Book.publisher)
    )
    
    search_title = request.args.get('title')
    search_borrower = request.args.get('borrower')

    if search_title:
        query = query.filter(Book.title.like(f"%{search_title}%"))
    if search_borrower:
        query = query.filter(LibraryCollection.borrower_name.like(f"%{search_borrower}%"))

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    collections = pagination.items
    
    results = []
    for coll in collections:
        results.append({
            'id': coll.id,
            'book_id': coll.book_id,
            'book_title': coll.book.title if coll.book else '未知图书',
            'book_author': coll.book.author if coll.book else '未知作者',
            'publisher_name': coll.book.publisher.name if coll.book and coll.book.publisher else '未知出版社',
            'status': coll.status,
            'borrower_name': coll.borrower_name,
            'borrow_time': coll.borrow_time.strftime('%Y-%m-%d %H:%M:%S') if coll.borrow_time else None
        })
    
    return jsonify({
        'collections': results,
        'total_pages': pagination.pages,
        'current_page': pagination.page,
        'total_items': pagination.total
    })


@app.route('/api/borrow', methods=['POST'])
def borrow_book():
    data = request.get_json()
    reader_id = data.get('reader_id')
    collection_id = data.get('collection_id')

    if not reader_id or not collection_id:
        return jsonify({'message': '缺少读者ID或馆藏ID'}), 400

    try:
        reader = Reader.query.get(reader_id)
        if not reader:
            return jsonify({'message': '读者不存在'}), 404

        collection = LibraryCollection.query.get(collection_id)
        if not collection:
            return jsonify({'message': '馆藏不存在'}), 404

        if collection.status != '在馆':
            return jsonify({'message': '该书已被借出或状态异常'}), 400

        # 更新馆藏信息
        collection.status = '已借出'
        collection.borrower_name = reader.name # 使用读者姓名
        collection.borrow_time = datetime.now(timezone.utc)

        # 更新读者已借数量
        reader.borrowed_count += 1

        # 创建借阅记录
        borrow_record = BorrowRecord(
            reader_id=reader.id,
            collection_id=collection.id,
            borrow_date=datetime.now(timezone.utc),
            due_date=datetime.now(timezone.utc) + timedelta(days=30) # 假设借期为30天
        )
        db.session.add(borrow_record)

        db.session.commit()
        return jsonify({'message': '借阅成功'}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'服务器错误: {str(e)}'}), 500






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

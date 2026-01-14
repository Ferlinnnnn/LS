<template>
  <div class="books-container">
    <h2 class="page-title">图书基本信息管理</h2>

    <!-- 搜索栏 + 添加按钮 -->
    <div class="card search-card">
      <div class="search-bar">
        <select v-model="searchField" class="search-select">
          <option value="title">按书名</option>
          <option value="author">按作者</option>
          <option value="isbn">按ISBN</option>
        </select>
        <input type="text" v-model="searchValue" placeholder="请输入搜索内容..." class="search-input" />
        <button @click="searchBooks" class="btn search-btn">搜索</button>
      </div>
      <button @click="openAddModal" class="btn add-btn-icon" title="添加图书">+</button>
    </div>

    <!-- 添加图书弹窗 -->
    <div v-if="showAddModal" class="modal-overlay" @click.self="closeAddModal">
      <div class="modal-content">
        <h3 class="modal-title">添加新图书</h3>
        <form @submit.prevent="addBook" class="add-book-form">
          <div class="form-row">
            <input type="text" v-model="newBook.title" placeholder="书名" required />
            <input type="text" v-model="newBook.author" placeholder="作者" required />
          </div>
          <div class="form-row">
            <select v-model="newBook.publisher_id" required>
              <option disabled value="">请选择出版社</option>
              <option v-for="p in publishers" :key="p.id" :value="p.id">{{ p.name }}</option>
            </select>
            <input type="date" v-model="newBook.publication_date" required />
          </div>
          <div class="form-row">
            <input type="text" v-model="newBook.isbn" placeholder="ISBN" required />
          </div>
          <p v-if="errorMessage" class="error-message">{{ errorMessage }}</p>
          <div class="modal-actions">
            <button type="submit" class="btn add-btn">确认添加</button>
            <button type="button" @click="closeAddModal" class="btn cancel-btn">取消</button>
          </div>
        </form>
      </div>
    </div>

    <!-- 图书列表 -->
    <div class="card book-list-card">
      <table class="book-table">
        <thead>
          <tr>
            <th>书名</th>
            <th>作者</th>
            <th>出版社</th>
            <th>出版日期</th>
            <th>ISBN</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="book in books" :key="book.id">
            <template v-if="editId === book.id">
              <td><input type="text" v-model="editBook.title" /></td>
              <td><input type="text" v-model="editBook.author" /></td>
              <td>
                <select v-model="editBook.publisher_id">
                  <option v-for="p in publishers" :key="p.id" :value="p.id">{{ p.name }}</option>
                </select>
              </td>
              <td><input type="date" v-model="editBook.publication_date" /></td>
              <td><input type="text" v-model="editBook.isbn" /></td>
              <td>
                <button @click="saveBook(book.id)" class="btn-small save-btn">保存</button>
                <button @click="cancelEdit" class="btn-small cancel-btn">取消</button>
              </td>
            </template>
            <template v-else>
              <td>{{ book.title }}</td>
              <td>{{ book.author }}</td>
              <td>{{ book.publisher_name }}</td>
              <td>{{ book.publication_date }}</td>
              <td>{{ book.isbn }}</td>
              <td>
                <button @click="startEdit(book)" class="btn-small edit-btn">修改</button>
                <button @click="deleteBook(book.id)" class="btn-small delete-btn">删除</button>
              </td>
            </template>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- 分页 -->
    <div class="pagination">
      <button @click="changePage(currentPage - 1)" :disabled="currentPage <= 1" class="page-btn">上一页</button>
      <span>第 {{ currentPage }} 页 / 共 {{ totalPages }} 页</span>
      <button @click="changePage(currentPage + 1)" :disabled="currentPage >= totalPages" class="page-btn">下一页</button>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  data() {
    return {
      books: [],
      publishers: [],
      searchField: 'title',
      searchValue: '',
      showAddModal: false,
      newBook: {
        title: '',
        author: '',
        publisher_id: '',
        publication_date: '',
        isbn: ''
      },
      editId: null,
      editBook: {},
      errorMessage: '',
      currentPage: 1,
      totalPages: 1,
      totalItems: 0,
    };
  },
  created() {
    this.fetchBooks();
    this.fetchPublishers();
  },
  methods: {
    async fetchBooks(page = this.currentPage) {
      try {
        const params = {
          page,
          per_page: 10,
        };
        // 动态添加搜索参数
        if (this.searchValue) {
            params[this.searchField] = this.searchValue;
        }

        const response = await axios.get('http://127.0.0.1:5000/api/books', { params });
        this.books = response.data.books;
        this.totalPages = response.data.total_pages;
        this.currentPage = response.data.current_page;
        this.totalItems = response.data.total_items;
      } catch (error) {
        console.error('获取图书列表失败:', error);
      }
    },
    async fetchPublishers() {
      try {
        const response = await axios.get('http://127.0.0.1:5000/api/publishers');
        this.publishers = response.data;
      } catch (error) {
        console.error('获取出版社列表失败:', error);
      }
    },
    searchBooks() {
      this.currentPage = 1;
      this.fetchBooks();
    },
    changePage(page) {
      if (page > 0 && page <= this.totalPages) {
        this.fetchBooks(page);
      }
    },
    openAddModal() {
        this.showAddModal = true;
        this.errorMessage = '';
        this.resetNewBook();
    },
    closeAddModal() {
        this.showAddModal = false;
    },
    async addBook() {
      this.errorMessage = '';
      try {
        await axios.post('http://127.0.0.1:5000/api/books', this.newBook);
        this.resetNewBook();
        this.closeAddModal();
        this.fetchBooks(1);
      } catch (error) {
        this.errorMessage = error.response?.data?.message || '添加图书失败';
        console.error('添加图书失败:', error);
      }
    },
    startEdit(book) {
      this.editId = book.id;
      this.editBook = { ...book };
    },
    cancelEdit() {
      this.editId = null;
      this.editBook = {};
    },
    async saveBook(id) {
      try {
        await axios.put(`http://127.0.0.1:5000/api/books/${id}`, this.editBook);
        this.cancelEdit();
        this.fetchBooks();
      } catch (error) {
        console.error('更新图书失败:', error);
      }
    },
    async deleteBook(id) {
      if (confirm('确定要删除这本书吗？')) {
        try {
          await axios.delete(`http://127.0.0.1:5000/api/books/${id}`);
          this.fetchBooks();
        } catch (error) {
          console.error('删除图书失败:', error);
        }
      }
    },
    resetNewBook() {
      this.newBook = { title: '', author: '', publisher_id: '', publication_date: '', isbn: '' };
    }
  }
};
</script>

<style scoped>
.books-container {
  padding: 2rem;
  background-color: #f4f7f9;
}

.page-title {
  font-size: 2rem;
  color: #333;
  margin-bottom: 2rem;
  text-align: center;
}

.card {
  background: #ffffff;
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
  padding: 2rem;
  margin-bottom: 2rem;
  transition: all 0.3s ease;
}

.card:hover {
  transform: translateY(-5px);
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.12);
}

.search-card {
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.search-bar {
    display: flex;
    align-items: center;
    gap: 1rem;
    flex: 1;
}

.search-select {
    padding: 0.8rem;
    border: 1px solid #ccc;
    border-radius: 4px;
    background-color: white;
    width: auto;
}

.search-input {
  max-width: 400px;
  flex-grow: 1;
}

.add-btn-icon {
    width: 50px;
    height: 50px;
    border-radius: 50%;
    font-size: 2rem;
    padding: 0;
    display: flex;
    justify-content: center;
    align-items: center;
    background: linear-gradient(45deg, #2ecc71, #27ae60);
    box-shadow: 0 4px 10px rgba(46, 204, 113, 0.3);
}

/* Modal Styles */
.modal-overlay {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background-color: rgba(0, 0, 0, 0.5);
    display: flex;
    justify-content: center;
    align-items: center;
    z-index: 1000;
    backdrop-filter: blur(5px);
}

.modal-content {
    background: white;
    padding: 2rem;
    border-radius: 12px;
    width: 90%;
    max-width: 600px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
    animation: modal-pop 0.3s ease-out;
}

@keyframes modal-pop {
    from { transform: scale(0.9); opacity: 0; }
    to { transform: scale(1); opacity: 1; }
}

.modal-title {
    font-size: 1.5rem;
    margin-bottom: 1.5rem;
    color: #333;
    border-bottom: 2px solid #f0f0f0;
    padding-bottom: 0.5rem;
}

.modal-actions {
    display: flex;
    justify-content: flex-end;
    gap: 1rem;
    margin-top: 1.5rem;
}

.form-row {
  display: flex;
  gap: 1rem;
  margin-bottom: 1rem;
}

.form-row > * {
  flex: 1;
}

input[type="text"],
input[type="date"],
select {
  width: 100%;
  padding: 0.8rem 1rem;
  border: 1px solid #ccc;
  border-radius: 4px;
  font-size: 1rem;
  transition: border-color 0.3s;
}

input[type="text"]:focus,
input[type="date"]:focus,
select:focus {
  outline: none;
  border-color: #3498db;
}

/* Buttons */
.btn {
  padding: 0.8rem 1.5rem;
  border: none;
  border-radius: 4px;
  color: white;
  font-size: 1rem;
  cursor: pointer;
  transition: background-color 0.3s, transform 0.2s;
}

.btn:hover {
  transform: translateY(-2px);
}

.search-btn {
  background: linear-gradient(45deg, #3498db, #2980b9);
}

.add-btn {
  background: linear-gradient(45deg, #2ecc71, #27ae60);
}

.btn-small {
  padding: 0.4rem 0.8rem;
  font-size: 0.8rem;
  margin-right: 0.5rem;
  border: none;
  border-radius: 3px;
  color: white;
  cursor: pointer;
  transition: opacity 0.3s;
}

.btn-small:hover {
  opacity: 0.85;
}

.save-btn { background-color: #f39c12; }
.cancel-btn { background-color: #7f8c8d; }
.edit-btn { background-color: #3498db; }
.delete-btn { background-color: #e74c3c; }

/* Table */
.book-table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 1rem;
}

.book-table th,
.book-table td {
  padding: 1rem;
  text-align: left;
  border-bottom: 1px solid #e0e0e0;
}

.book-table th {
  background-color: #f8f9fa;
  font-weight: 600;
  color: #34495e;
}

.book-table tbody tr:hover {
  background-color: #f1f5f8;
}

/* Pagination */
.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  margin-top: 2rem;
  gap: 1rem;
}

.page-btn {
  padding: 0.6rem 1.2rem;
  border: 1px solid #3498db;
  background-color: white;
  color: #3498db;
  border-radius: 4px;
  cursor: pointer;
  transition: background-color 0.3s, color 0.3s;
}

.page-btn:hover:not(:disabled) {
  background-color: #3498db;
  color: white;
}

.page-btn:disabled {
  border-color: #ccc;
  color: #ccc;
  cursor: not-allowed;
}

.error-message {
  color: #e74c3c;
  margin-top: 1rem;
}
</style>
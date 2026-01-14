<template>
  <div class="books-container">
    <h2 class="page-title">图书基本信息管理</h2>

    <!-- 搜索 -->
    <div class="card search-card">
      <form @submit.prevent="searchBooks" class="search-form">
        <input type="text" v-model="searchTerm" placeholder="按书名搜索..." class="search-input" />
        <button type="submit" class="btn search-btn">搜索</button>
      </form>
    </div>

    <!-- 添加图书 -->
    <div class="card add-book-card">
      <h3 class="card-title">添加新图书</h3>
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
          <input type="text" v-model="newBook.isbn" placeholder="ISBN" required />
        </div>
        <button type="submit" class="btn add-btn">确认添加</button>
        <p v-if="errorMessage" class="error-message">{{ errorMessage }}</p>
      </form>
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
      searchTerm: '',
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
    async fetchBooks(page = this.currentPage, title = this.searchTerm) {
      try {
        const params = {
          page,
          per_page: 10,
          title: title
        };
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
      this.currentPage = 1; // 重置到第一页
      this.fetchBooks();
    },
    changePage(page) {
      if (page > 0 && page <= this.totalPages) {
        this.fetchBooks(page);
      }
    },
    async addBook() {
      this.errorMessage = '';
      try {
        await axios.post('http://127.0.0.1:5000/api/books', this.newBook);
        this.resetNewBook();
        this.fetchBooks(1); // 添加后回到第一页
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

.card-title {
  font-size: 1.5rem;
  color: #34495e;
  margin-bottom: 1.5rem;
  border-bottom: 2px solid #e0e0e0;
  padding-bottom: 0.5rem;
}

/* Forms */
.search-form, .add-book-form {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.search-form {
  flex-direction: row;
  align-items: center;
}

.form-row {
  display: flex;
  gap: 1rem;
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
  align-self: flex-start;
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

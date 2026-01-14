<template>
  <div>
    <h2>图书基本信息管理</h2>

    <!-- 搜索 -->
    <form @submit.prevent="searchBooks">
      <input type="text" v-model="searchTerm" placeholder="按书名搜索" />
      <button type="submit">搜索</button>
    </form>

    <hr />

    <!-- 添加图书 -->
    <h3>添加新图书</h3>
    <form @submit.prevent="addBook">
      <input type="text" v-model="newBook.title" placeholder="书名" required />
      <input type="text" v-model="newBook.author" placeholder="作者" required />
      <select v-model="newBook.publisher_id" required>
        <option disabled value="">请选择出版社</option>
        <option v-for="p in publishers" :key="p.id" :value="p.id">{{ p.name }}</option>
      </select>
      <input type="date" v-model="newBook.publication_date" required />
      <input type="text" v-model="newBook.isbn" placeholder="ISBN" required />
      <button type="submit">添加图书</button>
      <p v-if="errorMessage" style="color: red;">{{ errorMessage }}</p>
    </form>

    <hr />

    <!-- 图书列表 -->
    <table>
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
              <button @click="saveBook(book.id)">保存</button>
              <button @click="cancelEdit">取消</button>
            </td>
          </template>
          <template v-else>
            <td>{{ book.title }}</td>
            <td>{{ book.author }}</td>
            <td>{{ book.publisher_name }}</td>
            <td>{{ book.publication_date }}</td>
            <td>{{ book.isbn }}</td>
            <td>
              <button @click="startEdit(book)">修改</button>
              <button @click="deleteBook(book.id)">删除</button>
            </td>
          </template>
        </tr>
      </tbody>
    </table>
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
      errorMessage: ''
    };
  },
  created() {
    this.fetchBooks();
    this.fetchPublishers();
  },
  methods: {
    async fetchBooks(title = '') {
      try {
        const url = title ? `http://127.0.0.1:5000/api/books?title=${title}` : 'http://127.0.0.1:5000/api/books';
        const response = await axios.get(url);
        this.books = response.data;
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
      this.fetchBooks(this.searchTerm);
    },
    async addBook() {
      this.errorMessage = '';
      try {
        await axios.post('http://127.0.0.1:5000/api/books', this.newBook);
        this.resetNewBook();
        this.fetchBooks();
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

<template>
  <div>
    <h2>图书馆藏信息管理</h2>

    <!-- 搜索 -->
    <form @submit.prevent="searchCollections">
      <input type="text" v-model="searchTerm" placeholder="按书名搜索" />
      <button type="submit">搜索</button>
    </form>

    <hr />

    <!-- 添加馆藏 -->
    <h3>添加新馆藏</h3>
    <form @submit.prevent="addCollection">
      <select v-model="newCollection.book_id" required>
        <option disabled value="">请选择要入库的图书</option>
        <option v-for="book in allBooks" :key="book.id" :value="book.id">{{ book.title }}</option>
      </select>
      <button type="submit">添加馆藏副本</button>
      <p v-if="errorMessage" style="color: red;">{{ errorMessage }}</p>
    </form>

    <hr />

    <!-- 馆藏列表 -->
    <table>
      <thead>
        <tr>
          <th>馆藏ID</th>
          <th>书名</th>
          <th>作者</th>
          <th>出版社</th>
          <th>状态</th>
          <th>借阅人</th>
          <th>借阅时间</th>
          <th>操作</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="coll in collections" :key="coll.id">
          <td>{{ coll.id }}</td>
          <td>{{ coll.book_title }}</td>
          <td>{{ coll.book_author }}</td>
          <td>{{ coll.publisher_name }}</td>
          <td>{{ coll.status }}</td>
          <td>{{ coll.borrower_name || '-' }}</td>
          <td>{{ coll.borrow_time || '-' }}</td>
          <td>
            <button v-if="coll.status === '在馆'" @click="borrowCollection(coll.id)">借阅</button>
            <button v-if="coll.status === '已借出'" @click="returnCollection(coll.id)">归还</button>
            <button @click="deleteCollection(coll.id)">删除</button>
          </td>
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
      collections: [],
      allBooks: [],
      searchTerm: '',
      newCollection: {
        book_id: ''
      },
      errorMessage: ''
    };
  },
  created() {
    this.fetchCollections();
    this.fetchAllBooks();
  },
  methods: {
    async fetchCollections(title = '') {
      try {
        const url = title ? `http://127.0.0.1:5000/api/collections?title=${title}` : 'http://127.0.0.1:5000/api/collections';
        const response = await axios.get(url);
        this.collections = response.data;
      } catch (error) {
        console.error('获取馆藏列表失败:', error);
      }
    },
    async fetchAllBooks() {
      try {
        const response = await axios.get('http://127.0.0.1:5000/api/books');
        this.allBooks = response.data;
      } catch (error) {
        console.error('获取所有图书列表失败:', error);
      }
    },
    searchCollections() {
      this.fetchCollections(this.searchTerm);
    },
    async addCollection() {
      this.errorMessage = '';
      try {
        await axios.post('http://127.0.0.1:5000/api/collections', this.newCollection);
        this.newCollection.book_id = '';
        this.fetchCollections();
      } catch (error) {
        this.errorMessage = error.response?.data?.message || '添加馆藏失败';
        console.error('添加馆藏失败:', error);
      }
    },
    async borrowCollection(id) {
      const borrowerName = prompt('请输入借阅人姓名:');
      if (borrowerName) {
        try {
          await axios.post(`http://127.0.0.1:5000/api/collections/${id}/borrow`, { borrower_name: borrowerName });
          this.fetchCollections();
        } catch (error) {
          alert(error.response?.data?.message || '借阅失败');
          console.error('借阅失败:', error);
        }
      }
    },
    async returnCollection(id) {
      if (confirm('确定要归还这本书吗？')) {
        try {
          await axios.post(`http://127.0.0.1:5000/api/collections/${id}/return`);
          this.fetchCollections();
        } catch (error) {
          alert(error.response?.data?.message || '归还失败');
          console.error('归还失败:', error);
        }
      }
    },
    async deleteCollection(id) {
      if (confirm('确定要删除这个馆藏副本吗？这通常只在实体书报废时操作。')) {
        try {
          await axios.delete(`http://127.0.0.1:5000/api/collections/${id}`);
          this.fetchCollections();
        } catch (error) {
          console.error('删除馆藏失败:', error);
        }
      }
    }
  }
};
</script>

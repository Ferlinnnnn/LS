<template>
  <div class="collections-container">
    <h2>图书馆藏信息管理</h2>

    <div class="controls-container">
      <form @submit.prevent="searchCollections" class="search-form">
        <input type="text" v-model="searchTerm" placeholder="按书名搜索" />
        <button type="submit" class="gradient-button">搜索</button>
      </form>

      <div class="add-collection-form">
        <h3>添加新馆藏</h3>
        <form @submit.prevent="addCollection">
          <select v-model="newCollection.book_id" required>
            <option disabled value="">请选择要入库的图书</option>
            <option v-for="book in allBooks" :key="book.id" :value="book.id">{{ book.title }}</option>
          </select>
          <button type="submit" class="gradient-button">添加馆藏副本</button>
          <p v-if="errorMessage" class="error-message">{{ errorMessage }}</p>
        </form>
      </div>
    </div>

    <div class="collections-grid">
      <div v-for="coll in collections" :key="coll.id" class="collection-card">
        <h4>{{ coll.book_title }}</h4>
        <p><strong>作者:</strong> {{ coll.book_author }}</p>
        <p><strong>出版社:</strong> {{ coll.publisher_name }}</p>
        <p><strong>状态:</strong> <span :class="statusClass(coll.status)">{{ coll.status }}</span></p>
        <p v-if="coll.status === '已借出'"><strong>借阅人:</strong> {{ coll.borrower_name }}</p>
        <p v-if="coll.status === '已借出'"><strong>借阅时间:</strong> {{ coll.borrow_time }}</p>
        <div class="card-actions">
          <button v-if="coll.status === '在馆'" @click="borrowCollection(coll.id)" class="gradient-button">借阅</button>
          <button v-if="coll.status === '已借出'" @click="returnCollection(coll.id)" class="gradient-button">归还</button>
          <button @click="deleteCollection(coll.id)" class="delete-button">删除</button>
        </div>
      </div>
    </div>

    <div class="pagination-controls">
      <button @click="changePage(currentPage - 1)" :disabled="currentPage <= 1" class="gradient-button">上一页</button>
      <span>第 {{ currentPage }} / {{ totalPages }} 页</span>
      <button @click="changePage(currentPage + 1)" :disabled="currentPage >= totalPages" class="gradient-button">下一页</button>
    </div>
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
      errorMessage: '',
      currentPage: 1,
      totalPages: 1,
      totalItems: 0,
    };
  },
  created() {
    this.fetchCollections();
    this.fetchAllBooks();
  },
  methods: {
    async fetchCollections(page = this.currentPage, title = this.searchTerm) {
      try {
        const params = { page, per_page: 10, title };
        const response = await axios.get('http://127.0.0.1:5000/api/collections', { params });
        this.collections = response.data.collections;
        this.totalPages = response.data.total_pages;
        this.currentPage = response.data.current_page;
        this.totalItems = response.data.total_items;
      } catch (error) {
        console.error('获取馆藏列表失败:', error);
      }
    },
    async fetchAllBooks() {
      try {
        // 获取所有图书用于下拉列表，这里可以优化为分页或搜索
        const response = await axios.get('http://127.0.0.1:5000/api/books', { params: { per_page: 1000 } });
        this.allBooks = response.data.books;
      } catch (error) {
        console.error('获取所有图书列表失败:', error);
      }
    },
    searchCollections() {
      this.currentPage = 1;
      this.fetchCollections();
    },
    changePage(page) {
      if (page > 0 && page <= this.totalPages) {
        this.currentPage = page;
        this.fetchCollections();
      }
    },
    statusClass(status) {
      return {
        'status-in-library': status === '在馆',
        'status-borrowed': status === '已借出',
      };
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

<style scoped>
.collections-container {
  padding: 2rem;
  font-family: 'Arial', sans-serif;
}

.controls-container {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 2rem;
}

.search-form, .add-collection-form {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.search-form input, .add-collection-form select {
  padding: 0.5rem;
  border: 1px solid #ccc;
  border-radius: 4px;
}

.gradient-button {
  padding: 0.5rem 1rem;
  border: none;
  border-radius: 4px;
  color: white;
  background-image: linear-gradient(to right, #4facfe 0%, #00f2fe 100%);
  cursor: pointer;
  transition: opacity 0.3s;
}

.gradient-button:hover {
  opacity: 0.8;
}

.gradient-button:disabled {
  background-image: linear-gradient(to right, #b2b2b2 0%, #e0e0e0 100%);
  cursor: not-allowed;
}

.delete-button {
  padding: 0.5rem 1rem;
  border: none;
  border-radius: 4px;
  color: white;
  background-color: #ff4d4d;
  cursor: pointer;
  transition: background-color 0.3s;
}

.delete-button:hover {
  background-color: #cc0000;
}

.error-message {
  color: red;
  font-size: 0.9rem;
}

.collections-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 1.5rem;
}

.collection-card {
  background: #fff;
  border-radius: 8px;
  padding: 1.5rem;
  box-shadow: 0 4px 8px rgba(0,0,0,0.1);
  transition: transform 0.2s;
}

.collection-card:hover {
  transform: translateY(-5px);
}

.collection-card h4 {
  margin-top: 0;
  color: #333;
}

.status-in-library {
  color: green;
  font-weight: bold;
}

.status-borrowed {
  color: orange;
  font-weight: bold;
}

.card-actions {
  margin-top: 1rem;
  display: flex;
  gap: 0.5rem;
}

.pagination-controls {
  display: flex;
  justify-content: center;
  align-items: center;
  margin-top: 2rem;
  gap: 1rem;
}
</style>

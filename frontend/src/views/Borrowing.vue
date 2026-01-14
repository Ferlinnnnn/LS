<template>
  <div class="borrowing-container">
    <div class="tabs">
      <button @click="activeTab = 'borrow'" :class="{ active: activeTab === 'borrow' }">图书借阅</button>
      <button @click="activeTab = 'return'" :class="{ active: activeTab === 'return' }">图书归还</button>
    </div>

    <!-- 图书借阅 -->
    <div v-if="activeTab === 'borrow'" class="borrow-section">
      <h2>图书借阅</h2>
      <form @submit.prevent="borrowBook" class="borrow-form">
        <div>
          <label for="readerId">读者ID:</label>
          <input type="number" id="readerId" v-model.number="borrowData.reader_id" required />
        </div>
        <div>
          <label for="collectionId">馆藏ID:</label>
          <input type="number" id="collectionId" v-model.number="borrowData.collection_id" required />
        </div>
        <button type="submit" class="gradient-button">确认借阅</button>
      </form>
      <p v-if="borrowMessage" class="message">{{ borrowMessage }}</p>
    </div>

    <!-- 图书归还 -->
    <div v-if="activeTab === 'return'" class="return-section">
      <h2>图书归还</h2>
      <form @submit.prevent="searchBorrowedBooks" class="search-form">
        <input type="text" v-model="searchTerm" placeholder="按书名搜索已借出图书" />
        <button type="submit" class="gradient-button">搜索</button>
      </form>

      <div class="borrowed-grid">
        <div v-for="coll in borrowedBooks" :key="coll.id" class="borrowed-card">
          <h4>{{ coll.book_title }}</h4>
          <p><strong>作者:</strong> {{ coll.book_author }}</p>
          <p><strong>借阅人:</strong> {{ coll.borrower_name }}</p>
          <p><strong>借阅时间:</strong> {{ coll.borrow_time }}</p>
          <div class="card-actions">
            <button @click="returnCollection(coll.id)" class="gradient-button">归还</button>
          </div>
        </div>
      </div>
       <p v-if="borrowedBooks.length === 0">当前没有已借出的图书。</p>

      <div class="pagination-controls">
        <button @click="changePage(currentPage - 1)" :disabled="currentPage <= 1" class="gradient-button">上一页</button>
        <span>第 {{ currentPage }} / {{ totalPages }} 页</span>
        <button @click="changePage(currentPage + 1)" :disabled="currentPage >= totalPages" class="gradient-button">下一页</button>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  data() {
    return {
      activeTab: 'borrow',
      borrowedBooks: [],
      searchTerm: '',
      borrowData: {
        reader_id: null,
        collection_id: null,
      },
      borrowMessage: '',
      currentPage: 1,
      totalPages: 1,
    };
  },
  watch: {
    activeTab(newTab) {
      if (newTab === 'return') {
        this.fetchBorrowedBooks();
      }
    }
  },
  created() {
    if (this.activeTab === 'return') {
      this.fetchBorrowedBooks();
    }
  },
  methods: {
    async fetchBorrowedBooks(page = this.currentPage, title = this.searchTerm) {
      try {
        const params = { page, per_page: 10, title };
        const response = await axios.get('http://127.0.0.1:5000/api/borrowed-collections', { params });
        this.borrowedBooks = response.data.collections;
        this.totalPages = response.data.total_pages;
        this.currentPage = response.data.current_page;
      } catch (error) {
        console.error('获取已借出图书列表失败:', error);
      }
    },
    searchBorrowedBooks() {
      this.currentPage = 1;
      this.fetchBorrowedBooks();
    },
    changePage(page) {
      if (page > 0 && page <= this.totalPages) {
        this.currentPage = page;
        this.fetchBorrowedBooks();
      }
    },
    async borrowBook() {
      this.borrowMessage = '';
      if (!this.borrowData.reader_id || !this.borrowData.collection_id) {
        this.borrowMessage = '读者ID和馆藏ID不能为空';
        return;
      }
      try {
        const response = await axios.post('http://127.0.0.1:5000/api/borrow', this.borrowData);
        this.borrowMessage = response.data.message;
        this.borrowData.reader_id = null;
        this.borrowData.collection_id = null;
      } catch (error) {
        this.borrowMessage = error.response?.data?.message || '借阅失败';
        console.error('借阅失败:', error);
      }
    },
    async returnCollection(id) {
      if (confirm('确定要归还这本书吗？')) {
        try {
          await axios.post(`http://127.0.0.1:5000/api/collections/${id}/return`);
          this.fetchBorrowedBooks(); // Re-fetch to update the list
        } catch (error) {
          alert(error.response?.data?.message || '归还失败');
          console.error('归还失败:', error);
        }
      }
    }
  }
};
</script>

<style scoped>
.borrowing-container {
  padding: 2rem;
}

.tabs {
  margin-bottom: 2rem;
}

.tabs button {
  padding: 0.5rem 1rem;
  border: 1px solid #ccc;
  background-color: #f0f0f0;
  cursor: pointer;
}

.tabs button.active {
  background-color: #fff;
  border-bottom: 1px solid #fff;
}

.borrow-form, .search-form {
  margin-bottom: 2rem;
  display: flex;
  flex-direction: column;
  gap: 1rem;
  max-width: 400px;
}

.borrow-form div {
  display: flex;
  flex-direction: column;
}

.gradient-button {
  padding: 0.5rem 1rem;
  border: none;
  border-radius: 4px;
  color: white;
  background-image: linear-gradient(to right, #4facfe 0%, #00f2fe 100%);
  cursor: pointer;
}

.borrowed-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 1.5rem;
  margin-top: 2rem;
}

.borrowed-card {
  background: #fff;
  border-radius: 8px;
  padding: 1.5rem;
  box-shadow: 0 4px 8px rgba(0,0,0,0.1);
}

.pagination-controls {
  display: flex;
  justify-content: center;
  align-items: center;
  margin-top: 2rem;
  gap: 1rem;
}
</style>

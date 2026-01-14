<template>
  <div class="collections-container">
    <div class="header-actions">
      <h2>图书馆藏信息管理</h2>
      <button @click="openAddModal" class="btn add-btn-icon" title="批量添加馆藏">+</button>
    </div>

    <div class="controls-container">
      <form @submit.prevent="searchCollections" class="search-form">
        <select v-model="searchField" class="search-select">
          <option value="title">按书名</option>
          <option value="author">按作者</option>
          <option value="isbn">按ISBN</option>
        </select>
        <input type="text" v-model="searchTerm" placeholder="请输入搜索内容" class="search-input" />
        <button type="submit" class="gradient-button">搜索</button>
      </form>
    </div>

    <!-- 批量添加馆藏浮窗 -->
    <div v-if="showAddModal" class="modal-overlay" @click.self="closeAddModal">
      <div class="modal-content large-modal">
        <h3 class="modal-title">批量添加馆藏</h3>
        
        <div class="modal-search">
          <input type="text" v-model="bookSearchTerm" placeholder="搜索要添加的图书..." class="modal-input search-input" />
        </div>

        <div class="book-list-container">
          <table class="book-selection-table">
            <thead>
              <tr>
                <th>
                  <input type="checkbox" @change="toggleSelectAll" :checked="isAllSelected" />
                </th>
                <th>书名</th>
                <th>作者</th>
                <th>出版社</th>
                <th>ISBN</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="book in filteredBooks" :key="book.id" @click="toggleSelection(book.id)" :class="{ selected: selectedBookIds.includes(book.id) }">
                <td>
                  <input type="checkbox" :checked="selectedBookIds.includes(book.id)" @click.stop="toggleSelection(book.id)" />
                </td>
                <td>{{ book.title }}</td>
                <td>{{ book.author }}</td>
                <td>{{ book.publisher_name }}</td>
                <td>{{ book.isbn }}</td>
              </tr>
            </tbody>
          </table>
        </div>

        <p v-if="errorMessage" class="error-message">{{ errorMessage }}</p>
        
        <div class="modal-actions">
          <span class="selection-info">已选择 {{ selectedBookIds.length }} 本图书</span>
          <button @click="batchAddCollections" class="btn add-btn" :disabled="selectedBookIds.length === 0">确认入库</button>
          <button @click="closeAddModal" class="btn cancel-btn">取消</button>
        </div>
      </div>
    </div>

    <div class="card collection-list-card">
      <table class="collection-table">
        <thead>
          <tr>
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
            <td>{{ coll.book_title }}</td>
            <td>{{ coll.book_author }}</td>
            <td>{{ coll.publisher_name }}</td>
            <td><span :class="statusClass(coll.status)">{{ coll.status }}</span></td>
            <td>{{ coll.borrower_name || '-' }}</td>
            <td>{{ coll.borrow_time || '-' }}</td>
            <td>
              <button v-if="coll.status === '在馆'" @click="borrowCollection(coll.id)" class="btn-small gradient-button">借阅</button>
              <button v-if="coll.status === '已借出'" @click="returnCollection(coll.id)" class="btn-small gradient-button">归还</button>
              <button @click="deleteCollection(coll.id)" class="btn-small delete-btn">删除</button>
            </td>
          </tr>
        </tbody>
      </table>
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
      searchField: 'title',
      searchTerm: '',
      newCollection: {
        book_id: ''
      },
      errorMessage: '',
      currentPage: 1,
      totalPages: 1,
      totalItems: 0,
      showAddModal: false,
      bookSearchTerm: '',
      selectedBookIds: []
    };
  },
  computed: {
    filteredBooks() {
      if (!this.bookSearchTerm) return this.allBooks;
      const lowerTerm = this.bookSearchTerm.toLowerCase();
      return this.allBooks.filter(book => 
        book.title.toLowerCase().includes(lowerTerm) || 
        book.author.toLowerCase().includes(lowerTerm) ||
        book.isbn.includes(lowerTerm)
      );
    },
    isAllSelected() {
      return this.filteredBooks.length > 0 && this.filteredBooks.every(book => this.selectedBookIds.includes(book.id));
    }
  },
  created() {
    this.fetchCollections();
    this.fetchAllBooks();
  },
  methods: {
    async fetchCollections(page = this.currentPage) {
      try {
        const params = { page, per_page: 10 };
        if (this.searchTerm) {
          params[this.searchField] = this.searchTerm;
        }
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
    openAddModal() {
      this.showAddModal = true;
      this.selectedBookIds = [];
      this.bookSearchTerm = '';
      this.errorMessage = '';
    },
    closeAddModal() {
      this.showAddModal = false;
      this.selectedBookIds = [];
      this.errorMessage = '';
    },
    toggleSelection(id) {
      const index = this.selectedBookIds.indexOf(id);
      if (index === -1) {
        this.selectedBookIds.push(id);
      } else {
        this.selectedBookIds.splice(index, 1);
      }
    },
    toggleSelectAll(event) {
      if (event.target.checked) {
        // Select all currently filtered books
        const idsToAdd = this.filteredBooks.map(b => b.id);
        // Merge unique ids
        this.selectedBookIds = [...new Set([...this.selectedBookIds, ...idsToAdd])];
      } else {
        // Deselect all currently filtered books
        const idsToRemove = this.filteredBooks.map(b => b.id);
        this.selectedBookIds = this.selectedBookIds.filter(id => !idsToRemove.includes(id));
      }
    },
    async batchAddCollections() {
      this.errorMessage = '';
      if (this.selectedBookIds.length === 0) return;
      
      const count = this.selectedBookIds.length;
      try {
        await axios.post('http://127.0.0.1:5000/api/collections', { book_ids: this.selectedBookIds });
        this.closeAddModal();
        this.fetchCollections();
        alert(`成功入库 ${count} 本图书`);
      } catch (error) {
        this.errorMessage = error.response?.data?.message || '批量添加馆藏失败';
        console.error('批量添加馆藏失败:', error);
      }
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
  min-height: 100vh;
  background-color: #f9f9f9;
}

.header-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
}

.header-actions h2 {
  margin: 0;
  color: #333;
}

.controls-container {
  margin-bottom: 2rem;
}

.search-input {
  max-width: 400px;
}

.add-btn-icon {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  background: linear-gradient(135deg, #4facfe, #00f2fe);
  color: white;
  font-size: 2rem;
  border: none;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.2);
  transition: transform 0.3s, box-shadow 0.3s;
}

.add-btn-icon:hover {
  transform: rotate(90deg) scale(1.1);
  box-shadow: 0 6px 15px rgba(0, 0, 0, 0.3);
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
  background-color: white;
  padding: 2rem;
  border-radius: 12px;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.2);
  width: 90%;
  max-width: 800px; /* Wider for table */
  max-height: 90vh;
  display: flex;
  flex-direction: column;
  animation: slideIn 0.3s ease-out;
}

@keyframes slideIn {
  from { transform: translateY(-20px); opacity: 0; }
  to { transform: translateY(0); opacity: 1; }
}

.modal-title {
  margin-top: 0;
  color: #333;
  margin-bottom: 1rem;
  text-align: center;
}

.modal-search {
  margin-bottom: 1rem;
}

.book-list-container {
  flex: 1;
  overflow-y: auto;
  border: 1px solid #eee;
  border-radius: 4px;
  margin-bottom: 1rem;
}

.book-selection-table {
  width: 100%;
  border-collapse: collapse;
}

.book-selection-table th,
.book-selection-table td {
  padding: 10px;
  text-align: left;
  border-bottom: 1px solid #eee;
}

.book-selection-table th {
  background-color: #f5f5f5;
  position: sticky;
  top: 0;
}

.book-selection-table tr:hover {
  background-color: #f0f7ff;
  cursor: pointer;
}

.book-selection-table tr.selected {
  background-color: #e6f7ff;
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  align-items: center;
  gap: 1rem;
  margin-top: 1rem;
}

.selection-info {
  margin-right: auto;
  color: #666;
}

.btn {
  padding: 0.8rem 1.5rem;
  border: none;
  border-radius: 4px;
  color: white;
  font-size: 1rem;
  cursor: pointer;
  transition: background-color 0.3s;
}

.add-btn { background: linear-gradient(45deg, #2ecc71, #27ae60); }
.cancel-btn { background-color: #7f8c8d; }
.add-btn:disabled { opacity: 0.5; cursor: not-allowed; }

.search-form {
  display: flex;
  gap: 1rem;
  align-items: center;
}

.search-form input {
  padding: 0.8rem;
  border: 1px solid #ccc;
  border-radius: 4px;
  flex: 1;
}

/* Table Styles */
.collection-table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 1rem;
}

.collection-table th,
.collection-table td {
  border: 1px solid #e0e0e0;
  padding: 12px;
  text-align: left;
}

.collection-table th {
  background-color: #f8f9fa;
  font-weight: 600;
  color: #495057;
}

.collection-table tr:hover {
  background-color: #f1f3f5;
}

/* Button Styles */
.btn-small {
  padding: 0.4rem 0.8rem;
  margin-right: 0.5rem;
  border-radius: 4px;
  border: none;
  cursor: pointer;
  color: white;
  font-size: 0.9rem;
  transition: opacity 0.2s;
}

.btn-small:hover {
  opacity: 0.9;
}

.delete-btn {
  background-image: linear-gradient(to right, #ff416c, #ff4b2b);
}

.gradient-button {
  padding: 0.6rem 1.2rem;
  border: none;
  border-radius: 1px;
  color: white;
  background-image: linear-gradient(to right, #4facfe 0%, #00f2fe 100%);
  cursor: pointer;
  transition: opacity 0.3s;
}

.gradient-button:hover {
  opacity: 0.8;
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
  margin-top: 0.5rem;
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

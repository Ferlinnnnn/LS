<template>
  <div class="publishers-container">
    <h2 class="page-title">出版社信息管理</h2>

    <!-- 搜索栏 + 添加按钮 -->
    <div class="card search-card">
      <div class="search-bar">
        <input type="text" v-model="searchName" placeholder="按名称搜索..." class="search-input" />
        <button @click="searchPublishers" class="btn search-btn">搜索</button>
      </div>
      <button @click="openAddModal" class="btn add-btn-icon" title="添加出版社">+</button>
    </div>

    <!-- 添加出版社弹窗 -->
    <div v-if="showAddModal" class="modal-overlay" @click.self="closeAddModal">
      <div class="modal-content">
        <h3 class="modal-title">添加新出版社</h3>
        <form @submit.prevent="addPublisher" class="add-publisher-form">
          <input type="text" v-model="newPublisher.name" placeholder="出版社名称" required />
          <p v-if="errorMessage" class="error-message">{{ errorMessage }}</p>
          <div class="modal-actions">
            <button type="submit" class="btn add-btn">确认添加</button>
            <button type="button" @click="closeAddModal" class="btn cancel-btn">取消</button>
          </div>
        </form>
      </div>
    </div>

    <!-- 出版社列表 -->
    <div class="card publisher-list-card">
      <table class="publisher-table">
        <thead>
          <tr>
            <th>ID</th>
            <th>名称</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="publisher in publishers" :key="publisher.id">
            <td>{{ publisher.id }}</td>
            <template v-if="editId !== publisher.id">
              <td>{{ publisher.name }}</td>
              <td>
                <button @click="toggleEdit(publisher)" class="btn-small edit-btn">修改</button>
                <button @click="deletePublisher(publisher.id)" class="btn-small delete-btn">删除</button>
              </td>
            </template>
            <template v-else>
              <td><input type="text" v-model="editPublisher.name" /></td>
              <td>
                <button @click="savePublisher(publisher.id)" class="btn-small save-btn">保存</button>
                <button @click="toggleEdit(null)" class="btn-small cancel-btn">取消</button>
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
      publishers: [],
      newPublisher: { name: '' },
      errorMessage: '',
      editId: null,
      editPublisher: {},
      searchName: '',
      currentPage: 1,
      totalPages: 1,
      totalItems: 0,
      showAddModal: false,
    };
  },
  created() {
    this.fetchPublishers();
  },
  methods: {
    async fetchPublishers(page = this.currentPage, name = this.searchName) {
      try {
        const params = { page, per_page: 10, name };
        const response = await axios.get('http://127.0.0.1:5000/api/publishers', { params });
        this.publishers = response.data.publishers;
        this.totalPages = response.data.total_pages;
        this.currentPage = response.data.current_page;
        this.totalItems = response.data.total_items;
      } catch (error) {
        console.error('获取出版社列表失败:', error);
      }
    },
    searchPublishers() {
      this.currentPage = 1;
      this.fetchPublishers();
    },
    changePage(page) {
      if (page > 0 && page <= this.totalPages) {
        this.fetchPublishers(page);
      }
    },
    openAddModal() {
        this.showAddModal = true;
        this.errorMessage = '';
        this.newPublisher.name = '';
    },
    closeAddModal() {
        this.showAddModal = false;
    },
    async addPublisher() {
      this.errorMessage = '';
      try {
        await axios.post('http://127.0.0.1:5000/api/publishers', this.newPublisher);
        this.newPublisher.name = '';
        this.closeAddModal();
        this.fetchPublishers(1);
      } catch (error) {
        this.errorMessage = error.response?.data?.message || '添加出版社失败';
        console.error('添加出版社失败:', error);
      }
    },
    toggleEdit(publisher) {
      if (publisher) {
        this.editId = publisher.id;
        this.editPublisher = { ...publisher };
        this.errorMessage = '';
      } else {
        this.editId = null;
        this.editPublisher = {};
      }
    },
    async savePublisher(id) {
      this.errorMessage = '';
      try {
        await axios.put(`http://127.0.0.1:5000/api/publishers/${id}`, this.editPublisher);
        this.toggleEdit(null);
        this.fetchPublishers(this.currentPage);
      } catch (error) {
        this.errorMessage = error.response?.data?.message || '更新出版社失败';
        console.error('更新出版社失败:', error);
      }
    },
    async deletePublisher(id) {
      if (confirm('确定要删除这个出版社吗？')) {
        try {
          await axios.delete(`http://127.0.0.1:5000/api/publishers/${id}`);
          this.fetchPublishers(this.currentPage);
        } catch (error) {
          console.error('删除出版社失败:', error);
          alert('删除出版社失败！');
        }
      }
    }
  }
};
</script>

<style scoped>
.publishers-container {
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
    max-width: 500px;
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

input[type="text"] {
  width: 100%;
  padding: 0.8rem 1rem;
  border: 1px solid #ccc;
  border-radius: 4px;
  font-size: 1rem;
  transition: border-color 0.3s;
}

input[type="text"]:focus {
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
.publisher-table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 1rem;
}

.publisher-table th,
.publisher-table td {
  padding: 1rem;
  text-align: left;
  border-bottom: 1px solid #e0e0e0;
}

.publisher-table th {
  background-color: #f8f9fa;
  font-weight: 600;
  color: #34495e;
}

.publisher-table tbody tr:hover {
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
  margin-left: 1rem;
}
</style>
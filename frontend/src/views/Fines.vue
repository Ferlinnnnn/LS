<template>
  <div class="fines-container">
    <h2 class="title">罚款管理</h2>

    <div class="controls">
      <input type="text" v-model="searchReaderName" placeholder="按读者姓名搜索..." @keyup.enter="fetchFines(1)" class="search-input">
      <button @click="fetchFines(1)" class="search-button">搜索</button>
    </div>

    <div v-if="fines.length > 0" class="card fine-list-card">
      <table class="fine-table">
        <thead>
          <tr>
            <th>书名</th>
            <th>读者</th>
            <th>应还日期</th>
            <th>归还日期</th>
            <th>罚款金额</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="fine in fines" :key="fine.borrow_record_id">
            <td>{{ fine.book_title }}</td>
            <td>{{ fine.reader_name }}</td>
            <td>{{ fine.due_date }}</td>
            <td>{{ fine.return_date }}</td>
            <td class="fine-amount">{{ fine.fine_amount.toFixed(2) }} 元</td>
            <td>
              <button @click="payFine(fine.borrow_record_id)" class="btn-small pay-btn">缴纳罚款</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <p v-else class="no-data">没有找到匹配的罚款记录。</p>

    <div v-if="totalPages > 1" class="pagination">
      <button @click="fetchFines(currentPage - 1)" :disabled="currentPage <= 1">上一页</button>
      <span>第 {{ currentPage }} 页 / 共 {{ totalPages }} 页</span>
      <button @click="fetchFines(currentPage + 1)" :disabled="currentPage >= totalPages">下一页</button>
    </div>
    
    <p v-if="message" class="message">{{ message }}</p>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  data() {
    return {
      fines: [],
      message: '',
      searchReaderName: '',
      currentPage: 1,
      totalPages: 1,
      totalItems: 0,
    };
  },
  created() {
    this.fetchFines();
  },
  methods: {
    async fetchFines(page = this.currentPage) {
      this.message = '';
      try {
        const response = await axios.get('http://127.0.0.1:5000/api/fines', {
          params: {
            page: page,
            per_page: 10,
            reader_name: this.searchReaderName,
          }
        });
        this.fines = response.data.fines;
        this.totalPages = response.data.total_pages;
        this.currentPage = response.data.current_page;
        this.totalItems = response.data.total_items;
      } catch (error) {
        this.message = '获取罚款列表失败';
        console.error('获取罚款列表失败:', error);
      }
    },
    async payFine(borrowRecordId) {
      this.message = '';
      if (confirm('确定要为该记录缴纳罚款吗？')) {
        try {
          const response = await axios.post(`http://127.0.0.1:5000/api/fines/${borrowRecordId}/pay`);
          this.message = response.data.message;
          // 如果当前页在缴纳后变为空，则尝试返回上一页
          if (this.fines.length === 1 && this.currentPage > 1) {
            this.fetchFines(this.currentPage - 1);
          } else {
            this.fetchFines(this.currentPage);
          }
        } catch (error) {
          this.message = error.response?.data?.message || '缴纳罚款失败';
          console.error('缴纳罚款失败:', error);
        }
      }
    }
  }
};
</script>

<style scoped>
.fines-container {
  padding: 2rem;
  background-color: #f9f9f9;
}

.title {
  text-align: center;
  color: #333;
  margin-bottom: 2rem;
}

.controls {
  display: flex;
  justify-content: center;
  margin-bottom: 2rem;
  gap: 1rem;
}

.search-input {
  padding: 0.5rem 1rem;
  border: 1px solid #ccc;
  border-radius: 20px;
  width: 300px;
  transition: all 0.3s ease;
}

.search-input:focus {
  outline: none;
  border-color: #007bff;
  box-shadow: 0 0 5px rgba(0, 123, 255, 0.5);
}

.search-button {
  padding: 0.5rem 1.5rem;
  border: none;
  border-radius: 20px;
  background-image: linear-gradient(to right, #6a11cb 0%, #2575fc 100%);
  color: white;
  cursor: pointer;
  transition: transform 0.2s;
}

.search-button:hover {
  transform: scale(1.05);
}

.fines-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 1.5rem;
}

.fine-card {
  background: #fff;
  border-radius: 10px;
  padding: 1.5rem;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
  transition: transform 0.3s ease, box-shadow 0.3s ease;
  display: flex;
  flex-direction: column;
}

.fine-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
}

.fine-card h4 {
  margin-top: 0;
  color: #007bff;
}

.fine-card p {
  margin: 0.5rem 0;
  color: #666;
  flex-grow: 1;
}

.fine-amount {
  font-weight: bold;
  color: #dc3545;
}

.pay-button {
  margin-top: 1rem;
  padding: 0.6rem;
  border: none;
  border-radius: 5px;
  background-image: linear-gradient(to right, #dc3545 0%, #f7797d 100%);
  color: white;
  cursor: pointer;
  transition: background-color 0.3s;
  align-self: center;
  width: 80%;
}

.pay-button:hover {
  opacity: 0.9;
}

.no-data {
  text-align: center;
  color: #888;
  margin-top: 3rem;
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  margin-top: 2rem;
  gap: 1rem;
}

.pagination button {
  padding: 0.5rem 1rem;
  border: 1px solid #ccc;
  background-color: #fff;
  cursor: pointer;
}

.pagination button:disabled {
  cursor: not-allowed;
  opacity: 0.5;
}

.message {
  text-align: center;
  margin-top: 1rem;
  color: #dc3545;
}

/* Table Styles */
.fine-table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 1rem;
}

.fine-table th,
.fine-table td {
  border: 1px solid #e0e0e0;
  padding: 12px;
  text-align: left;
}

.fine-table th {
  background-color: #f8f9fa;
  font-weight: 600;
  color: #495057;
}

.fine-table tr:hover {
  background-color: #f1f3f5;
}

.btn-small {
  padding: 0.4rem 0.8rem;
  border-radius: 4px;
  border: none;
  cursor: pointer;
  color: white;
  font-size: 0.9rem;
}

.pay-btn {
  background-image: linear-gradient(to right, #dc3545 0%, #f7797d 100%);
}
</style>

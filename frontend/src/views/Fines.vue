<template>
  <div>
    <h2>罚款管理</h2>
    <table>
      <thead>
        <tr>
          <th>借阅记录ID</th>
          <th>读者姓名</th>
          <th>书名</th>
          <th>应还日期</th>
          <th>归还日期</th>
          <th>罚款金额</th>
          <th>操作</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="fine in fines" :key="fine.borrow_record_id">
          <td>{{ fine.borrow_record_id }}</td>
          <td>{{ fine.reader_name }}</td>
          <td>{{ fine.book_title }}</td>
          <td>{{ fine.due_date }}</td>
          <td>{{ fine.return_date }}</td>
          <td>{{ fine.fine_amount.toFixed(2) }} 元</td>
          <td>
            <button @click="payFine(fine.borrow_record_id)">缴纳罚款</button>
          </td>
        </tr>
      </tbody>
    </table>
    <p v-if="fines.length === 0">当前没有未缴纳的罚款。</p>
    <p v-if="message">{{ message }}</p>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  data() {
    return {
      fines: [],
      message: '',
    };
  },
  created() {
    this.fetchFines();
  },
  methods: {
    async fetchFines() {
      try {
        const response = await axios.get('http://127.0.0.1:5000/api/fines');
        this.fines = response.data;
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
          this.fetchFines(); // 重新获取列表以移除已缴纳的罚款
        } catch (error) {
          this.message = error.response?.data?.message || '缴纳罚款失败';
          console.error('缴纳罚款失败:', error);
        }
      }
    }
  }
};
</script>

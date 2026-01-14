<template>
  <div>
    <h2>图书借阅</h2>
    <form @submit.prevent="borrowBook">
      <div>
        <label for="readerId">读者ID:</label>
        <input type="number" id="readerId" v-model.number="borrowData.reader_id" required />
      </div>
      <div>
        <label for="collectionId">馆藏ID:</label>
        <input type="number" id="collectionId" v-model.number="borrowData.collection_id" required />
      </div>
      <button type="submit">确认借阅</button>
    </form>
    <p v-if="borrowMessage">{{ borrowMessage }}</p>

    <hr />

    <h2>图书归还</h2>

    <!-- 搜索 -->
    <form @submit.prevent="searchBorrowedBooks">
      <input type="text" v-model="searchTerm" placeholder="按书名搜索已借出图书" />
      <button type="submit">搜索</button>
    </form>

    <hr />

    <!-- 已借出图书列表 -->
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
        <tr v-for="coll in borrowedBooks" :key="coll.id">
          <td>{{ coll.id }}</td>
          <td>{{ coll.book_title }}</td>
          <td>{{ coll.book_author }}</td>
          <td>{{ coll.publisher_name }}</td>
          <td>{{ coll.status }}</td>
          <td>{{ coll.borrower_name || '-' }}</td>
          <td>{{ coll.borrow_time || '-' }}</td>
          <td>
            <button @click="returnCollection(coll.id)">归还</button>
          </td>
        </tr>
      </tbody>
    </table>
    <p v-if="borrowedBooks.length === 0">当前没有已借出的图书。</p>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  data() {
    return {
      allCollections: [],
      searchTerm: '',
      borrowData: {
        reader_id: null,
        collection_id: null,
      },
      borrowMessage: '',
    };
  },
  computed: {
    borrowedBooks() {
      return this.allCollections.filter(coll => {
        const isBorrowed = coll.status === '已借出';
        const matchesSearch = coll.book_title.toLowerCase().includes(this.searchTerm.toLowerCase());
        return isBorrowed && matchesSearch;
      });
    }
  },
  created() {
    this.fetchCollections();
  },
  methods: {
    async fetchCollections() {
      try {
        const response = await axios.get('http://127.0.0.1:5000/api/collections');
        this.allCollections = response.data;
      } catch (error) {
        console.error('获取馆藏列表失败:', error);
      }
    },
    searchBorrowedBooks() {
      // The computed property will automatically filter the list based on searchTerm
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
        this.fetchCollections(); // 重新获取列表以更新状态
      } catch (error) {
        this.borrowMessage = error.response?.data?.message || '借阅失败';
        console.error('借阅失败:', error);
      }
    },
    async returnCollection(id) {
      if (confirm('确定要归还这本书吗？')) {
        try {
          await axios.post(`http://127.0.0.1:5000/api/collections/${id}/return`);
          this.fetchCollections(); // Re-fetch all collections to update the list
        } catch (error) {
          alert(error.response?.data?.message || '归还失败');
          console.error('归还失败:', error);
        }
      }
    }
  }
};
</script>

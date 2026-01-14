<template>
  <div>
    <h2>出版社信息管理</h2>

    <!-- 搜索功能 -->
    <form @submit.prevent="searchPublishers">
      <input type="text" v-model="searchName" placeholder="按名称搜索" />
      <button type="submit">搜索</button>
    </form>

    <hr />

    <!-- 添加出版社表单 -->
    <form @submit.prevent="addPublisher">
      <h3>添加新出版社</h3>
      <input type="text" v-model="newPublisher.name" placeholder="出版社名称" required />
      <button type="submit">添加出版社</button>
      <p v-if="errorMessage" style="color: red;">{{ errorMessage }}</p>
    </form>

    <hr />

    <!-- 出版社列表 -->
    <table>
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
          <!-- 显示模式 -->
          <template v-if="editId !== publisher.id">
            <td>{{ publisher.name }}</td>
            <td>
              <button @click="toggleEdit(publisher)">修改</button>
              <button @click="deletePublisher(publisher.id)">删除</button>
            </td>
          </template>
          <!-- 编辑模式 -->
          <template v-else>
            <td><input type="text" v-model="editPublisher.name" /></td>
            <td>
              <button @click="savePublisher(publisher.id)">保存</button>
              <button @click="toggleEdit(null)">取消</button>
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
      publishers: [],
      newPublisher: {
        name: ''
      },
      errorMessage: '',
      editId: null,
      editPublisher: {},
      searchName: ''
    };
  },
  created() {
    this.fetchPublishers();
  },
  methods: {
    async fetchPublishers(searchTerm = '') {
      try {
        let url = 'http://127.0.0.1:5000/api/publishers';
        if (searchTerm) {
          url += `?name=${searchTerm}`;
        }
        const response = await axios.get(url);
        this.publishers = response.data;
      } catch (error) {
        console.error('获取出版社列表失败:', error);
      }
    },
    searchPublishers() {
      this.fetchPublishers(this.searchName);
    },
    async addPublisher() {
      this.errorMessage = '';
      try {
        await axios.post('http://127.0.0.1:5000/api/publishers', this.newPublisher);
        this.newPublisher.name = '';
        this.fetchPublishers();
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
        this.fetchPublishers();
      } catch (error) {
        this.errorMessage = error.response?.data?.message || '更新出版社失败';
        console.error('更新出版社失败:', error);
      }
    },
    async deletePublisher(id) {
      if (confirm('确定要删除这个出版社吗？')) {
        try {
          await axios.delete(`http://127.0.0.1:5000/api/publishers/${id}`);
          this.fetchPublishers();
        } catch (error) {
          console.error('删除出版社失败:', error);
          alert('删除出版社失败！');
        }
      }
    }
  }
};
</script>

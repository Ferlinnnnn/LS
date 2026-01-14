<template>
  <div>
    <h2>读者信息管理</h2>

    <!-- 添加读者表单 -->
    <form @submit.prevent="addReader">
      <h3>添加新读者</h3>
      <input type="text" v-model="newReader.name" placeholder="姓名" required />
      <input type="text" v-model="newReader.username" placeholder="用户名" required />
      <input type="password" v-model="newReader.password" placeholder="密码" required />
      <select v-model="newReader.reader_type_id" required>
        <option disabled value="">请选择读者类型</option>
        <option v-for="rt in readerTypes" :key="rt.id" :value="rt.id">
          {{ rt.name }}
        </option>
      </select>
      <button type="submit">添加读者</button>
      <p v-if="addErrorMessage" style="color: red;">{{ addErrorMessage }}</p>
    </form>

    <hr />

    <!-- 读者列表 -->
    <p v-if="editErrorMessage" style="color: red;">{{ editErrorMessage }}</p>
    <table>
      <thead>
        <tr>
          <th>ID</th>
          <th>姓名</th>
          <th>用户名</th>
          <th>读者类型</th>
          <th>已借数量</th>
          <th>操作</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="reader in readers" :key="reader.id">
          <td>{{ reader.id }}</td>
          <!-- 显示模式 -->
          <template v-if="editId !== reader.id">
            <td>{{ reader.name }}</td>
            <td>{{ reader.username }}</td>
            <td>{{ reader.reader_type }}</td>
            <td>{{ reader.borrowed_count }}</td>
            <td>
              <button @click="toggleEdit(reader)">修改</button>
              <button @click="deleteReader(reader.id)">删除</button>
            </td>
          </template>
          <!-- 编辑模式 -->
          <template v-else>
            <td><input type="text" v-model="editReader.name" /></td>
            <td><input type="text" v-model="editReader.username" /></td>
            <td>
              <select v-model="editReader.reader_type_id">
                <option v-for="rt in readerTypes" :key="rt.id" :value="rt.id">
                  {{ rt.name }}
                </option>
              </select>
            </td>
            <td>{{ reader.borrowed_count }}</td>
            <td>
              <button @click="saveReader(reader.id)">保存</button>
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
      readers: [],
      readerTypes: [],
      newReader: {
        name: '',
        username: '',
        password: '',
        reader_type_id: ''
      },
      addErrorMessage: '',
      editErrorMessage: '',
      editId: null,
      editReader: {}
    };
  },
  created() {
    this.fetchReaders();
    this.fetchReaderTypes();
  },
  methods: {
    async fetchReaders() {
      try {
        const response = await axios.get('http://127.0.0.1:5000/api/readers');
        this.readers = response.data;
      } catch (error) {
        console.error('获取读者列表失败:', error);
      }
    },
    async fetchReaderTypes() {
      try {
        const response = await axios.get('http://127.0.0.1:5000/api/readertypes');
        this.readerTypes = response.data;
      } catch (error) {
        console.error('获取读者类型失败:', error);
      }
    },
    async addReader() {
      this.addErrorMessage = '';
      try {
        await axios.post('http://127.0.0.1:5000/api/readers', this.newReader);
        this.newReader = { name: '', username: '', password: '', reader_type_id: '' };
        this.fetchReaders();
      } catch (error) {
        this.addErrorMessage = error.response?.data?.message || '添加读者失败';
        console.error('添加读者失败:', error);
      }
    },
    toggleEdit(reader) {
      if (reader) {
        this.editId = reader.id;
        // 找到原始的reader_type_id
        const originalReaderType = this.readerTypes.find(rt => rt.name === reader.reader_type);
        this.editReader = { 
          ...reader,
          reader_type_id: originalReaderType ? originalReaderType.id : null
        };
        this.editErrorMessage = '';
      } else {
        this.editId = null;
        this.editReader = {};
      }
    },
    async saveReader(id) {
      this.editErrorMessage = '';
      try {
        await axios.put(`http://127.0.0.1:5000/api/readers/${id}`, this.editReader);
        this.toggleEdit(null);
        this.fetchReaders();
      } catch (error) {
        this.editErrorMessage = error.response?.data?.message || '更新读者失败';
        console.error('更新读者失败:', error);
      }
    },
    async deleteReader(id) {
      if (confirm('确定要删除这位读者吗？')) {
        try {
          await axios.delete(`http://127.0.0.1:5000/api/readers/${id}`);
          this.fetchReaders();
        } catch (error) {
          console.error('删除读者失败:', error);
          alert('删除读者失败！');
        }
      }
    }
  }
};
</script>

<style scoped>
table {
  width: 100%;
  border-collapse: collapse;
}
th, td {
  border: 1px solid #ddd;
  padding: 8px;
}
th {
  background-color: #f2f2f2;
}
</style>

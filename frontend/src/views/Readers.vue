<template>
  <div class="readers-container">
    <div class="header-actions">
      <h2 class="page-title">读者信息管理</h2>
      <button @click="openAddModal" class="btn add-btn-icon" title="添加读者">+</button>
    </div>

    <!-- 添加读者浮窗 -->
    <div v-if="showAddModal" class="modal-overlay" @click.self="closeAddModal">
      <div class="modal-content">
        <h3 class="modal-title">添加新读者</h3>
        <form @submit.prevent="addReader" class="add-reader-form">
          <div class="form-group">
            <input type="text" v-model="newReader.name" placeholder="姓名" required class="modal-input" />
          </div>
          <div class="form-group">
            <input type="text" v-model="newReader.username" placeholder="用户名" required class="modal-input" />
          </div>
          <div class="form-group">
            <input type="password" v-model="newReader.password" placeholder="密码" required class="modal-input" />
          </div>
          <div class="form-group">
            <select v-model="newReader.reader_type_id" required class="modal-input">
              <option disabled value="">请选择读者类型</option>
              <option v-for="rt in readerTypes" :key="rt.id" :value="rt.id">
                {{ rt.name }}
              </option>
            </select>
          </div>
          <p v-if="addErrorMessage" class="error-message">{{ addErrorMessage }}</p>
          <div class="modal-actions">
            <button type="submit" class="btn add-btn">确认添加</button>
            <button type="button" @click="closeAddModal" class="btn cancel-btn">取消</button>
          </div>
        </form>
      </div>
    </div>

    <!-- 读者列表 -->
    <div class="card reader-list-card">
      <p v-if="editErrorMessage" class="error-message">{{ editErrorMessage }}</p>
      <table class="reader-table">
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
                <button @click="toggleEdit(reader)" class="btn-small edit-btn">修改</button>
                <button @click="deleteReader(reader.id)" class="btn-small delete-btn">删除</button>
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
                <button @click="saveReader(reader.id)" class="btn-small save-btn">保存</button>
                <button @click="toggleEdit(null)" class="btn-small cancel-btn">取消</button>
              </td>
            </template>
          </tr>
        </tbody>
      </table>
    </div>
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
      showAddModal: false,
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
    openAddModal() {
      this.showAddModal = true;
      this.addErrorMessage = '';
      this.newReader = { name: '', username: '', password: '', reader_type_id: '' };
    },
    closeAddModal() {
      this.showAddModal = false;
      this.addErrorMessage = '';
    },
    async addReader() {
      this.addErrorMessage = '';
      try {
        await axios.post('http://127.0.0.1:5000/api/readers', this.newReader);
        this.closeAddModal();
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
.readers-container {
  padding: 2rem;
  background-color: #f4f7f9;
  min-height: 100vh;
}

.header-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
.page-title {
  font-size: 2rem;
  color: #333;
}

/* Table Styles */
.reader-table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 1rem;
}

.reader-table th,
.reader-table td {
  border: 1px solid #e0e0e0;
  padding: 12px;
  text-align: left;
}

.reader-table th {
  background-color: #f8f9fa;
  font-weight: 600;
  color: #495057;
}

.reader-table tr:hover {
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

.edit-btn {
  background-image: linear-gradient(to right, #f8b500, #fceabb);
  color: #333; /* Dark text for better contrast on yellow */
}

.save-btn {
  background-image: linear-gradient(to right, #11998e, #38ef7d);
}

.add-btn-icon {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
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
  max-width: 500px;
  animation: slideIn 0.3s ease-out;
}

@keyframes slideIn {
  from { transform: translateY(-20px); opacity: 0; }
  to { transform: translateY(0); opacity: 1; }
}

.modal-title {
  margin-top: 0;
  color: #333;
  margin-bottom: 1.5rem;
  text-align: center;
}

.form-group {
  margin-bottom: 1rem;
}

.modal-input {
  width: 100%;
  padding: 0.8rem;
  border: 1px solid #ccc;
  border-radius: 4px;
  box-sizing: border-box;
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 1rem;
  margin-top: 1.5rem;
}

.add-btn {
  background: linear-gradient(45deg, #2ecc71, #27ae60);
  color: white;
  padding: 0.8rem 1.5rem;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.cancel-btn {
  background-color: #95a5a6;
  color: white;
  padding: 0.8rem 1.5rem;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.reader-list-card {
  background: white;
  padding: 1.5rem;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}  margin: 0;
}

.add-btn-icon {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  background: linear-gradient(135deg, #6e8efb, #a777e3);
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
  width: 100%;
  max-width: 500px;
  animation: slideIn 0.3s ease-out;
}

@keyframes slideIn {
  from { transform: translateY(-20px); opacity: 0; }
  to { transform: translateY(0); opacity: 1; }
}

.modal-title {
  margin-top: 0;
  color: #333;
  margin-bottom: 1.5rem;
  text-align: center;
}

.form-group {
  margin-bottom: 1rem;
}

.modal-input {
  width: 100%;
  padding: 0.8rem;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 1rem;
  box-sizing: border-box;
}

.modal-input:focus {
  border-color: #6e8efb;
  outline: none;
  box-shadow: 0 0 0 2px rgba(110, 142, 251, 0.2);
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 1rem;
  margin-top: 2rem;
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

/* Table */
.reader-table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 1rem;
}

.reader-table th,
.reader-table td {
  padding: 1rem;
  text-align: left;
  border-bottom: 1px solid #e0e0e0;
}

.reader-table th {
  background-color: #f8f9fa;
  font-weight: 600;
  color: #34495e;
}

.reader-table tbody tr:hover {
  background-color: #f1f5f8;
}

.error-message {
  color: #e74c3c;
  margin-top: 1rem;
}
</style>

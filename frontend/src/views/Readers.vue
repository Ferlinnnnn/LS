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
      <p v-if="errorMessage" style="color: red;">{{ errorMessage }}</p>
    </form>

    <hr />

    <!-- 读者列表 -->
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
          <td>{{ reader.name }}</td>
          <td>{{ reader.username }}</td>
          <td>{{ reader.reader_type }}</td>
          <td>{{ reader.borrowed_count }}</td>
          <td>
            <button @click="editReader(reader)">修改</button>
            <button @click="deleteReader(reader.id)">删除</button>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</templ
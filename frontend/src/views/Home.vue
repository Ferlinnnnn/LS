<template>
  <div>
    <h1>图书馆管理系统</h1>
    <nav>
      <ul>
        <li><router-link to="/readers">读者信息管理</router-link></li>
        <li><router-link to="/publishers">出版社信息管理</router-link></li>
        <li><router-link to="/books">图书基本信息</router-link></li>
        <li><router-link to="/collections">图书馆藏信息</router-link></li>
        <li><router-link to="/borrow">图书借阅管理</router-link></li>
        <li><router-link to="/return">图书归还管理</router-link></li>
        <li><router-link to="/fines">罚款缴费管理</router-link></li>
      </ul>
    </nav>
  </div>
</template>

<script>
export default {
  name: 'HomeView'
};
</script>

<style scoped>
nav ul {
  list-style-type: none;
  padding: 0;
}
nav li {
  margin: 10px 0;
}
</style>

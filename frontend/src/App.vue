<template>
  <div id="app-container" v-if="!isLoginPage">
    <aside class="sidebar">
      <div class="sidebar-header">
        <h2>图书管理系统</h2>
      </div>
      <nav class="main-nav">
        <RouterLink to="/home">首页</RouterLink>
        <RouterLink to="/readers">读者管理</RouterLink>
        <RouterLink to="/publishers">出版社管理</RouterLink>
        <RouterLink to="/books">图书管理</RouterLink>
        <RouterLink to="/collections">馆藏管理</RouterLink>
        <RouterLink to="/borrow">借阅/归还</RouterLink>
        <RouterLink to="/fines">罚款管理</RouterLink>
        <RouterLink to="/about">关于</RouterLink>
      </nav>
    </aside>
    <main class="main-content">
      <RouterView />
    </main>
  </div>
  <div v-else>
    <RouterView />
  </div>
</template>

<script>
export default {
  computed: {
    isLoginPage() {
      return this.$route.path === '/';
    }
  }
};
</script>

<style>
/* 全局样式 */
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  background-color: #f0f2f5;
}

#app-container {
  display: flex;
  height: 100vh;
}

/* 侧边栏样式 */
.sidebar {
  width: 240px;
  background-color: #2c3e50;
  color: white;
  display: flex;
  flex-direction: column;
}

.sidebar-header {
  padding: 1.5rem;
  text-align: center;
  border-bottom: 1px solid #34495e;
}

.sidebar-header h2 {
  margin: 0;
  font-size: 1.5rem;
}

.main-nav {
  flex-grow: 1;
  display: flex;
  flex-direction: column;
}

.main-nav a {
  padding: 1rem 1.5rem;
  color: #bdc3c7;
  text-decoration: none;
  transition: background-color 0.3s, color 0.3s;
  border-left: 3px solid transparent;
}

.main-nav a:hover {
  background-color: #34495e;
  color: white;
}

.main-nav a.router-link-exact-active {
  background-color: #1abc9c;
  color: white;
  border-left-color: #16a085;
}

/* 主内容区样式 */
.main-content {
  flex-grow: 1;
  padding: 2rem;
  overflow-y: auto;
}
</style>

<template>
  <div id="app-container" v-if="!isLoginPage">
    <aside class="sidebar">
      <div class="sidebar-header">
        <h2>图书管理</h2>
      </div>
      <nav class="main-nav">
        <RouterLink to="/home" class="nav-item">
          <span class="icon">🏠</span> 首页
        </RouterLink>
        <RouterLink to="/readers" class="nav-item">
          <span class="icon">👥</span> 读者管理
        </RouterLink>
        <RouterLink to="/publishers" class="nav-item">
          <span class="icon">🏢</span> 出版社管理
        </RouterLink>
        <RouterLink to="/books" class="nav-item">
          <span class="icon">📚</span> 图书管理
        </RouterLink>
        <RouterLink to="/collections" class="nav-item">
          <span class="icon">🗄️</span> 馆藏管理
        </RouterLink>
        <RouterLink to="/borrow" class="nav-item">
          <span class="icon">📖</span> 借阅/归还
        </RouterLink>
        <RouterLink to="/fines" class="nav-item">
          <span class="icon">💰</span> 罚款管理
        </RouterLink>
        <RouterLink to="/about" class="nav-item">
          <span class="icon">ℹ️</span> 关于
        </RouterLink>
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
/* 全局样式 - iOS 风格 */
:root {
  --ios-system-blue: #007AFF;
  --ios-system-gray6: #F2F2F7;
  --ios-separator: #C6C6C8;
  --ios-text-primary: #000000;
  --ios-text-secondary: #8E8E93;
}

body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "Helvetica Neue", Arial, sans-serif;
  background-color: #fff;
  color: var(--ios-text-primary);
  -webkit-font-smoothing: antialiased;
}

#app-container {
  display: flex;
  height: 100vh;
  background-color: #fff;
}

/* 侧边栏样式 - iPadOS Sidebar 风格 */
.sidebar {
  width: 260px;
  background-color: var(--ios-system-gray6);
  color: var(--ios-text-primary);
  display: flex;
  flex-direction: column;
  border-right: 1px solid rgba(0, 0, 0, 0.1);
  padding: 10px;
  box-sizing: border-box;
}

.sidebar-header {
  padding: 1.5rem 1rem;
  margin-bottom: 0.5rem;
}

.sidebar-header h2 {
  margin: 0;
  font-size: 22px;
  font-weight: 700;
  letter-spacing: -0.5px;
  color: var(--ios-text-primary);
}

.main-nav {
  flex-grow: 1;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.nav-item {
  display: flex;
  align-items: center;
  padding: 10px 12px;
  color: var(--ios-text-primary);
  text-decoration: none;
  border-radius: 10px;
  transition: background-color 0.2s;
  font-size: 15px;
  font-weight: 500;
}

.nav-item .icon {
  margin-right: 10px;
  font-size: 18px;
}

.nav-item:hover {
  background-color: rgba(0, 0, 0, 0.05);
}

.nav-item.router-link-exact-active,
.nav-item.router-link-active:not([href="/home"]) { /* 防止 /home 激活时干扰其他 */
  background-color: rgba(0, 122, 255, 0.15); /* Light Blue bg */
  color: var(--ios-system-blue);
  font-weight: 600;
}

/* 主内容区样式 */
.main-content {
  flex-grow: 1;
  padding: 2rem 3rem;
  overflow-y: auto;
  background-color: #fff;
}

/* 滚动条美化 */
::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}
::-webkit-scrollbar-track {
  background: transparent;
}
::-webkit-scrollbar-thumb {
  background: #D1D1D6;
  border-radius: 4px;
}
::-webkit-scrollbar-thumb:hover {
  background: #AEAEB2;
}
</style>

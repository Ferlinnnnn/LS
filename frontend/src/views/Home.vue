<template>
  <div class="home-container">
    <div class="header-section">
      <h1 class="welcome-title">概览</h1>
      <p class="welcome-subtitle">欢迎使用图书馆管理系统</p>
    </div>

    <div class="dashboard-grid">
      <div class="card" @click="$router.push('/books')">
        <div class="card-icon book-icon">📚</div>
        <div class="card-content">
          <h3>图书管理</h3>
          <p>管理图书的基本信息、ISBN 和作者。</p>
        </div>
      </div>

      <div class="card" @click="$router.push('/borrow')">
        <div class="card-icon borrow-icon">📖</div>
        <div class="card-content">
          <h3>借阅与归还</h3>
          <p>处理图书的借出和归还操作。</p>
        </div>
      </div>

      <div class="card" @click="$router.push('/readers')">
        <div class="card-icon reader-icon">👥</div>
        <div class="card-content">
          <h3>读者管理</h3>
          <p>维护读者账户信息和借阅权限。</p>
        </div>
      </div>

      <div class="card" @click="$router.push('/collections')">
        <div class="card-icon collection-icon">🗄️</div>
        <div class="card-content">
          <h3>馆藏管理</h3>
          <p>查看图书的在馆状态和借阅记录。</p>
        </div>
      </div>

      <div class="card" @click="$router.push('/fines')">
        <div class="card-icon fine-icon">💰</div>
        <div class="card-content">
          <h3>罚款管理</h3>
          <p>查询和处理逾期罚款。</p>
        </div>
      </div>

      <div class="card" @click="$router.push('/publishers')">
        <div class="card-icon publisher-icon">🏢</div>
        <div class="card-content">
          <h3>出版社管理</h3>
          <p>维护合作出版社的信息。</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'HomeView'
};
</script>

<style scoped>
.home-container {
  max-width: 100%;
  margin: 0 auto;
  padding: 0 1rem;
}

.header-section {
  margin-bottom: 2rem;
}

.welcome-title {
  font-size: 34px;
  font-weight: 700;
  color: #000;
  margin-bottom: 0.5rem;
}

.welcome-subtitle {
  color: #8E8E93;
  font-size: 17px;
}

.dashboard-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 20px;
}

.card {
  background: #fff;
  border-radius: 20px;
  padding: 24px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
  transition: transform 0.2s, box-shadow 0.2s;
  cursor: pointer;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  border: 1px solid rgba(0, 0, 0, 0.05);
}

.card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 30px rgba(0, 0, 0, 0.1);
}

.card-icon {
  font-size: 32px;
  margin-bottom: 16px;
  width: 60px;
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 16px;
  background-color: #F2F2F7;
}

.book-icon { background-color: #E8F2FF; color: #007AFF; }
.borrow-icon { background-color: #E6F8F3; color: #34C759; }
.reader-icon { background-color: #FFF4E5; color: #FF9500; }
.collection-icon { background-color: #F2F2F7; color: #5856D6; }
.fine-icon { background-color: #FFEBEE; color: #FF3B30; }
.publisher-icon { background-color: #F2F2F7; color: #8E8E93; }

.card-content h3 {
  margin: 0 0 8px 0;
  font-size: 20px;
  font-weight: 600;
  color: #1C1C1E;
}

.card-content p {
  margin: 0;
  color: #8E8E93;
  font-size: 15px;
  line-height: 1.4;
}
</style>

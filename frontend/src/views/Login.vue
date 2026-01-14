<template>
  <div class="login-container">
    <div class="login-box">
      <h1 class="login-title">图书管理系统</h1>
      <p class="login-subtitle">请登录以继续</p>
      <form @submit.prevent="login">
        <div class="input-group">
          <input type="text" id="username" v-model="username" required placeholder="用户名" class="ios-input" />
        </div>
        <div class="input-group">
          <input type="password" id="password" v-model="password" required placeholder="密码" class="ios-input" />
        </div>
        <button type="submit" class="login-button">登 录</button>
      </form>
      <p v-if="errorMessage" class="error-message">{{ errorMessage }}</p>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  data() {
    return {
      username: '',
      password: '',
      errorMessage: ''
    };
  },
  methods: {
    async login() {
      try {
        const response = await axios.post('http://127.0.0.1:5000/api/login', {
          username: this.username,
          password: this.password
        });
        console.log(response.data);
        // 登录成功后，可以重定向到主页
        this.$router.push('/home');
      } catch (error) {
        this.errorMessage = error.response?.data?.message || '登录失败，请重试';
      }
    }
  }
};
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100vh;
  background-color: #F2F2F7; /* iOS systemGray6 */
  background-image: radial-gradient(circle at 50% 30%, #e0eaff 0%, #F2F2F7 60%);
}

.login-box {
  background: rgba(255, 255, 255, 0.8);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  padding: 3rem;
  border-radius: 24px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.08);
  width: 100%;
  max-width: 440px;
  text-align: center;
  border: 1px solid rgba(255, 255, 255, 0.5);
}

.login-title {
  margin-bottom: 0.5rem;
  color: #000;
  font-weight: 700;
  font-size: 1.8rem;
  letter-spacing: -0.5px;
}

.login-subtitle {
  color: #8E8E93; /* iOS systemGray */
  margin-bottom: 2rem;
  font-size: 0.95rem;
}

.input-group {
  margin-bottom: 1.2rem;
  text-align: left;
}

.ios-input {
  width: 100%;
  padding: 16px;
  border: none;
  background-color: #F2F2F7; /* iOS systemGray6 */
  border-radius: 14px;
  box-sizing: border-box;
  font-size: 17px; /* iOS standard body size */
  color: #000;
  transition: all 0.2s ease;
}

.ios-input:focus {
  outline: none;
  background-color: #fff;
  box-shadow: 0 0 0 2px #007AFF; /* iOS Blue */
}

.ios-input::placeholder {
  color: #AEAEB2; /* iOS systemGray2 */
}

.login-button {
  width: 100%;
  padding: 16px;
  border: none;
  border-radius: 14px;
  background-color: #007AFF; /* iOS Blue */
  color: white;
  font-size: 17px;
  font-weight: 600;
  cursor: pointer;
  transition: transform 0.1s, opacity 0.2s;
  margin-top: 1rem;
}

.login-button:hover {
  opacity: 0.9;
}

.login-button:active {
  transform: scale(0.98);
}

.error-message {
  color: #FF3B30; /* iOS Red */
  margin-top: 1.5rem;
  font-size: 0.9rem;
  background: rgba(255, 59, 48, 0.1);
  padding: 10px;
  border-radius: 10px;
}
</style>

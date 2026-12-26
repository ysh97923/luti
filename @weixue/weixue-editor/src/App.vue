<template>
  <div style="margin: 40px auto; font-family: sans-serif; max-width: 1200px;">
    <h2>我的 Portable Text 编辑器 (Docker 版)</h2>
    <nav style="margin: 20px 0;">
      <router-link to="/" style="margin-right: 20px; text-decoration: none; color: #3b82f6;">QuestionEditor</router-link>
      <router-link to="/render" style="text-decoration: none; color: #3b82f6;">Render Page</router-link>
      <router-link to="/editor" style="margin-left: 20px;  text-decoration: none; color: #3b82f6;">new</router-link>
    </nav>
    <router-view />
  </div>
</template>

<script setup>
// App.vue 现在只负责路由导航和布局
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}
</style>

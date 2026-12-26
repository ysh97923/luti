import { createRouter, createWebHistory } from 'vue-router';
import QuestionEditor from '../views/QuestionEditor.vue';
import TestNewEditor from '../views/TestNewEditor.vue';
import RenderPage from '../views/RenderPage.vue';

const routes = [
  {
    path: '/free-layout-probe',
    name: 'FreeLayoutProbe',
    component: () => import('../WeixueEditor/freeLayout/probe/FreeLayoutProbe.vue')
  },
  {
    path: '/',
    name: 'QuestionEditor',
    component: QuestionEditor
  },
  {
    path: '/editor',
    name: 'NewEditor',
    component: TestNewEditor
  },
  {
    path: '/render',
    name: 'Render',
    component: RenderPage
  }
];

const router = createRouter({
  history: createWebHistory(),
  routes
});

export default router;

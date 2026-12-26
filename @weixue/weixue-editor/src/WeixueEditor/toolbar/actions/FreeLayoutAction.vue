<script setup lang="ts">
import { inject, type ComputedRef } from 'vue';
import type { WeixueToolbarContext } from '../../plugin/types';
import FreeLayoutToolbar from '../../freeLayout/FreeLayoutToolbar.vue';
const toolbar = inject<ComputedRef<WeixueToolbarContext>>('toolbarContext');
</script>
<template>
  <FreeLayoutToolbar v-if="toolbar" :toolbar="toolbar" />
</template>

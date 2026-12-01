<!-- Vue 3 alert: role="alert" only for critical (interrupts screen readers), role="status" otherwise. Glyph + title, never colour alone. -->
<script setup lang="ts">
type Status = 'critical' | 'alert' | 'resolved' | 'info';
defineProps<{ status: Status; title: string; dismissible?: boolean }>();
const emit = defineEmits<{ close: [] }>();
const GLYPH: Record<Status, string> = { critical: '▲', alert: '●', resolved: '✓', info: 'ℹ' };
</script>

<template>
  <div :class="['alert', `alert--${status}`]" :role="status === 'critical' ? 'alert' : 'status'">
    <span aria-hidden="true">{{ GLYPH[status] }}</span>
    <div class="alert__body"><p class="alert__title">{{ title }}</p><slot /></div>
    <button v-if="dismissible" type="button" class="alert__close" aria-label="Dismiss" @click="emit('close')">&times;</button>
  </div>
</template>

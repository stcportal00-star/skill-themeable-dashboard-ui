<!-- Vue 3 (script setup, TypeScript). Status is never colour alone: glyph + text. Needs tokens.css + components.css. -->
<script setup lang="ts">
type Status = 'critical' | 'alert' | 'resolved' | 'info';
const props = defineProps<{ status: Status }>();
const GLYPH: Record<Status, string> = { critical: '▲', alert: '●', resolved: '✓', info: 'ℹ' };
</script>

<template>
  <span :class="['chip', `chip--${props.status}`]">
    <span aria-hidden="true">{{ GLYPH[props.status] }}</span>
    <slot />
  </span>
</template>

<!-- Vue 3 button: one variant union, native <button>, 44 px (token) target, visible focus from components.css. -->
<script setup lang="ts">
withDefaults(defineProps<{ variant?: 'default' | 'primary' | 'critical'; type?: 'button' | 'submit' | 'reset' }>(), { variant: 'default', type: 'button' });
</script>

<template>
  <button :type="type" :class="['btn', variant !== 'default' && `btn--${variant}`]"><slot /></button>
</template>

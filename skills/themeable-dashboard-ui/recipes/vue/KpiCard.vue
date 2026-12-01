<!-- Vue 3 KPI card. A missing value renders MISSING, never blank or zero. Shows data age and source. -->
<script setup lang="ts">
defineProps<{ label: string; value: string | number | null; delta?: string; asOfIso?: string; asOfText?: string; source?: string }>();
</script>

<template>
  <div class="kpi" role="group" :aria-label="label">
    <p class="kpi__label">{{ label }}</p>
    <p class="kpi__value">{{ value === null ? 'MISSING' : value }}</p>
    <p v-if="delta" class="kpi__delta">{{ delta }}</p>
    <p v-if="asOfText || source" class="kpi__meta">
      <template v-if="asOfText">As of <time :datetime="asOfIso">{{ asOfText }}</time></template>
      <template v-if="asOfText && source"> &middot; </template>
      <template v-if="source">Source: {{ source }}</template>
    </p>
  </div>
</template>

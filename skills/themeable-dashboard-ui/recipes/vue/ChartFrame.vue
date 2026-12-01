<!-- Vue 3 wrapper for ANY chart: takeaway sentence, equivalent data table, provenance. Put the chart in the default slot. -->
<script setup lang="ts">
defineProps<{
  title: string; takeaway: string; asOfIso?: string; asOfText?: string; source?: string;
  table?: { caption: string; headers: string[]; rows: (string | number | null)[][] };
}>();
</script>

<template>
  <figure class="chart-frame">
    <figcaption><p class="chart-frame__title">{{ title }}</p><p class="chart-frame__takeaway">{{ takeaway }}</p></figcaption>
    <slot />
    <details v-if="table">
      <summary>Data table</summary>
      <table>
        <caption class="sr-only">{{ table.caption }}</caption>
        <thead><tr><th v-for="h in table.headers" :key="h" scope="col">{{ h }}</th></tr></thead>
        <tbody><tr v-for="(r, i) in table.rows" :key="i"><td v-for="(c, j) in r" :key="j">{{ c === null ? 'MISSING' : c }}</td></tr></tbody>
      </table>
    </details>
    <p class="chart-frame__meta">
      <template v-if="asOfText">As of <time :datetime="asOfIso">{{ asOfText }}</time></template>
      <template v-if="asOfText && source"> &middot; </template>
      <template v-if="source">Source: {{ source }}</template>
    </p>
  </figure>
</template>

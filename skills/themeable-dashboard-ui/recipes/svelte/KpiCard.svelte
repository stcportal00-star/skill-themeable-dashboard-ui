<!-- Svelte KPI card. Missing value renders MISSING; shows data age and source. -->
<script lang="ts">
  export let label: string;
  export let value: string | number | null;
  export let delta: string | undefined = undefined;
  export let asOfIso: string | undefined = undefined;
  export let asOfText: string | undefined = undefined;
  export let source: string | undefined = undefined;
</script>

<div class="kpi" role="group" aria-label={label}>
  <p class="kpi__label">{label}</p>
  <p class="kpi__value">{value === null ? 'MISSING' : value}</p>
  {#if delta}<p class="kpi__delta">{delta}</p>{/if}
  {#if asOfText || source}
    <p class="kpi__meta">
      {#if asOfText}As of <time datetime={asOfIso}>{asOfText}</time>{/if}{#if asOfText && source} &middot; {/if}{#if source}Source: {source}{/if}
    </p>
  {/if}
</div>

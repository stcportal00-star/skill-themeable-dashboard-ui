<!-- Svelte wrapper for ANY chart: takeaway sentence, equivalent data table, provenance. Chart goes in the default slot. -->
<script lang="ts">
  export let title: string;
  export let takeaway: string;
  export let asOfIso: string | undefined = undefined;
  export let asOfText: string | undefined = undefined;
  export let source: string | undefined = undefined;
  export let table: { caption: string; headers: string[]; rows: (string | number | null)[][] } | undefined = undefined;
</script>

<figure class="chart-frame">
  <figcaption><p class="chart-frame__title">{title}</p><p class="chart-frame__takeaway">{takeaway}</p></figcaption>
  <slot />
  {#if table}
    <details>
      <summary>Data table</summary>
      <table>
        <caption class="sr-only">{table.caption}</caption>
        <thead><tr>{#each table.headers as h}<th scope="col">{h}</th>{/each}</tr></thead>
        <tbody>{#each table.rows as r}<tr>{#each r as c}<td>{c === null ? 'MISSING' : c}</td>{/each}</tr>{/each}</tbody>
      </table>
    </details>
  {/if}
  <p class="chart-frame__meta">
    {#if asOfText}As of <time datetime={asOfIso}>{asOfText}</time>{/if}{#if asOfText && source} &middot; {/if}{#if source}Source: {source}{/if}
  </p>
</figure>

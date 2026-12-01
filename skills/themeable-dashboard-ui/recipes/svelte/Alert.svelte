<!-- Svelte alert: role="alert" only for critical; glyph + title so colour is never the only signal. -->
<script lang="ts">
  import { createEventDispatcher } from 'svelte';
  export let status: 'critical' | 'alert' | 'resolved' | 'info';
  export let title: string;
  export let dismissible = false;
  const dispatch = createEventDispatcher();
  const GLYPH = { critical: '▲', alert: '●', resolved: '✓', info: 'ℹ' };
</script>

<div class="alert alert--{status}" role={status === 'critical' ? 'alert' : 'status'}>
  <span aria-hidden="true">{GLYPH[status]}</span>
  <div class="alert__body"><p class="alert__title">{title}</p><slot /></div>
  {#if dismissible}<button type="button" class="alert__close" aria-label="Dismiss" on:click={() => dispatch('close')}>&times;</button>{/if}
</div>

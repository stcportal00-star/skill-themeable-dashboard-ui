<!-- Svelte (classic `export let` props: works in Svelte 3, 4 and legacy mode of 5). Status is never colour alone. Needs tokens.css + components.css. -->
<script lang="ts">
  export let status: 'critical' | 'alert' | 'resolved' | 'info';
  const GLYPH = { critical: '▲', alert: '●', resolved: '✓', info: 'ℹ' };
</script>

<span class="chip chip--{status}"><span aria-hidden="true">{GLYPH[status]}</span><slot /></span>

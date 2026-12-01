<!-- Svelte form field: label bound to the control, hint/error linked by aria-describedby, required stated in words. -->
<script lang="ts">
  export let label: string;
  export let hint: string | undefined = undefined;
  export let error: string | undefined = undefined;
  export let required = false;
  export let type = 'text';
  export let value = '';
  const id = 'f' + Math.random().toString(36).slice(2, 9);
  $: describedby = [hint ? id + '-hint' : '', error ? id + '-err' : ''].filter(Boolean).join(' ') || undefined;
  function onInput(e: Event) { value = (e.currentTarget as HTMLInputElement).value; }
</script>

<div class="field" data-invalid={error ? 'true' : undefined}>
  <label class="field__label" for={id}>{label}{required ? ' (required)' : ''}</label>
  {#if hint}<span class="field__hint" id="{id}-hint">{hint}</span>{/if}
  <input {id} class="field__control" {type} {required} {value} on:input={onInput}
         aria-invalid={error ? 'true' : undefined} aria-describedby={describedby} />
  {#if error}<span class="field__error" id="{id}-err"><span aria-hidden="true">&#9650; </span>{error}</span>{/if}
</div>

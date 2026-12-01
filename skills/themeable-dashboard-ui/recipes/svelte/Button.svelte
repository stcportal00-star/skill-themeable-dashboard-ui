<!-- Svelte button: native element, one variant union, target size and focus ring from the tokens. -->
<script lang="ts">
  export let variant: 'default' | 'primary' | 'critical' = 'default';
  export let type: 'button' | 'submit' | 'reset' = 'button';
</script>

<button {type} class="btn {variant === 'default' ? '' : 'btn--' + variant}" on:click><slot /></button>

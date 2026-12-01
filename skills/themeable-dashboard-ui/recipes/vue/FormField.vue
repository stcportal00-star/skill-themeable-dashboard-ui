<!-- Vue 3 form field: label bound to the control, hint and error linked with aria-describedby, required stated in words. -->
<script setup lang="ts">
import { computed, useId } from 'vue';
const props = defineProps<{ label: string; hint?: string; error?: string; required?: boolean; type?: string; modelValue?: string }>();
const emit = defineEmits<{ 'update:modelValue': [value: string] }>();
const id = useId();
const describedby = computed(() => [props.hint ? `${id}-hint` : '', props.error ? `${id}-err` : ''].filter(Boolean).join(' ') || undefined);
</script>

<template>
  <div class="field" :data-invalid="error ? 'true' : undefined">
    <label class="field__label" :for="id">{{ label }}{{ required ? ' (required)' : '' }}</label>
    <span v-if="hint" class="field__hint" :id="`${id}-hint`">{{ hint }}</span>
    <input
      :id="id" class="field__control" :type="type ?? 'text'" :required="required" :value="modelValue"
      :aria-invalid="error ? 'true' : undefined" :aria-describedby="describedby"
      @input="emit('update:modelValue', ($event.target as HTMLInputElement).value)"
    />
    <span v-if="error" class="field__error" :id="`${id}-err`"><span aria-hidden="true">&#9650; </span>{{ error }}</span>
  </div>
</template>

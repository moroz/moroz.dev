<script lang="ts">
  import { onMount } from "svelte";
  import { createUnicornToggle } from "uwucorn";

  let slot = $state<HTMLSpanElement>();

  onMount(() => {
    if (!slot) return;
    const toggle = createUnicornToggle({
      target: slot,
      storageKey: "unicorn",
    });
    return () => toggle.destroy();
  });
</script>

<span class="contents" bind:this={slot}></span>

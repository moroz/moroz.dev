<script lang="ts">
  import { onMount } from "svelte";
  import GallopingUnicorn from "./home/galloping-unicorn.svelte";
  import { mountTrail } from "@/lib/unicorn-trail";
  let running = $state(false);
  let enabled = $state(true);
  let available = $state(false);
  let companion = $state<HTMLDivElement>();
  let layer = $state<HTMLDivElement>();

  onMount(() => {
    enabled = sessionStorage.getItem("unicorn") !== "off";
    const media = matchMedia(
      "(any-pointer: fine) and (prefers-reduced-motion: no-preference)",
    );
    const update = () => (available = media.matches);
    update();
    media.addEventListener("change", update);
    return () => media.removeEventListener("change", update);
  });

  function toggle() {
    enabled = !enabled;
    sessionStorage.setItem("unicorn", enabled ? "on" : "off");
  }

  $effect(() => {
    if (!available || !enabled || !layer || !companion) return;
    return mountTrail(layer, companion, (value) => (running = value));
  });
</script>

{#if available}
  <button
    type="button"
    aria-pressed={enabled}
    aria-label="Unicorn cursor trail"
    title={enabled ? "Hide unicorn and glitter" : "Show unicorn and glitter"}
    onclick={toggle}
  >
    <svg
      width="23"
      height="23"
      viewBox="0 0 24 24"
      fill={enabled ? "var(--accent)" : "none"}
      stroke="currentColor"
      stroke-width="1.8"
      stroke-linejoin="round"
      stroke-linecap="round"
      aria-hidden="true"
    >
      <path d="M10 3Q11 12 19 13Q11 14 10 23Q9 14 1 13Q9 12 10 3Z" />
      <path d="M19 1v7m-3.5-3.5h7M20 18v4m-2-2h4" />
    </svg>
  </button>
  {#if enabled}
    <div aria-hidden="true" class="trail" bind:this={layer}>
      <div class="companion" bind:this={companion}>
        <GallopingUnicorn {running} />
      </div>
    </div>
  {/if}
{/if}

<style>
  button {
    display: grid;
    place-items: center;
    cursor: pointer;
    width: 44px;
    height: 44px;
  }
  button:hover {
    color: var(--color-primary);
  }
  .trail {
    position: fixed;
    inset: 0;
    pointer-events: none;
    overflow: hidden;
    z-index: 30;
  }
  .companion {
    position: absolute;
    top: 0;
    left: 0;
    width: 58px;
    height: 48px;
    z-index: 1;
    opacity: 0;
    filter: drop-shadow(0 1px 1px #0003);
  }
</style>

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
    try {
      enabled = sessionStorage.getItem("unicorn") !== "off";
    } catch {
      enabled = true;
    }
    const media = matchMedia(
      "(hover: hover) and (pointer: fine) and (min-width: 50rem) and (prefers-reduced-motion: no-preference)",
    );
    const update = () => (available = media.matches);
    update();
    media.addEventListener("change", update);
    return () => media.removeEventListener("change", update);
  });

  function toggle() {
    enabled = !enabled;
    try {
      sessionStorage.setItem("unicorn", enabled ? "on" : "off");
    } catch {}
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
      width="28"
      height="28"
      viewBox="0 0 84 84"
      aria-hidden="true"
    >
      {#if !enabled}
        <!-- European prohibition sign background disc -->
        <circle cx="42" cy="42" r="37" fill="#fffdf8" />
      {/if}
      <!-- Actual unicorn artwork from public/icons/unicorn.svg -->
      <g
        transform={enabled ? "translate(0 7)" : "translate(9 14) scale(0.78)"}
        opacity={enabled ? 1 : 0.85}
        fill="#fffdf8"
        stroke="#291d33"
        stroke-width="2.8"
        stroke-linecap="round"
        stroke-linejoin="round"
      >
        <path fill="#f986c1" d="M31 35C15 15 11 42 2 32Q4 44 14 43L9 48Q26 52 31 35Z" />
        <path fill="#9d87ff" d="M28 34Q22 32 14 43L9 48Q26 52 28 34Z" />
        <path fill="#76dcff" d="M25 35Q20 43 15 44Q18 49 31 40Z" />
        <path fill="#ff86b4" d="M60 17Q47 5 41 16Q37 22 31 20Q31 26 35 27Q28 31 26 27Q29 43 51 35Z" />
        <path fill="#a38aff" d="M49 18Q44 30 35 27Q29 31 26 27Q29 43 51 35Z" />
        <path fill="#74ddfa" d="M46 26Q42 35 33 33L42 42L55 30Z" />
        <path fill="#ffcd41" d="M56 19L77 2L66 25Z" />
        <path fill="#ded6f7" d="M27 47L26 63Q29 69 34 64L40 50M46 45L61 51Q68 52 68 45L56 38Z" />
        <path d="M42 33Q26 27 23 43L12 54Q8 62 17 62L32 52Q40 57 51 49L65 62Q72 64 72 56L57 39L61 34Q70 41 77 35Q85 27 68 20Q64 12 54 15L46 8Q43 14 46 21Z" />
        <path fill="#ffacd0" d="M76 25Q68 29 71 37Q83 36 79 28Z" />
        <circle cx="61" cy="24" r="3.4" fill="#291d33" stroke="none" />
        <circle cx="62" cy="23" r="1.1" fill="white" stroke="none" />
        <ellipse cx="57" cy="29" rx="3.8" ry="2" fill="#ffa8ba" stroke="none" />
      </g>
      {#if !enabled}
        <!-- European road-sign red prohibition ring + 45° slash -->
        <circle cx="42" cy="42" r="36" fill="none" stroke="#dc2626" stroke-width="7.5" />
        <line x1="16.5" y1="16.5" x2="67.5" y2="67.5" stroke="#dc2626" stroke-width="7.5" stroke-linecap="butt" />
      {/if}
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

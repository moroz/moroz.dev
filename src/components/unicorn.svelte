<script lang="ts">
  import { onMount } from "svelte";
  const colors = ["#ff589b", "#ffb411", "#8976ff", "#14c6ea", "#ff622e"];
  let enabled = $state(true);
  let available = $state(false);
  let companion: HTMLImageElement;
  let glitter: HTMLDivElement;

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
    if (!available || !enabled) return;
    let x = 0,
      y = 0,
      targetX = 0,
      targetY = 0;
    let frame = 0,
      previous = 0,
      lastSparkle = 0,
      slot = 0;
    let hideTimer: number;

    function sparkle() {
      const star = glitter.children[slot] as HTMLElement;
      slot = (slot + 1) % glitter.childElementCount;
      star.style.translate = `${x - 6}px ${y - 6}px`;
      star.animate(
        [
          { transform: "translate(0,0) scale(1)", opacity: 1 },
          {
            transform: `translate(${Math.random() * 48 - 24}px,${40 + Math.random() * 40}px) rotate(130deg) scale(0)`,
            opacity: 0,
          },
        ],
        650,
      );
    }

    function follow(now: number) {
      const step = 1 - Math.exp(-(now - previous) / 62);
      previous = now;
      x += (targetX - x) * step;
      y += (targetY - y) * step;
      companion.style.translate = `${x - 29}px ${y - 24}px`;
      if (now - lastSparkle > 32) {
        sparkle();
        lastSparkle = now;
      }
      frame =
        Math.hypot(targetX - x, targetY - y) > 1
          ? requestAnimationFrame(follow)
          : 0;
    }

    function hide() {
      cancelAnimationFrame(frame);
      frame = 0;
      companion.style.opacity = "0";
    }

    function move(event: PointerEvent) {
      if (event.pointerType === "touch") return;
      targetX = event.clientX + (event.clientX > 80 ? -43 : 43);
      targetY = event.clientY + (event.clientY < innerHeight - 70 ? 34 : -36);
      if (companion.style.opacity !== "1") {
        x = targetX;
        y = targetY;
        companion.style.opacity = "1";
      }
      if (!frame) {
        previous = performance.now();
        frame = requestAnimationFrame(follow);
      }
      clearTimeout(hideTimer);
      hideTimer = window.setTimeout(hide, 950);
    }

    window.addEventListener("pointermove", move);
    document.documentElement.addEventListener("pointerleave", hide);
    return () => {
      clearTimeout(hideTimer);
      cancelAnimationFrame(frame);
      window.removeEventListener("pointermove", move);
      document.documentElement.removeEventListener("pointerleave", hide);
    };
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
    <div aria-hidden="true" class="trail">
      <div bind:this={glitter}>
        {#each Array(20) as _, i}
          <i style:background={colors[i % colors.length]}></i>
        {/each}
      </div>
      <img
        bind:this={companion}
        src="/icons/unicorn.svg"
        alt=""
        width="58"
        height="48"
      />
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
  img,
  i {
    position: absolute;
    left: 0;
    top: 0;
    opacity: 0;
  }
  img {
    transition: opacity 160ms;
    filter: drop-shadow(0 1px 1px #0003);
  }
  i {
    width: 13px;
    height: 13px;
    clip-path: polygon(
      50% 0,
      65% 35%,
      100% 50%,
      65% 65%,
      50% 100%,
      35% 65%,
      0 50%,
      35% 35%
    );
  }
  i:nth-child(even) {
    width: 8px;
    height: 8px;
  }
</style>

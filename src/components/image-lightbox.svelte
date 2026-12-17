<script lang="ts">
  import { onMount } from "svelte";

  interface LightboxItem {
    src: string;
    alt: string;
    caption: string;
    el: HTMLImageElement;
  }

  let dialogEl = $state<HTMLDialogElement | null>(null);
  let items = $state<LightboxItem[]>([]);
  let activeIndex = $state(-1);
  let zoomed = $state(false);
  let triggerEl: HTMLElement | null = null;

  const active = $derived(
    activeIndex >= 0 && activeIndex < items.length ? items[activeIndex] : null,
  );

  function highestResSrc(img: HTMLImageElement): string {
    const srcset = img.getAttribute("srcset");
    if (srcset) {
      let bestUrl = "";
      let bestWidth = -1;
      for (const part of srcset.split(",")) {
        const tokens = part.trim().split(/\s+/);
        const url = tokens[0];
        const desc = tokens[1] ?? "";
        const w = desc.endsWith("w") ? parseInt(desc, 10) : 0;
        if (url && w >= bestWidth) {
          bestWidth = w;
          bestUrl = url;
        }
      }
      if (bestUrl) return bestUrl;
    }
    return img.currentSrc || img.src;
  }

  function captionFor(img: HTMLImageElement): string {
    const fig = img.closest("figure");
    const cap = fig?.querySelector("figcaption")?.textContent?.trim();
    if (cap) return cap;
    return img.alt?.trim() || "";
  }

  function isVisibleImg(img: HTMLImageElement): boolean {
    if (img.dataset.noZoom !== undefined) return false;
    // Skip images wrapped in links (e.g. portfolio index cards) unless inside an explicit lightbox scope.
    if (img.closest("a") && !img.closest("[data-lightbox-scope]")) return false;
    const style = window.getComputedStyle(img);
    if (style.display === "none" || style.visibility === "hidden") return false;
    const rect = img.getBoundingClientRect();
    return rect.width >= 48 && rect.height >= 48;
  }

  function collectImages(): LightboxItem[] {
    const nodes = document.querySelectorAll<HTMLImageElement>(
      "[data-lightbox-scope] img, .content img",
    );
    const seen = new Set<HTMLImageElement>();
    const list: LightboxItem[] = [];
    for (const img of nodes) {
      if (seen.has(img)) continue;
      seen.add(img);
      if (!isVisibleImg(img)) continue;
      list.push({
        src: highestResSrc(img),
        alt: img.alt || "",
        caption: captionFor(img),
        el: img,
      });
    }
    return list;
  }

  function decorateImages() {
    const nodes = document.querySelectorAll<HTMLImageElement>(
      "[data-lightbox-scope] img, .content img",
    );
    for (const img of nodes) {
      if (img.dataset.noZoom !== undefined) continue;
      if (img.closest("a") && !img.closest("[data-lightbox-scope]")) continue;
      img.dataset.zoomable = "";
      if (!img.hasAttribute("tabindex")) {
        img.setAttribute("tabindex", "0");
      }
      if (!img.hasAttribute("role")) {
        img.setAttribute("role", "button");
      }
      if (!img.hasAttribute("aria-haspopup")) {
        img.setAttribute("aria-haspopup", "dialog");
      }
    }
  }

  function openForImage(img: HTMLImageElement) {
    const collected = collectImages();
    const idx = collected.findIndex((item) => item.el === img);
    if (idx < 0) return;
    items = collected;
    activeIndex = idx;
    zoomed = false;
    triggerEl = img;
    if (dialogEl && !dialogEl.open) {
      dialogEl.showModal();
    }
  }

  function closeLightbox() {
    if (dialogEl?.open) {
      dialogEl.close();
    }
    activeIndex = -1;
    zoomed = false;
    triggerEl?.focus({ preventScroll: true });
    triggerEl = null;
  }

  function step(delta: number) {
    if (items.length <= 1) return;
    activeIndex = (activeIndex + delta + items.length) % items.length;
    zoomed = false;
  }

  function handleDialogClick(e: MouseEvent) {
    if (e.target === dialogEl) {
      closeLightbox();
    }
  }

  function handleDialogKeydown(e: KeyboardEvent) {
    if (e.key === "ArrowRight") {
      e.preventDefault();
      step(1);
    } else if (e.key === "ArrowLeft") {
      e.preventDefault();
      step(-1);
    } else if (e.key === " " || e.key === "+" || e.key === "=") {
      if (
        document.activeElement?.tagName !== "BUTTON" ||
        e.key === "+" ||
        e.key === "="
      ) {
        e.preventDefault();
        zoomed = !zoomed;
      }
    }
  }

  onMount(() => {
    decorateImages();

    const onClick = (e: MouseEvent) => {
      const target = e.target;
      if (!(target instanceof HTMLImageElement)) return;
      if (target.dataset.zoomable === undefined) return;
      e.preventDefault();
      e.stopPropagation();
      openForImage(target);
    };

    const onKeydown = (e: KeyboardEvent) => {
      if (e.key !== "Enter" && e.key !== " ") return;
      const target = e.target;
      if (!(target instanceof HTMLImageElement)) return;
      if (target.dataset.zoomable === undefined) return;
      e.preventDefault();
      openForImage(target);
    };

    const onPageLoad = () => {
      decorateImages();
    };

    const onBeforeSwap = () => {
      if (dialogEl?.open) dialogEl.close();
      activeIndex = -1;
      zoomed = false;
    };

    document.addEventListener("click", onClick);
    document.addEventListener("keydown", onKeydown);
    document.addEventListener("astro:page-load", onPageLoad);
    document.addEventListener("astro:before-swap", onBeforeSwap);

    return () => {
      document.removeEventListener("click", onClick);
      document.removeEventListener("keydown", onKeydown);
      document.removeEventListener("astro:page-load", onPageLoad);
      document.removeEventListener("astro:before-swap", onBeforeSwap);
    };
  });
</script>

<dialog
  bind:this={dialogEl}
  aria-label={active ? `Zoomed image: ${active.alt || active.caption}` : "Image lightbox"}
  onclick={handleDialogClick}
  onkeydown={handleDialogKeydown}
  onclose={() => {
    activeIndex = -1;
    zoomed = false;
  }}
  class="lightbox-dialog fixed inset-0 m-0 h-dvh max-h-none w-screen max-w-none bg-transparent p-0 text-white"
>
  {#if active}
    <div
      class="flex h-full w-full flex-col"
      onclick={(e) => {
        if (e.target === e.currentTarget) closeLightbox();
      }}
      role="presentation"
    >
      <!-- Top bar -->
      <div class="flex shrink-0 items-center justify-between gap-4 px-4 py-3 desktop:px-6">
        <div class="flex items-center gap-3 text-xs tabular-nums text-white/70">
          {#if items.length > 1}
            <span class="tabular-nums">{activeIndex + 1} / {items.length}</span>
          {/if}
          <span class="hidden desktop:inline">Click image to {zoomed ? "fit" : "zoom 1:1"}</span>
        </div>

        <div class="flex items-center gap-2">
          <button
            type="button"
            onclick={() => (zoomed = !zoomed)}
            class="inline-flex h-9 items-center gap-1.5 rounded-full border border-white/15 bg-white/10 px-3.5 text-xs font-medium text-white backdrop-blur transition hover:bg-white/20"
            aria-pressed={zoomed}
          >
            {zoomed ? "Fit screen" : "Zoom 1:1"}
          </button>
          <button
            type="button"
            onclick={closeLightbox}
            aria-label="Close lightbox"
            class="inline-flex h-9 w-9 items-center justify-center rounded-full border border-white/15 bg-white/10 text-white backdrop-blur transition hover:bg-white/20"
          >
            <svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" class="h-4 w-4" aria-hidden="true">
              <path stroke-linecap="round" d="M5 5l10 10M15 5L5 15" />
            </svg>
          </button>
        </div>
      </div>

      <!-- Stage -->
      <div
        class={[
          "relative flex min-h-0 flex-1",
          zoomed ? "items-start justify-start overflow-auto p-4" : "items-center justify-center overflow-hidden px-4 py-2 desktop:px-16",
        ]}
        onclick={(e) => {
          if (e.target === e.currentTarget) closeLightbox();
        }}
        role="presentation"
      >
        {#if items.length > 1 && !zoomed}
          <button
            type="button"
            onclick={() => step(-1)}
            aria-label="Previous screenshot"
            class="absolute left-3 z-10 inline-flex h-11 w-11 items-center justify-center rounded-full border border-white/15 bg-black/55 text-white backdrop-blur transition hover:bg-black/80 desktop:left-5"
          >
            <svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2" class="h-5 w-5" aria-hidden="true">
              <path stroke-linecap="round" stroke-linejoin="round" d="M12.5 4.5L7 10l5.5 5.5" />
            </svg>
          </button>
        {/if}

        <button
          type="button"
          onclick={() => (zoomed = !zoomed)}
          aria-label={zoomed ? "Fit screenshot to viewport" : "Zoom screenshot to actual size"}
          class={[
            "block border-0 bg-transparent p-0 focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-white",
            zoomed ? "m-auto cursor-zoom-out" : "max-h-full max-w-full cursor-zoom-in",
          ]}
        >
          <img
            src={active.src}
            alt={active.alt}
            class={[
              "rounded-lg shadow-2xl ring-1 ring-white/15 select-none",
              zoomed ? "h-auto w-auto max-w-none" : "max-h-[calc(100dvh-9rem)] max-w-full object-contain",
            ]}
          />
        </button>

        {#if items.length > 1 && !zoomed}
          <button
            type="button"
            onclick={() => step(1)}
            aria-label="Next screenshot"
            class="absolute right-3 z-10 inline-flex h-11 w-11 items-center justify-center rounded-full border border-white/15 bg-black/55 text-white backdrop-blur transition hover:bg-black/80 desktop:right-5"
          >
            <svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2" class="h-5 w-5" aria-hidden="true">
              <path stroke-linecap="round" stroke-linejoin="round" d="M7.5 4.5L13 10l-5.5 5.5" />
            </svg>
          </button>
        {/if}
      </div>

      <!-- Caption bar -->
      {#if active.caption}
        <div class="shrink-0 px-6 pt-2 pb-5 text-center">
          <p class="mx-auto max-w-3xl text-sm leading-relaxed text-white/85">
            {active.caption}
          </p>
        </div>
      {/if}
    </div>
  {/if}
</dialog>

<style>
  .lightbox-dialog::backdrop {
    background: rgba(6, 7, 10, 0.88);
    backdrop-filter: blur(8px);
  }
</style>

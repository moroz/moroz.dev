<script lang="ts">
  import type { ResolvedBanner, ResolvedScreen } from "@/lib/banner";

  interface Props {
    banner: ResolvedBanner;
    variant?: "split" | "compact" | "hero";
    eager?: boolean;
  }

  let { banner, variant = "split", eager = false }: Props = $props();
</script>

{#snippet screenImage(screen: ResolvedScreen, sizes: string, extraClass = "")}
  <img
    src={screen.light.src}
    srcset={screen.light.srcSet}
    {sizes}
    width={screen.light.width}
    height={screen.light.height}
    alt={screen.alt}
    loading={eager ? "eager" : "lazy"}
    decoding="async"
    class={[
      "h-auto w-full select-none",
      extraClass,
      screen.dark ? "block dark:hidden" : "block",
    ]}
  />
  {#if screen.dark}
    <img
      src={screen.dark.src}
      srcset={screen.dark.srcSet}
      {sizes}
      width={screen.dark.width}
      height={screen.dark.height}
      alt={screen.alt}
      loading={eager ? "eager" : "lazy"}
      decoding="async"
      class={["hidden h-auto w-full select-none dark:block", extraClass]}
    />
  {/if}
{/snippet}

{#snippet phoneFrame(screen: ResolvedScreen, sizes: string, webSafeTop = false)}
  <!-- Pixel 10a proportions: 73.0×153.9mm body, 65.0×145.9mm display → uniform 5.5cqw bezel,
       15.8cqw outer / 10.3cqw concentric inner radii, top-center punch-hole camera -->
  <div class="pixel-wrap relative">
    <!-- Pixel right-edge hardware buttons: Power above Volume rocker -->
    <span class="pixel-btn pixel-btn-power" aria-hidden="true"></span>
    <span class="pixel-btn pixel-btn-vol" aria-hidden="true"></span>

    <div class="pixel-shell">
      <div class={["pixel-screen", webSafeTop && "pixel-screen-web"]}>
        {@render screenImage(screen, sizes)}
        <!-- Top-center punch-hole front camera cutout -->
        <span class="pixel-camera" aria-hidden="true"></span>
      </div>
    </div>
  </div>
{/snippet}

{#snippet browserFrame(screen: ResolvedScreen, domain: string, sizes: string)}
  <!-- Linux Mint Cinnamon (Mint-Y / Mint-Y-Dark) window chrome with left-aligned controls -->
  <div
    class="overflow-hidden rounded-t-[7px] rounded-b-[4px] border border-black/20 bg-[#f0f0f0] shadow-[0_24px_50px_-14px_rgba(3,5,12,0.42),0_8px_18px_-6px_rgba(3,5,12,0.24)] dark:border-[#181818] dark:bg-[#2f2f2f]"
  >
    <div
      class="relative flex h-7 items-center border-b border-black/15 bg-gradient-to-b from-[#e8e8e8] to-[#dcdcdc] px-2.5 desktop:h-8 dark:border-[#1b1b1b] dark:from-[#3a3a3a] dark:to-[#2f2f2f]"
      aria-hidden="true"
    >
      <div class="flex w-16 items-center gap-1.5">
        <span
          class="flex h-4 w-4 items-center justify-center rounded-full bg-[#35A854] text-white"
        >
          <svg width="8" height="8" viewBox="0 0 10 10"
            ><path
              d="M2.2 2.2 L7.8 7.8 M7.8 2.2 L2.2 7.8"
              stroke="currentColor"
              stroke-width="1.6"
              stroke-linecap="round"
            /></svg
          >
        </span>
        <span
          class="flex h-4 w-4 items-center justify-center text-[#4a4a4a] dark:text-[#dadada]"
        >
          <svg width="8" height="8" viewBox="0 0 10 10"
            ><rect x="1.5" y="6.5" width="7" height="1.5" fill="currentColor" /></svg
          >
        </span>
        <span
          class="flex h-4 w-4 items-center justify-center text-[#4a4a4a] dark:text-[#dadada]"
        >
          <svg width="8" height="8" viewBox="0 0 10 10"
            ><rect
              x="2"
              y="2"
              width="6"
              height="6"
              fill="none"
              stroke="currentColor"
              stroke-width="1.5"
            /></svg
          >
        </span>
      </div>
      <span
        class="mx-auto rounded-[4px] border border-black/10 bg-white/85 px-2.5 py-0.5 font-mono text-[10px] leading-none text-slate-700 desktop:text-[11px] dark:border-white/10 dark:bg-[#1e1e1e] dark:text-slate-200"
      >
        {domain}
      </span>
      <div class="w-16"></div>
    </div>
    {@render screenImage(screen, sizes)}
  </div>
{/snippet}

{#snippet paperFrame(screen: ResolvedScreen, sizes: string)}
  <div
    class="overflow-hidden rounded-sm border border-black/15 bg-white shadow-[0_24px_48px_-14px_rgba(3,5,12,0.48),0_8px_18px_-6px_rgba(3,5,12,0.28)] dark:border-white/15"
  >
    {@render screenImage(screen, sizes)}
  </div>
{/snippet}

{#if banner.kind === "mobile-pair"}
  {#if variant === "hero"}
    <div
      class="flex items-end justify-center gap-5 px-5 pt-8 pb-8 desktop:gap-10 desktop:px-12 desktop:pt-12 desktop:pb-12"
    >
      <div
        class="w-[46%] max-w-[19rem] transition-transform duration-500 ease-out group-hover:-translate-y-1.5"
      >
        {@render phoneFrame(banner.primary, "(min-width: 50rem) 19rem, 44vw")}
      </div>
      <div
        class="w-[42%] max-w-[17rem] translate-y-3 transition-transform duration-500 ease-out group-hover:-translate-y-0.5"
      >
        {@render phoneFrame(banner.secondary, "(min-width: 50rem) 17rem, 40vw")}
      </div>
    </div>
  {:else if variant === "compact"}
    <div
      class="flex h-64 items-start justify-center gap-3.5 overflow-hidden px-5 pt-5 desktop:h-72 desktop:gap-4 desktop:px-6 desktop:pt-6"
    >
      <div
        class="w-[46%] max-w-[11.5rem] transition-transform duration-500 ease-out group-hover:-translate-y-1.5"
      >
        {@render phoneFrame(banner.primary, "(min-width: 50rem) 12rem, 44vw")}
      </div>
      <div
        class="w-[42%] max-w-[10.5rem] translate-y-6 transition-transform duration-500 ease-out group-hover:translate-y-5"
      >
        {@render phoneFrame(banner.secondary, "(min-width: 50rem) 11rem, 40vw")}
      </div>
    </div>
  {:else}
    <!-- Full-width split card right stage -->
    <div
      class="flex h-72 items-start justify-center gap-4 overflow-hidden px-5 pt-6 desktop:h-full desktop:min-h-[26rem] desktop:items-start desktop:gap-5 desktop:px-7 desktop:pt-8"
    >
      <div
        class="w-[47%] max-w-[15rem] transition-transform duration-500 ease-out group-hover:-translate-y-2"
      >
        {@render phoneFrame(banner.primary, "(min-width: 50rem) 16rem, 45vw")}
      </div>
      <div
        class="w-[43%] max-w-[13.75rem] translate-y-8 transition-transform duration-500 ease-out group-hover:translate-y-6"
      >
        {@render phoneFrame(banner.secondary, "(min-width: 50rem) 14rem, 41vw")}
      </div>
    </div>
  {/if}
{:else if banner.kind === "web-terminal"}
  {#if variant === "hero"}
    <div class="flex flex-col px-5 py-7 desktop:px-12 desktop:py-12">
      <div
        class="w-[92%] max-w-4xl transition-transform duration-500 ease-out group-hover:-translate-y-1"
      >
        {@render browserFrame(
          banner.dashboard,
          banner.domain,
          "(min-width: 65rem) 56rem, 90vw",
        )}
      </div>
      <div
        class="-mt-4 w-[84%] max-w-3xl self-end overflow-hidden rounded-t-[7px] rounded-b-[4px] ring-1 ring-black/45 shadow-[0_24px_48px_-12px_rgba(3,5,12,0.62)] transition-transform duration-500 ease-out group-hover:-translate-y-2 desktop:-mt-8 dark:ring-white/12"
      >
        {@render screenImage(banner.terminal, "(min-width: 65rem) 48rem, 84vw")}
      </div>
    </div>
  {:else if variant === "compact"}
    <div
      class="flex h-64 flex-col justify-center overflow-hidden px-4 py-5 desktop:h-72 desktop:px-5"
    >
      <div
        class="w-[94%] transition-transform duration-500 ease-out group-hover:-translate-y-1"
      >
        {@render browserFrame(
          banner.dashboard,
          banner.domain,
          "(min-width: 50rem) 32rem, 90vw",
        )}
      </div>
      <div
        class="-mt-3 w-[86%] self-end overflow-hidden rounded-t-[7px] rounded-b-[4px] ring-1 ring-black/45 shadow-[0_18px_36px_-10px_rgba(3,5,12,0.6)] transition-transform duration-500 ease-out group-hover:-translate-y-1.5 dark:ring-white/12"
      >
        {@render screenImage(banner.terminal, "(min-width: 50rem) 28rem, 84vw")}
      </div>
    </div>
  {:else}
    <div
      class="flex h-full flex-col justify-center px-5 py-6 desktop:px-7 desktop:py-8"
    >
      <div
        class="w-[94%] transition-transform duration-500 ease-out group-hover:-translate-y-1"
      >
        {@render browserFrame(
          banner.dashboard,
          banner.domain,
          "(min-width: 65rem) 36rem, 90vw",
        )}
      </div>
      <div
        class="-mt-3 w-[88%] self-end overflow-hidden rounded-t-[7px] rounded-b-[4px] ring-1 ring-black/45 shadow-[0_24px_48px_-12px_rgba(3,5,12,0.62)] transition-transform duration-500 ease-out group-hover:-translate-y-2 desktop:-mt-5 dark:ring-white/12"
      >
        {@render screenImage(banner.terminal, "(min-width: 65rem) 32rem, 84vw")}
      </div>
    </div>
  {/if}
{:else if banner.kind === "web-responsive"}
  {@const isWebMobile = !banner.mobile.dark}
  {#if variant === "hero"}
    <div
      class="flex items-center justify-center gap-4 px-5 py-7 desktop:gap-8 desktop:px-10 desktop:py-10"
    >
      <div
        class="w-[74%] transition-transform duration-500 ease-out group-hover:-translate-y-1"
      >
        {@render browserFrame(
          banner.desktop,
          banner.domain,
          "(min-width: 65rem) 48rem, 74vw",
        )}
      </div>
      <div
        class="w-[22%] translate-y-2 transition-transform duration-500 ease-out group-hover:-translate-y-1"
      >
        {@render phoneFrame(
          banner.mobile,
          "(min-width: 65rem) 14rem, 24vw",
          isWebMobile,
        )}
      </div>
    </div>
  {:else if variant === "compact"}
    <div
      class="flex h-64 items-center justify-center gap-3 overflow-hidden px-4 py-5 desktop:h-72 desktop:px-5"
    >
      <div
        class="w-[75%] transition-transform duration-500 ease-out group-hover:-translate-y-1"
      >
        {@render browserFrame(
          banner.desktop,
          banner.domain,
          "(min-width: 50rem) 24rem, 74vw",
        )}
      </div>
      <div
        class="w-[22%] translate-y-2 transition-transform duration-500 ease-out group-hover:-translate-y-0.5"
      >
        {@render phoneFrame(
          banner.mobile,
          "(min-width: 50rem) 8rem, 22vw",
          isWebMobile,
        )}
      </div>
    </div>
  {:else}
    <div
      class="flex h-full items-center justify-center px-5 py-6 desktop:px-7 desktop:py-8"
    >
      <div
        class="w-[82%] transition-transform duration-500 ease-out group-hover:-translate-y-1"
      >
        {@render browserFrame(
          banner.desktop,
          banner.domain,
          "(min-width: 65rem) 32rem, 80vw",
        )}
      </div>
      <div
        class="-ml-[8%] w-[24%] translate-y-5 transition-transform duration-500 ease-out group-hover:translate-y-3"
      >
        {@render phoneFrame(
          banner.mobile,
          "(min-width: 65rem) 10rem, 24vw",
          isWebMobile,
        )}
      </div>
    </div>
  {/if}
{:else if banner.kind === "web-document"}
  {#if variant === "hero"}
    <div
      class="flex items-center justify-center gap-4 px-5 py-7 desktop:gap-8 desktop:px-10 desktop:py-10"
    >
      <div
        class="w-[70%] transition-transform duration-500 ease-out group-hover:-translate-y-1"
      >
        {@render browserFrame(
          banner.desktop,
          banner.domain,
          "(min-width: 65rem) 46rem, 70vw",
        )}
      </div>
      <div
        class="w-[27%] translate-y-2 transition-transform duration-500 ease-out group-hover:-translate-y-1"
      >
        {@render paperFrame(banner.document, "(min-width: 65rem) 18rem, 27vw")}
      </div>
    </div>
  {:else if variant === "compact"}
    <div
      class="flex h-64 items-center justify-center gap-3 overflow-hidden px-4 py-5 desktop:h-72 desktop:px-5"
    >
      <div
        class="w-[72%] transition-transform duration-500 ease-out group-hover:-translate-y-1"
      >
        {@render browserFrame(
          banner.desktop,
          banner.domain,
          "(min-width: 50rem) 24rem, 72vw",
        )}
      </div>
      <div
        class="w-[26%] translate-y-2 transition-transform duration-500 ease-out group-hover:-translate-y-0.5"
      >
        {@render paperFrame(banner.document, "(min-width: 50rem) 10rem, 26vw")}
      </div>
    </div>
  {:else}
    <div
      class="flex h-full items-center justify-center px-5 py-6 desktop:px-7 desktop:py-8"
    >
      <div
        class="w-[80%] transition-transform duration-500 ease-out group-hover:-translate-y-1"
      >
        {@render browserFrame(
          banner.desktop,
          banner.domain,
          "(min-width: 65rem) 32rem, 80vw",
        )}
      </div>
      <div
        class="-ml-[11%] w-[30%] translate-y-5 transition-transform duration-500 ease-out group-hover:translate-y-3"
      >
        {@render paperFrame(banner.document, "(min-width: 65rem) 12rem, 30vw")}
      </div>
    </div>
  {/if}
{/if}

<style>
  .pixel-wrap {
    container-type: inline-size;
  }

  .pixel-shell {
    position: relative;
    border-radius: 13.2cqw;
    padding: 3.4cqw;
    background: linear-gradient(180deg, #1b1e25 0%, #0b0d11 50%, #14171d 100%);
    box-shadow:
      inset 0 0 0 1px rgba(255, 255, 255, 0.16),
      0 0 0 1px rgba(0, 0, 0, 0.45),
      0 24px 48px -14px rgba(3, 5, 12, 0.56),
      0 8px 18px -6px rgba(3, 5, 12, 0.36);
  }

  .pixel-screen {
    position: relative;
    overflow: hidden;
    border-radius: 9.8cqw;
    background: #06070a;
    box-shadow: 0 0 0 0.75px rgba(255, 255, 255, 0.08);
  }

  /* Raw mobile web captures lack an Android status bar; reserve space for the cutout */
  .pixel-screen-web {
    background: #ffffff;
    padding-top: 7.5cqw;
  }

  .pixel-camera {
    position: absolute;
    top: 1.9cqw;
    left: 50%;
    transform: translateX(-50%);
    width: 4cqw;
    height: 4cqw;
    border-radius: 50%;
    background: #050608;
    box-shadow: inset 0 0 0 0.5px rgba(255, 255, 255, 0.08);
    z-index: 3;
    pointer-events: none;
  }

  .pixel-btn {
    position: absolute;
    right: -1.6px;
    width: 2px;
    border-radius: 0 2px 2px 0;
    background: linear-gradient(180deg, #4b515e, #242831);
    pointer-events: none;
  }

  /* Pixel hardware layout: Power button sits above the Volume rocker */
  .pixel-btn-power {
    top: 25%;
    height: 8.5%;
  }

  .pixel-btn-vol {
    top: 37%;
    height: 15.5%;
  }
</style>

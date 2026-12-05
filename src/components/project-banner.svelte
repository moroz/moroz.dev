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

{#snippet browserFrame(
  screen: ResolvedScreen,
  domain: string,
  sizes: string,
  chrome: "default" | "ie6-xp" = "default",
  windowTitle?: string,
)}
  {#if chrome === "ie6-xp"}
    <!-- Authentic Windows XP Luna Blue + Internet Explorer 6 chrome -->
    <div class="ie6-window">
      <div class="ie6-titlebar" aria-hidden="true">
        <div class="ie6-title-left">
          <svg class="ie6-icon" viewBox="0 0 16 16" fill="none">
            <circle cx="8" cy="8.5" r="5.5" fill="#1e90ff" />
            <path
              d="M4.2 8.8h7.4c0-2.1-1.5-3.6-3.6-3.6-2.2 0-3.8 1.6-3.8 3.6 0 2.1 1.6 3.5 3.9 3.5 1.3 0 2.4-.5 3.1-1.3"
              stroke="#ffffff"
              stroke-width="1.6"
              stroke-linecap="round"
            />
            <ellipse
              cx="8.2"
              cy="8.3"
              rx="7.1"
              ry="2.6"
              transform="rotate(-26 8.2 8.3)"
              stroke="#ffd447"
              stroke-width="1.25"
            />
          </svg>
          <span class="ie6-title-text">
            {windowTitle ?? `${domain} - Microsoft Internet Explorer`}
          </span>
        </div>
        <div class="ie6-controls">
          <span class="ie6-btn ie6-btn-blue">
            <svg viewBox="0 0 10 10" class="h-2 w-2" fill="currentColor">
              <rect x="2" y="7" width="6" height="1.4" />
            </svg>
          </span>
          <span class="ie6-btn ie6-btn-blue">
            <svg viewBox="0 0 10 10" class="h-2 w-2" fill="none" stroke="currentColor" stroke-width="1.3">
              <rect x="1.8" y="2.1" width="6.4" height="5.8" />
              <line x1="1.8" y1="3.1" x2="8.2" y2="3.1" stroke-width="1.8" />
            </svg>
          </span>
          <span class="ie6-btn ie6-btn-close">
            <svg viewBox="0 0 10 10" class="h-2 w-2" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round">
              <line x1="2.2" y1="2.2" x2="7.8" y2="7.8" />
              <line x1="7.8" y1="2.2" x2="2.2" y2="7.8" />
            </svg>
          </span>
        </div>
      </div>

      <div class="ie6-addressbar" aria-hidden="true">
        <span class="ie6-addr-label">Address</span>
        <div class="ie6-addr-input">
          <svg viewBox="0 0 12 12" class="h-2.5 w-2.5 shrink-0" fill="none">
            <rect x="1.5" y="1" width="9" height="10" rx="0.8" fill="#ffffff" stroke="#5b7aa6" stroke-width="1" />
            <path d="M3.5 6.2h5M3.5 4.2h3.5M3.5 8.2h4" stroke="#2268c8" stroke-width="1" stroke-linecap="round" />
          </svg>
          <span class="truncate">{domain}</span>
        </div>
        <span class="ie6-go">
          <svg viewBox="0 0 12 12" class="h-2.5 w-2.5" fill="none">
            <rect x="0.8" y="0.8" width="10.4" height="10.4" rx="2" fill="#3da644" stroke="#236b28" stroke-width="0.9" />
            <path d="M3.5 6h4.6M6.3 3.7L8.6 6 6.3 8.3" stroke="#ffffff" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round" />
          </svg>
          <span>Go</span>
        </span>
      </div>

      <div class="ie6-viewport">
        {@render screenImage(screen, sizes)}
      </div>
    </div>
  {:else}
    <div
      class="overflow-hidden rounded-xl border border-black/15 bg-[#f4f5f7] shadow-[0_24px_50px_-14px_rgba(3,5,12,0.42),0_8px_18px_-6px_rgba(3,5,12,0.24)] dark:border-white/15 dark:bg-[#191d26]"
    >
      <div
        class="relative flex h-7 items-center border-b border-black/10 px-3 desktop:h-8 dark:border-white/10"
        aria-hidden="true"
      >
        <div class="flex items-center gap-1.5">
          <span class="h-2 w-2 rounded-full bg-black/15 dark:bg-white/20"></span>
          <span class="h-2 w-2 rounded-full bg-black/15 dark:bg-white/20"></span>
          <span class="h-2 w-2 rounded-full bg-black/15 dark:bg-white/20"></span>
        </div>
        <span
          class="mx-auto rounded-full bg-black/[0.05] px-3 py-0.5 font-mono text-[10px] leading-none text-slate-600 desktop:text-[11px] dark:bg-white/[0.07] dark:text-slate-300"
        >
          {domain}
        </span>
        <div class="w-9"></div>
      </div>
      {@render screenImage(screen, sizes)}
    </div>
  {/if}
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
        class="-mt-4 w-[84%] max-w-3xl self-end overflow-hidden rounded-xl ring-1 ring-white/15 shadow-[0_24px_48px_-12px_rgba(3,5,12,0.62)] transition-transform duration-500 ease-out group-hover:-translate-y-2 desktop:-mt-8"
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
        class="-mt-3 w-[86%] self-end overflow-hidden rounded-lg ring-1 ring-white/15 shadow-[0_18px_36px_-10px_rgba(3,5,12,0.6)] transition-transform duration-500 ease-out group-hover:-translate-y-1.5"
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
        class="-mt-3 w-[88%] self-end overflow-hidden rounded-xl ring-1 ring-white/15 shadow-[0_24px_48px_-12px_rgba(3,5,12,0.62)] transition-transform duration-500 ease-out group-hover:-translate-y-2 desktop:-mt-5"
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
          banner.chrome,
          banner.windowTitle,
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
          banner.chrome,
          banner.windowTitle,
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
          banner.chrome,
          banner.windowTitle,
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

  /* Windows XP Luna Blue Internet Explorer 6 chrome */
  .ie6-window {
    overflow: hidden;
    border-radius: 7px 7px 2px 2px;
    border: 2.5px solid #0044c7;
    background: #ece9d8;
    box-shadow:
      inset 0 1px 0 rgba(255, 255, 255, 0.45),
      0 24px 50px -14px rgba(3, 5, 12, 0.5),
      0 8px 18px -6px rgba(3, 5, 12, 0.3);
    font-family: Tahoma, "Segoe UI", Arial, sans-serif;
  }

  .ie6-titlebar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
    height: 22px;
    padding: 0 4px 0 6px;
    background: linear-gradient(
      180deg,
      #3f94ff 0%,
      #1065e8 14%,
      #0054e3 50%,
      #003dc4 90%,
      #004cd9 100%
    );
    color: #ffffff;
  }

  .ie6-title-left {
    display: flex;
    align-items: center;
    gap: 4px;
    min-width: 0;
  }

  .ie6-icon {
    width: 13px;
    height: 13px;
    flex-shrink: 0;
  }

  .ie6-title-text {
    font-size: 10px;
    font-weight: 700;
    line-height: 1;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    text-shadow: 1px 1px 0 rgba(0, 20, 75, 0.7);
  }

  .ie6-controls {
    display: flex;
    align-items: center;
    gap: 2px;
    flex-shrink: 0;
  }

  .ie6-btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 15px;
    height: 15px;
    border-radius: 2.5px;
    border: 1px solid rgba(255, 255, 255, 0.85);
    color: #ffffff;
  }

  .ie6-btn-blue {
    background: linear-gradient(180deg, #64a8ff 0%, #1d6ef2 45%, #0e53d1 100%);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.45);
  }

  .ie6-btn-close {
    background: linear-gradient(180deg, #f07b64 0%, #df462b 45%, #b82312 100%);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.45);
  }

  .ie6-addressbar {
    display: flex;
    align-items: center;
    gap: 5px;
    height: 22px;
    padding: 0 5px;
    background: linear-gradient(180deg, #f6f4ec 0%, #ece9d8 55%, #e2dec9 100%);
    border-bottom: 1px solid #aca899;
    color: #333333;
    font-size: 9.5px;
  }

  .ie6-addr-label {
    color: #5a574e;
    flex-shrink: 0;
  }

  .ie6-addr-input {
    display: flex;
    align-items: center;
    gap: 4px;
    flex: 1;
    min-width: 0;
    height: 16px;
    padding: 0 4px;
    background: #ffffff;
    border: 1px solid #7f9db9;
    color: #111111;
    font-size: 9.5px;
    line-height: 1;
  }

  .ie6-go {
    display: inline-flex;
    align-items: center;
    gap: 2.5px;
    flex-shrink: 0;
    color: #222222;
    font-size: 9.5px;
    font-weight: 500;
  }

  .ie6-viewport {
    border-top: 1px solid #7f9db9;
    background: #ffffff;
  }
</style>

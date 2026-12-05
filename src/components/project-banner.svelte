<script lang="ts">
  import type { ResolvedBanner, ResolvedScreen } from "@/lib/banner";
  import {
    IE6_TEXT_BY_DOMAIN,
    PUTTY_TEXT_BY_DOMAIN,
    XP_SHARED,
    type XpScale,
    type XpSprite,
  } from "@/assets/xp-chrome/manifest";

  interface Props {
    banner: ResolvedBanner;
    variant?: "split" | "compact" | "hero";
    eager?: boolean;
  }

  let { banner, variant = "split", eager = false }: Props = $props();
  const xpScale: XpScale = $derived(variant === "hero" ? "md" : "sm");
  const showMenuBar = $derived(variant !== "compact");
</script>

{#snippet xpSprite(sprite: XpSprite, extraClass = "")}
  <img
    src={sprite.url}
    width={sprite.width}
    height={sprite.height}
    style={`width:${sprite.width}px;height:${sprite.height}px`}
    alt=""
    aria-hidden="true"
    loading={eager ? "eager" : "lazy"}
    decoding="async"
    class={["xp-px block shrink-0 select-none", extraClass]}
  />
{/snippet}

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
  {@const ie6Text = IE6_TEXT_BY_DOMAIN[domain]?.[xpScale]}
  {@const shared = XP_SHARED[xpScale]}
  {#if ie6Text}
    <!-- 3-slice pixel-authentic Windows XP Luna Blue + IE6 chrome (1-bit unaliased sprites) -->
    <div class="xp-window" data-scale={xpScale}>
      <div
        class="xp-titlebar"
        style={`height:${shared.titleH}px`}
        aria-hidden="true"
      >
        <div class="xp-title-left">
          {@render xpSprite(shared.iconIe6)}
          <div class="xp-clip">
            {@render xpSprite(ie6Text.title)}
          </div>
        </div>
        {@render xpSprite(shared.controls)}
      </div>

      <div class="xp-body">
        {#if showMenuBar}
          <div
            class="xp-menubar"
            style={`height:${shared.menuH}px`}
            aria-hidden="true"
          >
            <div class="xp-clip">
              {@render xpSprite(shared.menubarLeft)}
            </div>
            {@render xpSprite(shared.menubarRight)}
          </div>
        {/if}

        <div
          class="xp-addressbar"
          style={`height:${shared.addrH}px`}
          aria-hidden="true"
        >
          {@render xpSprite(shared.addrLeft)}
          <div class="xp-addr-input">
            {@render xpSprite(shared.addrPage)}
            <div class="xp-clip flex-1">
              {@render xpSprite(ie6Text.url)}
            </div>
            {@render xpSprite(shared.addrDropdown)}
          </div>
          {@render xpSprite(shared.addrGo)}
        </div>

        <div class="xp-viewport">
          {@render screenImage(screen, sizes)}
        </div>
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

{#snippet puttyFrame(screen: ResolvedScreen, domain: string, sizes: string)}
  {@const shared = XP_SHARED[xpScale]}
  {@const puttyText = (PUTTY_TEXT_BY_DOMAIN[domain] ?? PUTTY_TEXT_BY_DOMAIN["pindakaas.localhost"])[xpScale]}
  <!-- 3-slice pixel-authentic Windows XP Luna Blue PuTTY window -->
  <div class="xp-window" data-scale={xpScale}>
    <div
      class="xp-titlebar"
      style={`height:${shared.titleH}px`}
      aria-hidden="true"
    >
      <div class="xp-title-left">
        {@render xpSprite(shared.iconPutty)}
        <div class="xp-clip">
          {@render xpSprite(puttyText.title)}
        </div>
      </div>
      {@render xpSprite(shared.controls)}
    </div>
    <div class="xp-body">
      <div class="putty-viewport">
        <div class="min-w-0 flex-1 bg-[#0f172a]">
          {@render screenImage(screen, sizes)}
        </div>
        <!-- Classic Windows XP Luna vertical scrollbar -->
        <div class="xp-scrollbar" aria-hidden="true">
          <span class="xp-sb-btn">
            <svg viewBox="0 0 8 8" class="h-[55%] w-[55%]" fill="currentColor">
              <path d="M4 2.2 6.8 5.6H1.2Z" />
            </svg>
          </span>
          <div class="xp-sb-track">
            <span class="xp-sb-thumb"></span>
          </div>
          <span class="xp-sb-btn">
            <svg viewBox="0 0 8 8" class="h-[55%] w-[55%]" fill="currentColor">
              <path d="M4 5.8 1.2 2.4h5.6Z" />
            </svg>
          </span>
        </div>
      </div>
    </div>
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
        class="-mt-4 w-[84%] max-w-3xl self-end transition-transform duration-500 ease-out group-hover:-translate-y-2 desktop:-mt-8"
      >
        {@render puttyFrame(
          banner.terminal,
          banner.domain,
          "(min-width: 65rem) 48rem, 84vw",
        )}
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
        class="-mt-3 w-[86%] self-end transition-transform duration-500 ease-out group-hover:-translate-y-1.5"
      >
        {@render puttyFrame(
          banner.terminal,
          banner.domain,
          "(min-width: 50rem) 28rem, 84vw",
        )}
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
        class="-mt-3 w-[88%] self-end transition-transform duration-500 ease-out group-hover:-translate-y-2 desktop:-mt-5"
      >
        {@render puttyFrame(
          banner.terminal,
          banner.domain,
          "(min-width: 65rem) 32rem, 84vw",
        )}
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

  /* 3-slice Windows XP Luna Blue window chrome (IE6 & PuTTY) */
  .xp-px {
    image-rendering: pixelated;
  }

  .xp-clip {
    min-width: 0;
    overflow: hidden;
    display: flex;
    align-items: center;
  }

  .xp-window {
    overflow: hidden;
    border-radius: 7px 7px 2px 2px;
    background: #0054e3;
    box-shadow:
      0 0 0 1px #001e92,
      0 22px 46px -14px rgba(3, 5, 12, 0.52),
      0 8px 18px -6px rgba(3, 5, 12, 0.3);
  }

  .xp-window[data-scale="sm"] {
    border-radius: 6px 6px 2px 2px;
  }

  .xp-titlebar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
    padding: 0 5px 0 6px;
    background: linear-gradient(
      180deg,
      #3d95ff 0%,
      #1672f4 10%,
      #0058e6 24%,
      #0053e1 52%,
      #003ec6 86%,
      #004ad6 95%,
      #0038b8 100%
    );
    box-shadow: inset 0 1px 0 #5caeff;
  }

  .xp-window[data-scale="sm"] .xp-titlebar {
    padding: 0 4px 0 5px;
    gap: 4px;
  }

  .xp-title-left {
    display: flex;
    align-items: center;
    gap: 5px;
    min-width: 0;
    flex: 1;
  }

  .xp-body {
    padding: 0 3px 3px;
    background: linear-gradient(
      90deg,
      #0054e3 0px,
      #2a7ef4 2px,
      #0054e3 3px,
      #0054e3 calc(100% - 3px),
      #2a7ef4 calc(100% - 2px),
      #0054e3 100%
    );
  }

  .xp-window[data-scale="sm"] .xp-body {
    padding: 0 2px 2px;
  }

  .xp-menubar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #ece9d8;
    border-bottom: 1px solid #d4d0c0;
    box-shadow: inset 0 -1px 0 #ffffff;
  }

  .xp-addressbar {
    display: flex;
    align-items: center;
    gap: 4px;
    padding: 0 4px 0 1px;
    background: #ece9d8;
    border-bottom: 1px solid #aca899;
  }

  .xp-addr-input {
    display: flex;
    align-items: center;
    gap: 4px;
    flex: 1;
    min-width: 0;
    height: calc(100% - 5px);
    padding: 0 1px 0 2px;
    background: #ffffff;
    border: 1px solid #7f9db9;
  }

  .xp-viewport {
    border-top: 1px solid #7f9db9;
    background: #ffffff;
  }

  .putty-viewport {
    display: flex;
    align-items: stretch;
    background: #0f172a;
    border-top: 1px solid #00349a;
  }

  .xp-scrollbar {
    display: flex;
    flex-direction: column;
    width: 16px;
    background: linear-gradient(90deg, #e7e5dc 0%, #f5f3ec 55%, #eeece4 100%);
    border-left: 1px solid #aca899;
    flex-shrink: 0;
  }

  .xp-window[data-scale="sm"] .xp-scrollbar {
    width: 13px;
  }

  .xp-sb-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    aspect-ratio: 1;
    width: 100%;
    background: linear-gradient(135deg, #e4eeff 0%, #bfd6f8 55%, #9cbce8 100%);
    border: 1px solid #7f9db9;
    box-shadow: inset 1px 1px 0 rgba(255, 255, 255, 0.85);
    color: #2c4a82;
  }

  .xp-sb-track {
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: flex-end;
    padding: 1px;
  }

  .xp-sb-thumb {
    width: 100%;
    height: 62%;
    border-radius: 1.5px;
    background: linear-gradient(90deg, #ddeaff 0%, #bcd5f8 45%, #a0c0ee 100%);
    border: 1px solid #7f9db9;
    box-shadow: inset 1px 1px 0 rgba(255, 255, 255, 0.85);
  }
</style>

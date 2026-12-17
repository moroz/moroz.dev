<script lang="ts">
  import { Hamburger } from "svelte-hamburgers";
  import DarkModeToggle from "./dark-mode-toggle.svelte";
  import Logo from "@components/logo.svelte";
  import Unicorn from "./unicorn.svelte";

  interface Props {
    currentPath?: string;
  }

  let { currentPath = "/" }: Props = $props();
  let open = $state(false);
  const home = $derived(currentPath === "/");

  const navItems = [
    { href: "/", label: "Home", match: (p: string) => p === "/" },
    {
      href: "/portfolio/",
      label: "Portfolio",
      match: (p: string) => p.startsWith("/portfolio"),
    },
    {
      href: "/blog/",
      label: "Blog",
      match: (p: string) => p.startsWith("/blog"),
    },
    {
      href: "/videos/",
      label: "Videos",
      match: (p: string) => p.startsWith("/videos"),
    },
  ];
</script>

<header
  class:home
  class="fixed inset-x-0 top-0 z-20 flex h-16 items-center border-b border-[var(--hairline)] bg-[var(--surface)]/80 backdrop-blur-xl transition-colors"
>
  <div
    class="desktop:px-8 mx-auto flex h-full w-full max-w-6xl items-center justify-between px-4"
  >
    <Logo />
    <div class="hamburger-wrapper desktop:hidden">
      <Hamburger bind:open />
    </div>
    <nav class={["h-full", open && "open"]} aria-label="Primary">
      <ul class="flex h-full items-stretch">
        {#each navItems as item}
          {@const active = item.match(currentPath)}
          <li>
            <a
              href={item.href}
              aria-current={active ? "page" : undefined}
              class:active
              onclick={() => (open = false)}
            >
              <span>{item.label}</span>
              {#if active}
                <span class="active-dot" aria-hidden="true"></span>
              {/if}
            </a>
          </li>
        {/each}
        {#if !home}
          <li
            class="desktop:ml-2 desktop:border-l desktop:border-[var(--hairline)] desktop:pl-2"
          >
            <DarkModeToggle />
          </li>
        {/if}
      </ul>
    </nav>
    {#if home}
      <Unicorn />
      <div class="mobile:ml-auto h-11"><DarkModeToggle /></div>
    {/if}
  </div>
</header>

<style>
  @reference "@css/global.css";

  li {
    @apply h-full;
  }

  nav a {
    @apply relative inline-flex h-full items-center gap-2 px-4 text-sm font-medium tracking-wide text-[var(--ink-muted)] transition-colors hover:text-[var(--ink)];
  }

  nav a.active {
    @apply text-[var(--ink)];
  }

  .active-dot {
    @apply mobile:hidden bg-primary absolute right-4 bottom-0 left-4 h-[2px] rounded-full;
  }

  .hamburger-wrapper {
    --color: var(--ink);
  }

  header.home {
    height: var(--header-height);
    border: 0;
    background: var(--surface);
    backdrop-filter: none;
  }

  .home > div {
    width: var(--home-width);
    padding: 0;
    border-bottom: 1px solid var(--hairline);
  }

  .home nav {
    margin-left: auto;
  }

  .home nav a {
    color: var(--ink);
    font-size: 1rem;
    letter-spacing: normal;
    font-weight: 550;
  }

  .home nav a:hover {
    color: var(--color-primary);
  }

  .home .active-dot {
    bottom: calc(50% - 1.3rem);
    left: 0.75rem;
    right: 0.75rem;
    height: 6px;
    border-radius: 80% 55% 0 0;
    background: transparent;
    border-top: 4px solid var(--accent);
    rotate: -3deg;
  }

  @media (max-width: calc(50rem - 1px)) {
    .home .hamburger-wrapper {
      --layer-height: 2px;
      --layer-width: 22px;
      --layer-spacing: 5px;
      --padding: 10px;
      margin-right: -10px;
      display: flex;
      order: 1;
    }

    .home nav {
      top: var(--header-height);
      height: auto;
    }
  }

  nav:not(.open) {
    @apply mobile:fixed mobile:hidden inset-0 top-16 z-20;
  }

  nav.open {
    @apply mobile:fixed inset-0 top-16 z-20 bg-[var(--surface)];

    ul {
      @apply flex-col items-start px-4 py-4;
    }

    li {
      @apply mobile:h-14 mobile:w-full;

      a {
        @apply mobile:w-full mobile:justify-between mobile:border-b mobile:border-[var(--hairline)] mobile:px-2 mobile:text-lg;
      }
    }
  }
</style>

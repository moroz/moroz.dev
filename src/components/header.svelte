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
  class="fixed inset-x-0 top-0 z-20 flex items-center bg-[var(--surface)] transition-colors"
>
  <div class="header-inner mx-auto flex h-full items-center justify-between">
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
      </ul>
    </nav>
    <div class="mobile:ml-auto flex h-11 items-center">
      <Unicorn />
      <DarkModeToggle />
    </div>
  </div>
</header>

<style>
  @reference "@css/global.css";

  header {
    height: var(--header-height);
    border-bottom: 1px solid var(--hairline);
  }

  .header-inner {
    width: var(--home-width);
  }

  nav {
    margin-left: auto;
  }

  li {
    @apply h-full;
  }

  nav a {
    @apply relative inline-flex h-full items-center gap-2 px-4 transition-colors;
    color: var(--ink);
    font-size: 1rem;
    font-weight: 550;
  }

  nav a:hover {
    color: var(--color-primary);
  }

  .active-dot {
    @apply mobile:hidden absolute;
    bottom: calc(50% - 1.3rem);
    left: 0.75rem;
    right: 0.75rem;
    height: 6px;
    border-radius: 80% 55% 0 0;
    background: transparent;
    border-top: 4px solid var(--accent);
    rotate: -3deg;
  }

  .hamburger-wrapper {
    --color: var(--ink);
  }

  @media (max-width: calc(50rem - 1px)) {
    .hamburger-wrapper {
      --layer-height: 2px;
      --layer-width: 22px;
      --layer-spacing: 5px;
      --padding: 10px;
      margin-right: -10px;
      display: flex;
      order: 1;
    }

    nav {
      top: var(--header-height);
      height: auto;
    }
  }

  nav:not(.open) {
    @apply mobile:fixed mobile:hidden inset-0 z-20;
    top: var(--header-height);
  }

  nav.open {
    @apply mobile:fixed inset-0 z-20 bg-[var(--surface)];
    top: var(--header-height);

    ul {
      @apply flex-col items-start px-6 py-4;
    }

    li {
      @apply mobile:h-14 mobile:w-full;

      a {
        @apply mobile:w-full mobile:justify-between mobile:border-b mobile:border-[var(--hairline)] mobile:px-2 mobile:text-lg;
      }
    }
  }
</style>

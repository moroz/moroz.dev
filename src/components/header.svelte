<script lang="ts">
  import { Hamburger } from "svelte-hamburgers";
  import DarkModeToggle from "./dark-mode-toggle.svelte";
  import Logo from "@components/logo.svelte";

  interface Props {
    currentPath?: string;
  }

  let { currentPath = "/" }: Props = $props();
  let open = $state(false);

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
  class="fixed inset-x-0 top-0 z-20 flex h-16 items-center border-b border-[var(--hairline)] bg-[var(--surface)]/80 backdrop-blur-xl transition-colors"
>
  <div
    class="mx-auto flex h-full w-full max-w-6xl items-center justify-between px-4 desktop:px-8"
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
        <li class="desktop:ml-2 desktop:border-l desktop:border-[var(--hairline)] desktop:pl-2">
          <DarkModeToggle />
        </li>
      </ul>
    </nav>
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
    @apply mobile:hidden absolute right-4 bottom-0 left-4 h-[2px] rounded-full bg-primary;
  }

  .hamburger-wrapper {
    --color: var(--ink);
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

<script lang="ts">
  interface Props {
    code: string;
    isCommands: boolean;
    compactMobile?: boolean;
  }

  const { code, isCommands, compactMobile = false }: Props = $props();

  let success = $state(false);

  function onClick(e: MouseEvent) {
    e.preventDefault();
    e.stopPropagation();
    navigator.clipboard.writeText(code);
    success = true;

    setTimeout(() => {
      success = false;
    }, 3000);
  }

  const label = $derived.by(() => {
    if (!isCommands) return "code";
    if (isCommands && code.trim().split("\n").length === 1) return "command";
    return "commands";
  });
</script>

<button
  type="button"
  class:compact-mobile={compactMobile}
  onclick={onClick}
  aria-label={success ? "Copied!" : `Copy ${label}`}
  title={`Copy ${label}`}
>
  {#if success}
    <span class="success" aria-live="polite">
      <svg
        class="check-icon"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        stroke-width="2"
        stroke-linecap="round"
        stroke-linejoin="round"
        aria-hidden="true"
      >
        <path d="M20 6 9 17l-5-5" />
      </svg>
      <span class="label">Copied!</span>
    </span>
  {/if}
  <!-- Hide the original contents using visibility: hidden; to maintain the original width -->
  <div class={["contents", success && "invisible"]}>
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <use xlink:href="/icons/copy.svg" />
    </svg>
    <span class="label">Copy {label}</span>
  </div>
</button>

<style type="postcss">
  @reference "@css/global.css";

  .success {
    @apply absolute inset-0 flex items-center justify-center bg-inherit;
  }

  svg {
    @apply h-4;
  }

  .check-icon {
    display: none;
  }

  button {
    @apply relative flex h-8 min-w-32 cursor-pointer items-center justify-center gap-2 rounded-tr-sm bg-inherit px-4 text-center text-sm text-inherit transition hover:bg-slate-200/80 dark:hover:bg-white/10;
  }

  @media (max-width: 36rem) {
    button.compact-mobile {
      min-width: 2.25rem;
      padding-inline: 0.625rem;
    }

    button.compact-mobile .label {
      display: none;
    }

    button.compact-mobile .check-icon {
      display: block;
    }
  }
</style>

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
  class="copy-btn relative flex h-8 min-w-32 cursor-pointer items-center justify-center gap-2 rounded-tr-sm bg-inherit px-4 text-center text-sm text-inherit transition hover:bg-black/6 dark:hover:bg-white/10"
>
  {#if success}
    <span
      class="absolute inset-0 flex items-center justify-center bg-inherit"
      aria-live="polite"
    >
      <svg
        class="copy-check-icon hidden h-4 w-4"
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
      <span class="copy-label">Copied!</span>
    </span>
  {/if}
  <!-- Hide the original contents using visibility: hidden; to maintain the original width -->
  <div class={["contents", success && "invisible"]}>
    <svg class="h-4 w-4 shrink-0" viewBox="0 0 24 24" aria-hidden="true">
      <use xlink:href="/icons/copy.svg" />
    </svg>
    <span class="copy-label">Copy {label}</span>
  </div>
</button>

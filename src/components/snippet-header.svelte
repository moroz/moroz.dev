<script lang="ts">
  import CopyToClipboardButton from "@components/copy-to-clipboard-button.svelte";

  interface Props {
    lang?: string;
    code: string;
    filename?: string;
    isCommands: boolean;
  }

  const { lang, code, filename, isCommands } = $props();

  const displayName = (() => {
    if (!lang) return "";

    switch (lang) {
      case "plain":
      case "text":
        return "Plaintext";
      case "powershell":
        return "PowerShell";
      case "js":
        return "JavaScript";
      case "ts":
        return "TypeScript";
      case "cs":
        return "C#";
      case "bash":
      case "shell":
        return "Shell";
      case "xml":
      case "html":
      case "json":
      case "toml":
      case "yaml":
      case "ini":
        return lang.toUpperCase();
      default: {
        return lang.slice(0, 1).toUpperCase() + lang.slice(1);
      }
    }
  })();
</script>

<header class="text-sm">
  {#if filename}
    <span class="font-mono">{filename} ({displayName})</span>
  {:else}
    <span>{displayName}</span>
  {/if}
  <CopyToClipboardButton {code} {isCommands} />
</header>

<style>
  @reference "@css/global.css";

  header {
    @apply relative -mt-px flex items-center justify-between border-y border-solid border-[var(--hairline-strong)] bg-[var(--surface-elevated)] pl-4 shadow-xs dark:border-white/12 dark:bg-[#161513];
  }

  header::before {
    content: "";
    position: absolute;
    left: 0;
    right: 0;
    bottom: calc(100% + 1px);
    height: 0.75rem;
    background: var(--surface);
    pointer-events: none;
  }

  .filename {
    @apply font-mono;
  }
</style>

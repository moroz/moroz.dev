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
    @apply flex items-center justify-between overflow-hidden border-b border-solid border-slate-300 pl-4 dark:border-white/10;
  }

  .filename {
    @apply font-mono;
  }
</style>

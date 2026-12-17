import { mount } from "svelte";
import SnippetHeader from "@components/snippet-header.svelte";

function mountSnippets() {
  const snippets = document.querySelectorAll<HTMLPreElement>("pre.astro-code");
  for (const snippet of snippets) {
    if (snippet.closest(".snippet-wrapper")) continue;

    const content = snippet.textContent?.trim();
    if (!content) continue;

    const lang = snippet.dataset.language;
    const filename = snippet.dataset.filename;
    const isShell = [
      "powershell",
      "plain",
      "text",
      "json",
      "bash",
      "shell",
    ].includes(lang as string);
    const prompt = lang === "powershell" ? "> " : "$ ";
    let lines = content.split("\n");
    const hasPrompt = lines.some((line) => line.startsWith(prompt));

    if (isShell && hasPrompt) {
      lines = lines
        .filter((line) => line.startsWith(prompt))
        .map((line) => line.replace(prompt, ""))
        .filter(Boolean);
    }

    const wrapper = document.createElement("div");
    wrapper.className = "snippet-wrapper";

    const buttonContainer = document.createElement("div");
    buttonContainer.className = "sticky z-10";
    buttonContainer.style.top = "calc(var(--header-height) + 0.5rem)";

    // Insert wrapper before snippet first
    snippet.parentNode?.insertBefore(wrapper, snippet);

    // Then move snippet into wrapper and add button
    wrapper.appendChild(snippet);
    wrapper.prepend(buttonContainer);
    mount(SnippetHeader, {
      target: buttonContainer,
      props: {
        code: lines.join("\n"),
        lang,
        filename,
        isCommands: isShell && hasPrompt,
      },
    });
  }
}

document.addEventListener("astro:page-load", mountSnippets);

import { getCollection, type CollectionEntry } from "astro:content";
import { marked } from "marked";

export function renderTagline(tagline: string): string {
  return marked.parseInline(tagline, { async: false });
}

const ENTITY_MAP: Record<string, string> = {
  "&ldquo;": "“",
  "&rdquo;": "”",
  "&lsquo;": "‘",
  "&rsquo;": "’",
  "&ndash;": "–",
  "&mdash;": "—",
  "&nbsp;": " ",
  "&amp;": "&",
  "&lt;": "<",
  "&gt;": ">",
  "&quot;": '"',
  "&#39;": "'",
  "&times;": "×",
};

export function plainTagline(tagline: string): string {
  const html = renderTagline(tagline);
  return html
    .replace(/<[^>]+>/g, "")
    .replace(/&[a-zA-Z#0-9]+;/g, (m) => ENTITY_MAP[m] ?? m);
}

export interface ProjectTheme {
  accentLight: string;
  accentDark: string;
  tintLight: string;
  tintDark: string;
  glowLight: string;
  glowDark: string;
}

const DEFAULT_THEME: ProjectTheme = {
  accentLight: "#1e3a8a",
  accentDark: "#fbbf24",
  tintLight: "#eef2ff",
  tintDark: "#0c101d",
  glowLight: "rgba(30, 58, 138, 0.14)",
  glowDark: "rgba(251, 191, 36, 0.20)",
};

const PROJECT_THEMES: Record<string, ProjectTheme> = {
  duongondro: {
    accentLight: "#7a1f2e",
    accentDark: "#f0a0ab",
    tintLight: "#f5e8ea",
    tintDark: "#180d10",
    glowLight: "rgba(122, 31, 46, 0.14)",
    glowDark: "rgba(240, 160, 171, 0.22)",
  },
  codeshare: {
    accentLight: "#0d5550",
    accentDark: "#5eead4",
    tintLight: "#e3f2f0",
    tintDark: "#0b1615",
    glowLight: "rgba(13, 85, 80, 0.14)",
    glowDark: "rgba(94, 234, 212, 0.20)",
  },
  indutch: {
    accentLight: "#1e3a8a",
    accentDark: "#7db8ff",
    tintLight: "#e6eefb",
    tintDark: "#0c1220",
    glowLight: "rgba(30, 58, 138, 0.14)",
    glowDark: "rgba(125, 184, 255, 0.22)",
  },
  pindakaas: {
    accentLight: "#853a06",
    accentDark: "#fbbf24",
    tintLight: "#f7ecdc",
    tintDark: "#18130a",
    glowLight: "rgba(133, 58, 6, 0.14)",
    glowDark: "rgba(251, 191, 36, 0.22)",
  },
  "neter-ch": {
    accentLight: "#5a3e57",
    accentDark: "#d8b4d0",
    tintLight: "#f7e9ee",
    tintDark: "#161016",
    glowLight: "rgba(90, 62, 87, 0.14)",
    glowDark: "rgba(216, 180, 208, 0.22)",
  },
};

export function getProjectTheme(
  project: CollectionEntry<"projects">,
): ProjectTheme {
  return PROJECT_THEMES[project.data.slug] ?? DEFAULT_THEME;
}

export function projectThemeStyle(project: CollectionEntry<"projects">): string {
  const t = getProjectTheme(project);
  return [
    `--project-accent-light:${t.accentLight}`,
    `--project-accent-dark:${t.accentDark}`,
    `--project-tint-light:${t.tintLight}`,
    `--project-tint-dark:${t.tintDark}`,
    `--project-glow-light:${t.glowLight}`,
    `--project-glow-dark:${t.glowDark}`,
  ].join(";");
}

export async function getProjects() {
  const showDrafts = import.meta.env.DEV;
  const projects = await getCollection(
    "projects",
    (p) => !p.data.hidden && (showDrafts || !p.data.draft),
  );
  // Newest first; `order` breaks ties within a month.
  return projects.sort(
    (a, b) =>
      b.data.started.localeCompare(a.data.started) ||
      a.data.order - b.data.order,
  );
}

// "2026-06" -> "June 2026"
export function formatStarted(started: string) {
  const [year, month] = started.split("-").map(Number);
  return new Intl.DateTimeFormat("en", {
    month: "long",
    year: "numeric",
    timeZone: "UTC",
  }).format(new Date(Date.UTC(year, month - 1, 1)));
}

// "2026-06" -> "2026"
export function formatYear(started: string) {
  return started.split("-")[0];
}

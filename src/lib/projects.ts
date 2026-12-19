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
  accentLight: "#b5350e",
  accentDark: "#fbbf24",
  tintLight: "#f6efe9",
  tintDark: "#221e14",
  glowLight: "rgba(255, 83, 37, 0.12)",
  glowDark: "rgba(251, 191, 36, 0.18)",
};

const PROJECT_THEMES: Record<string, ProjectTheme> = {
  uwucorn: {
    accentLight: "#7945ce",
    accentDark: "#f472b6",
    tintLight: "#f1ebff",
    tintDark: "#191124",
    glowLight: "rgba(121, 69, 206, 0.14)",
    glowDark: "rgba(237, 87, 157, 0.22)",
  },
  "reverse-ats": {
    accentLight: "#3b3f44",
    accentDark: "#d8d6cf",
    tintLight: "#efeee9",
    tintDark: "#21211f",
    glowLight: "rgba(59, 63, 68, 0.13)",
    glowDark: "rgba(216, 214, 207, 0.16)",
  },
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
  "maximinus-thrax-fitness": {
    accentLight: "#8f1d24",
    accentDark: "#e8b959",
    tintLight: "#f7ecec",
    tintDark: "#171112",
    glowLight: "rgba(143, 29, 36, 0.14)",
    glowDark: "rgba(232, 185, 89, 0.20)",
  },
  "unter-eats": {
    accentLight: "#b84418",
    accentDark: "#fb923c",
    tintLight: "#fbf0ea",
    tintDark: "#19110d",
    glowLight: "rgba(184, 68, 24, 0.14)",
    glowDark: "rgba(251, 146, 60, 0.22)",
  },
  kyoryuu: {
    accentLight: "#0f5c4e",
    accentDark: "#34d399",
    tintLight: "#e6f4f0",
    tintDark: "#0b1613",
    glowLight: "rgba(15, 92, 78, 0.14)",
    glowDark: "rgba(52, 211, 153, 0.20)",
  },
  kumamon: {
    accentLight: "#334155",
    accentDark: "#fbbf24",
    tintLight: "#edf1f5",
    tintDark: "#10141b",
    glowLight: "rgba(51, 65, 85, 0.14)",
    glowDark: "rgba(251, 191, 36, 0.20)",
  },
  "dw-taiwan": {
    accentLight: "#9b1c2e",
    accentDark: "#f59e0b",
    tintLight: "#f9ecee",
    tintDark: "#180f11",
    glowLight: "rgba(155, 28, 46, 0.14)",
    glowDark: "rgba(245, 158, 11, 0.22)",
  },
  "horizon-sim": {
    accentLight: "#1d3b72",
    accentDark: "#60a5fa",
    tintLight: "#edf3fc",
    tintDark: "#0d1320",
    glowLight: "rgba(29, 59, 114, 0.14)",
    glowDark: "rgba(96, 165, 250, 0.22)",
  },
  injobs: {
    accentLight: "#1d4ed8",
    accentDark: "#facc15",
    tintLight: "#eaf1fd",
    tintDark: "#0d1424",
    glowLight: "rgba(29, 78, 216, 0.14)",
    glowDark: "rgba(250, 204, 21, 0.20)",
  },
  elefanto: {
    accentLight: "#0a3656",
    accentDark: "#7dd3fc",
    tintLight: "#eaf1f6",
    tintDark: "#0b141c",
    glowLight: "rgba(10, 54, 86, 0.14)",
    glowDark: "rgba(125, 211, 252, 0.20)",
  },
  "archiwum-dd": {
    accentLight: "#2845a0",
    accentDark: "#818cf8",
    tintLight: "#eef2ff",
    tintDark: "#0d1021",
    glowLight: "rgba(40, 69, 160, 0.14)",
    glowDark: "rgba(129, 140, 248, 0.22)",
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

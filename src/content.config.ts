import { defineCollection } from "astro:content";
import { glob } from "astro/loaders";
import { z } from "astro/zod";

const blog = defineCollection({
  loader: glob({
    pattern: ["**/*.{md,mdx}"],
    base: "./content/blog",
  }),

  schema: z.object({
    title: z.string(),
    date: z.date(),
    // "month" when only the month is known; the day in `date` is then a placeholder.
    datePrecision: z.enum(["day", "month"]).default("day"),
    summary: z.string().optional(),
    // Series name and the part's label within it ("Part Two", "Day 12").
    series: z.string().optional(),
    part: z.string().optional(),
    lang: z.string().default("en"),
    draft: z.boolean().default(false),
    unlisted: z.boolean().default(false),
  }),
});

const videos = defineCollection({
  loader: glob({
    pattern: ["*.md"],
    base: "./content/videos",
  }),

  schema: z.object({
    title: z.string(),
    youtube: z.string(),
    date: z.date(),
    slug: z.string(),
    summary: z.string().optional(),
    tags: z.array(z.string()),
  }),
});

const projects = defineCollection({
  loader: glob({
    pattern: ["**/*.{md,mdx}"],
    base: "./content/projects",
  }),

  schema: ({ image }) => {
    const themedScreen = z.object({
      light: image(),
      dark: image().optional(),
      alt: z.string(),
    });

    return z.object({
      title: z.string(),
      slug: z.string(),
      tagline: z.string(),
      // Month the project began, as YYYY-MM.
      started: z
        .string()
        .regex(/^\d{4}-(0[1-9]|1[0-2])$/, "started must be YYYY-MM"),
      role: z.string().optional(),
      status: z.string(),
      icon: image().optional(),
      banner: z.discriminatedUnion("kind", [
        z.object({
          kind: z.literal("mobile-pair"),
          primary: themedScreen,
          secondary: themedScreen,
        }),
        z.object({
          kind: z.literal("web-terminal"),
          domain: z.string(),
          dashboard: themedScreen,
          terminal: themedScreen,
          command: z.string().optional(),
          nativeChrome: z.boolean().default(false),
        }),
        z.object({
          kind: z.literal("web-responsive"),
          domain: z.string(),
          desktop: themedScreen,
          mobile: themedScreen,
          nativeChrome: z.boolean().default(false),
        }),
        z.object({
          kind: z.literal("web-document"),
          domain: z.string(),
          desktop: themedScreen,
          document: themedScreen,
          nativeChrome: z.boolean().default(false),
        }),
      ]),
      stack: z.array(z.string()),
      highlights: z.array(z.string()).default([]),
      vibeCoded: z.boolean().default(false),
      links: z
        .array(z.object({ label: z.string(), href: z.string().url() }))
        .default([]),
      order: z.number().default(100),
      draft: z.boolean().default(false),
      hidden: z.boolean().default(false),
    });
  },
});

export const collections = { blog, videos, projects };

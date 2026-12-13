import { getImage } from "astro:assets";
import type { ImageMetadata } from "astro";
import type { CollectionEntry } from "astro:content";

export interface OptimizedImage {
  src: string;
  srcSet: string;
  width: number;
  height: number;
}

export interface ResolvedScreen {
  light: OptimizedImage;
  dark?: OptimizedImage;
  alt: string;
}

export type ResolvedBanner =
  | {
      kind: "mobile-pair";
      primary: ResolvedScreen;
      secondary: ResolvedScreen;
    }
  | {
      kind: "web-terminal";
      domain: string;
      dashboard: ResolvedScreen;
      terminal: ResolvedScreen;
      command?: string;
      nativeChrome?: boolean;
    }
  | {
      kind: "web-responsive";
      domain: string;
      desktop: ResolvedScreen;
      mobile: ResolvedScreen;
      nativeChrome?: boolean;
    }
  | {
      kind: "web-document";
      domain: string;
      desktop: ResolvedScreen;
      document: ResolvedScreen;
      nativeChrome?: boolean;
    };

type ProjectBannerData = CollectionEntry<"projects">["data"]["banner"];

async function optimizeImage(
  img: ImageMetadata,
  widths: number[],
): Promise<OptimizedImage> {
  const validWidths = widths.filter((w) => w <= img.width);
  if (validWidths.length === 0 || validWidths[validWidths.length - 1] < img.width) {
    validWidths.push(img.width);
  }
  const result = await getImage({
    src: img,
    widths: validWidths,
    format: "webp",
  });
  return {
    src: result.src,
    srcSet: result.srcSet.attribute,
    width: img.width,
    height: img.height,
  };
}

async function resolveScreen(
  screen: { light: ImageMetadata; dark?: ImageMetadata; alt: string },
  widths: number[],
): Promise<ResolvedScreen> {
  const light = await optimizeImage(screen.light, widths);
  const dark = screen.dark
    ? await optimizeImage(screen.dark, widths)
    : undefined;
  return { light, dark, alt: screen.alt };
}

export async function resolveBanner(
  banner: ProjectBannerData,
): Promise<ResolvedBanner> {
  switch (banner.kind) {
    case "mobile-pair": {
      const [primary, secondary] = await Promise.all([
        resolveScreen(banner.primary, [320, 480, 640]),
        resolveScreen(banner.secondary, [320, 480, 640]),
      ]);
      return { kind: "mobile-pair", primary, secondary };
    }
    case "web-terminal": {
      const [dashboard, terminal] = await Promise.all([
        resolveScreen(banner.dashboard, [640, 1024, 1596]),
        resolveScreen(banner.terminal, [640, 960, 1300]),
      ]);
      return {
        kind: "web-terminal",
        domain: banner.domain,
        dashboard,
        terminal,
        command: banner.command,
        nativeChrome: banner.nativeChrome,
      };
    }
    case "web-responsive": {
      const [desktop, mobile] = await Promise.all([
        resolveScreen(banner.desktop, [640, 1024, 1596]),
        resolveScreen(banner.mobile, [320, 480]),
      ]);
      return {
        kind: "web-responsive",
        domain: banner.domain,
        desktop,
        mobile,
        nativeChrome: banner.nativeChrome,
      };
    }
    case "web-document": {
      const [desktop, document] = await Promise.all([
        resolveScreen(banner.desktop, [640, 1024, 1596]),
        resolveScreen(banner.document, [320, 480, 640]),
      ]);
      return {
        kind: "web-document",
        domain: banner.domain,
        desktop,
        document,
        nativeChrome: banner.nativeChrome,
      };
    }
  }
}

const coverAliasMap: Record<string, string> = {
  "aot.jpg": "/images/covers/aot.jpg",
  "your-name.jpg": "/images/covers/your-name.jpg",
  "steins-gate.jpg": "/images/covers/steins-gate.jpg",
  "demon-slayer.jpg": "/images/covers/demon-slayer.jpg",
  "fmab.jpg": "/images/covers/fullmetal-alchemist-brotherhood.jpg",
  "kaguya.jpg": "/images/covers/kaguya-sama-love-is-war.jpg",
  "rezero.jpg": "/images/covers/re-zero.jpg",
  "re-zero.jpg": "/images/covers/re-zero.jpg",
  "jujutsu-kaisen.jpg": "/images/covers/jujutsu-kaisen.jpg",
  "frieren.jpg": "/images/covers/frieren-beyond-journeys-end.jpg",
  "spy-family.jpg": "/images/covers/spy-x-family.jpg",
  "spy-x-family.jpg": "/images/covers/spy-x-family.jpg",
};

export function resolveCoverImage(rawUrl: string | null | undefined): string {
  if (!rawUrl) {
    return "/images/placeholders/anime-cover.jpg";
  }

  const normalized = rawUrl.trim().toLowerCase();
  if (!normalized) {
    return "/images/placeholders/anime-cover.jpg";
  }

  const pathWithoutQuery = normalized.split("?")[0];
  const filename = pathWithoutQuery.split("/").pop() ?? "";
  if (filename && coverAliasMap[filename]) {
    return coverAliasMap[filename];
  }

  return rawUrl;
}

export function getYoutubeEmbedUrl(rawUrl: string): string | null {
  const value = rawUrl.trim();
  if (!value) {
    return null;
  }

  const youtubeMatch = value.match(
    /(?:youtube\.com\/watch\?v=|youtube\.com\/embed\/|youtu\.be\/)([a-zA-Z0-9_-]{6,})/,
  );

  if (!youtubeMatch) {
    return null;
  }

  return `https://www.youtube.com/embed/${youtubeMatch[1]}?rel=0&modestbranding=1`;
}

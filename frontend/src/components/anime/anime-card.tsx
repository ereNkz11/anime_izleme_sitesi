"use client";

import Link from "next/link";
import { useMemo, useState } from "react";

import { resolveCoverImage } from "@/services/media-utils";
import type { Anime } from "@/types/anime";

interface AnimeCardProps {
  anime: Anime;
}

export function AnimeCard({ anime }: AnimeCardProps) {
  const fallbackCover = "/images/placeholders/anime-cover.jpg";
  const initialCover = useMemo(() => resolveCoverImage(anime.cover_image_url), [anime.cover_image_url]);
  const [coverSrc, setCoverSrc] = useState(initialCover);

  return (
    <article className="group overflow-hidden rounded-2xl border border-slate-800 bg-slate-900/80 shadow-lg shadow-black/20 transition hover:-translate-y-1 hover:border-violet-500/50">
      {/* Anime görsel alanı kartın odak noktası olarak kullanılır. */}
      <div className="relative aspect-[3/4] overflow-hidden bg-slate-800">
        <img
          src={coverSrc}
          alt={anime.title}
          className="h-full w-full object-cover transition duration-500 group-hover:scale-105"
          onError={() => setCoverSrc(fallbackCover)}
        />
        <div className="absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/80 to-transparent p-4">
          <h3 className="line-clamp-2 text-lg font-semibold text-white">{anime.title}</h3>
          <p className="mt-1 text-xs text-slate-300">{anime.release_year ?? "Yıl bilinmiyor"}</p>
        </div>
      </div>

      <div className="space-y-3 p-4">
        <p className="line-clamp-2 text-sm text-slate-300">
          {anime.description ?? "Bu anime için açıklama bilgisi bulunmuyor."}
        </p>

        <div className="flex flex-wrap gap-2">
          {anime.genres.slice(0, 3).map((genre) => (
            <span
              key={genre.id}
              className="rounded-full border border-violet-500/40 bg-violet-500/10 px-2.5 py-1 text-xs text-violet-200"
            >
              {genre.name}
            </span>
          ))}
        </div>

        <Link
          href={`/anime/${anime.slug}`}
          className="inline-flex w-full items-center justify-center rounded-xl bg-violet-600 px-4 py-2 text-sm font-medium text-white transition hover:bg-violet-500"
        >
          Detaya Git
        </Link>
      </div>
    </article>
  );
}

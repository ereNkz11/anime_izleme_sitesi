import Link from "next/link";

import { resolveCoverImage } from "@/services/media-utils";
import type { Anime } from "@/types/anime";

interface HomeAnimeGridProps {
  animes: Anime[];
}

export function HomeAnimeGrid({ animes }: HomeAnimeGridProps) {
  if (animes.length === 0) {
    return (
      <div className="card-surface p-10 text-center text-slate-400">
        Sistemde gösterilecek anime bulunamadı.
      </div>
    );
  }

  return (
    <div className="grid grid-cols-2 gap-5 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5">
      {animes.map((anime, index) => (
        <article key={anime.id} data-aos="fade-up" data-aos-delay={index * 70} className="group">
          <Link href={`/anime/${anime.slug}`} className="block">
            <div className="relative aspect-[2/3] overflow-hidden rounded-2xl border border-slate-800 bg-slate-900 transition duration-300 group-hover:-translate-y-1 group-hover:border-violet-500/50">
              <img
                src={resolveCoverImage(anime.cover_image_url)}
                alt={anime.title}
                className="h-full w-full object-cover transition duration-500 group-hover:scale-110"
                onError={(event) => {
                  event.currentTarget.src = "/images/placeholders/anime-cover.jpg";
                }}
              />
              <div className="absolute inset-0 bg-gradient-to-t from-black/90 via-black/30 to-transparent opacity-80" />
              <div className="absolute inset-x-0 bottom-0 p-3">
                <h3 className="line-clamp-2 text-sm font-semibold text-white">{anime.title}</h3>
                <div className="mt-2 flex items-center gap-2 text-xs text-slate-300">
                  <span>{anime.release_year ?? "-"}</span>
                  <span className="h-1 w-1 rounded-full bg-slate-400" />
                  <span>{anime.age_rating ?? "Genel"}</span>
                </div>
              </div>
            </div>
          </Link>
        </article>
      ))}
    </div>
  );
}

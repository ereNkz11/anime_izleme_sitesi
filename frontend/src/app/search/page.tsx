"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useEffect, useState } from "react";

import { AnimeCard } from "@/components/anime/anime-card";
import { EmptyState, ErrorState, LoadingState } from "@/components/ui/state-messages";
import { animeService } from "@/services/anime-service";
import type { Anime } from "@/types/anime";

export default function SearchPage() {
  const searchParams = useSearchParams();
  const query = searchParams.get("q")?.trim() ?? "";
  const genreParam = Number(searchParams.get("genre") ?? 0);
  const genreId = Number.isNaN(genreParam) ? 0 : genreParam;

  const [animes, setAnimes] = useState<Anime[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchSearchResult = async () => {
      if (!query && !genreId) {
        setAnimes([]);
        return;
      }

      try {
        setLoading(true);
        setError(null);
        const response = await animeService.getAllAnime(1, 24, query || undefined, genreId || undefined);
        setAnimes(response.items);
      } catch (requestError) {
        setError(
          requestError instanceof Error
            ? requestError.message
            : "Arama sonuçları alınırken beklenmeyen bir hata oluştu.",
        );
      } finally {
        setLoading(false);
      }
    };

    fetchSearchResult();
  }, [query, genreId]);

  return (
    <section className="space-y-6">
      <div className="space-y-2">
        <h1 className="text-3xl font-bold text-white">Arama</h1>
        <p className="text-sm text-slate-400">
          {query
            ? `“${query}” için sonuçlar`
            : genreId
              ? `Kategori #${genreId} için sonuçlar`
              : "Arama yapmak için navbar üstünden bir kelime gir."}
        </p>
      </div>

      {!query && !genreId ? (
        <EmptyState
          title="Arama sorgusu yok"
          description="Örneğin “Fantasy” veya “Shingeki” yazarak arama yapabilirsin."
        />
      ) : null}

      {loading ? <LoadingState /> : null}
      {error ? <ErrorState title="Arama başarısız" description={error} /> : null}

      {!loading && !error && (query || genreId) && animes.length === 0 ? (
        <EmptyState
          title="Sonuç bulunamadı"
          description="Farklı bir anahtar kelime ile tekrar deneyebilirsin."
        />
      ) : null}

      {!loading && !error && animes.length > 0 ? (
        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
          {animes.map((anime) => (
            <AnimeCard key={anime.id} anime={anime} />
          ))}
        </div>
      ) : null}

      <Link href="/anime" className="inline-flex text-sm text-violet-300 hover:text-violet-200">
        Tüm anime listesine dön
      </Link>
    </section>
  );
}

"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { EmptyState, ErrorState, LoadingState } from "@/components/ui/state-messages";
import { animeService } from "@/services/anime-service";
import { authService } from "@/services/auth-service";
import { historyService } from "@/services/history-service";
import type { Episode } from "@/types/anime";
import type { WatchHistoryItem } from "@/types/common";

interface HistoryWithEpisode {
  history: WatchHistoryItem;
  episode: Episode | null;
}

export default function HistoryPage() {
  const [items, setItems] = useState<HistoryWithEpisode[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const isAuthenticated = authService.isAuthenticated();

  useEffect(() => {
    const fetchHistory = async () => {
      if (!isAuthenticated) {
        setLoading(false);
        return;
      }

      try {
        setLoading(true);
        setError(null);

        const historyItems = await historyService.getMyHistory();
        const withEpisode = await Promise.all(
          historyItems.map(async (historyItem) => {
            try {
              const episode = await animeService.getEpisodeById(historyItem.episode_id);
              return { history: historyItem, episode };
            } catch {
              return { history: historyItem, episode: null };
            }
          }),
        );

        setItems(withEpisode);
      } catch (requestError) {
        setError(
          requestError instanceof Error
            ? requestError.message
            : "İzleme geçmişi alınırken beklenmeyen bir hata oluştu.",
        );
      } finally {
        setLoading(false);
      }
    };

    fetchHistory();
  }, [isAuthenticated]);

  return (
    <section className="space-y-6">
      <div className="space-y-2">
        <h1 className="text-3xl font-bold text-white">İzleme Geçmişim</h1>
        <p className="text-sm text-slate-400">İzlediğin bölümlerin son durumunu buradan takip edebilirsin.</p>
      </div>

      {!isAuthenticated ? (
        <EmptyState
          title="Oturum açık değil"
          description="Geçmişi görmek için giriş yapman gerekiyor."
          action={
            <Link href="/login" className="btn-primary inline-flex">
              Giriş Yap
            </Link>
          }
        />
      ) : null}

      {loading ? <LoadingState /> : null}
      {error ? <ErrorState title="Geçmiş alınamadı" description={error} /> : null}

      {!loading && !error && isAuthenticated && items.length === 0 ? (
        <EmptyState
          title="Geçmiş boş"
          description="Bölüm izledikçe ilerleme kayıtların burada görünecek."
        />
      ) : null}

      {!loading && !error && items.length > 0 ? (
        <div className="space-y-3">
          {items.map((item) => (
            <article key={item.history.id} className="card-surface flex flex-wrap items-center justify-between gap-3 p-4">
              <div>
                <p className="text-sm font-medium text-white">
                  {item.episode
                    ? `Bölüm ${item.episode.episode_number}: ${item.episode.title}`
                    : `Bölüm #${item.history.episode_id}`}
                </p>
                <p className="mt-1 text-xs text-slate-400">
                  İzlenen süre: {item.history.watched_duration}s • Durum: {item.history.completed_flag ? "Tamamlandı" : "Devam ediyor"}
                </p>
              </div>

              <div className="flex items-center gap-3">
                <span className="text-xs text-slate-500">
                  {new Date(item.history.last_watched_at).toLocaleString("tr-TR")}
                </span>
                <Link href={`/watch/${item.history.episode_id}`} className="btn-secondary">
                  Devam Et
                </Link>
              </div>
            </article>
          ))}
        </div>
      ) : null}
    </section>
  );
}

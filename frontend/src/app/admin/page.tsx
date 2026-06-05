"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { ErrorState, LoadingState } from "@/components/ui/state-messages";
import { adminService } from "@/services/admin-service";
import type { AdminDashboard } from "@/types/admin";

export default function AdminDashboardPage() {
  const [dashboard, setDashboard] = useState<AdminDashboard | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchDashboard = async () => {
      try {
        setLoading(true);
        setError(null);
        const data = await adminService.getDashboard();
        setDashboard(data);
      } catch (requestError) {
        setError(requestError instanceof Error ? requestError.message : "Dashboard alınamadı.");
      } finally {
        setLoading(false);
      }
    };

    fetchDashboard();
  }, []);

  if (loading) {
    return <LoadingState title="Admin dashboard yükleniyor" />;
  }

  if (error) {
    return <ErrorState title="Dashboard hatası" description={error} />;
  }

  if (!dashboard) {
    return <ErrorState title="Dashboard verisi yok" description="Tekrar deneyin." />;
  }

  return (
    <section className="space-y-6">
      <h1 className="text-3xl font-bold text-white">Admin Dashboard</h1>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-5">
        <article className="card-surface p-4">
          <p className="text-xs text-slate-400">Toplam Kullanıcı</p>
          <p className="mt-2 text-2xl font-semibold text-white">{dashboard.total_users}</p>
        </article>
        <article className="card-surface p-4">
          <p className="text-xs text-slate-400">Toplam Anime</p>
          <p className="mt-2 text-2xl font-semibold text-white">{dashboard.total_animes}</p>
        </article>
        <article className="card-surface p-4">
          <p className="text-xs text-slate-400">Toplam Bölüm</p>
          <p className="mt-2 text-2xl font-semibold text-white">{dashboard.total_episodes}</p>
        </article>
        <article className="card-surface p-4">
          <p className="text-xs text-slate-400">Toplam Yorum</p>
          <p className="mt-2 text-2xl font-semibold text-white">{dashboard.total_comments}</p>
        </article>
        <article className="card-surface p-4">
          <p className="text-xs text-slate-400">Premium Kullanıcı</p>
          <p className="mt-2 text-2xl font-semibold text-white">{dashboard.premium_users}</p>
        </article>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-2">
        <article className="card-surface p-4">
          <p className="text-xs text-slate-400">Son 7 Gün Aktif İzleyici</p>
          <p className="mt-2 text-2xl font-semibold text-white">{dashboard.active_users_last_7_days}</p>
        </article>
        <article className="card-surface p-4">
          <p className="text-xs text-slate-400">Son 7 Gün Toplam İzleme (dk)</p>
          <p className="mt-2 text-2xl font-semibold text-white">{dashboard.watch_minutes_last_7_days}</p>
        </article>
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        <article className="card-surface p-5">
          <h2 className="text-lg font-semibold text-white">Günlük Yeni Kullanıcı (7 Gün)</h2>
          <div className="mt-4 space-y-2">
            {dashboard.daily_new_users.map((point) => (
              <div key={point.date} className="flex items-center justify-between rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm">
                <span className="text-slate-300">{point.date}</span>
                <span className="font-semibold text-white">{point.value}</span>
              </div>
            ))}
          </div>
        </article>

        <article className="card-surface p-5">
          <h2 className="text-lg font-semibold text-white">Günlük İzleme Süresi (dk / 7 Gün)</h2>
          <div className="mt-4 space-y-2">
            {dashboard.daily_watch_minutes.map((point) => (
              <div key={point.date} className="flex items-center justify-between rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm">
                <span className="text-slate-300">{point.date}</span>
                <span className="font-semibold text-white">{point.value}</span>
              </div>
            ))}
          </div>
        </article>
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        <article className="card-surface p-5">
          <h2 className="text-lg font-semibold text-white">En Çok Favorilenenler</h2>
          <div className="mt-4 space-y-3">
            {dashboard.top_favorited_animes.map((item) => (
              <Link key={item.anime_id} href={`/anime/${item.slug}`} className="block rounded-lg border border-slate-700 bg-slate-900 p-3">
                <p className="text-sm text-white">{item.title}</p>
                <p className="mt-1 text-xs text-slate-400">Favori: {item.favorite_count}</p>
              </Link>
            ))}
          </div>
        </article>

        <article className="card-surface p-5">
          <h2 className="text-lg font-semibold text-white">En Yüksek Puanlılar</h2>
          <div className="mt-4 space-y-3">
            {dashboard.top_rated_animes.map((item) => (
              <Link key={item.anime_id} href={`/anime/${item.slug}`} className="block rounded-lg border border-slate-700 bg-slate-900 p-3">
                <p className="text-sm text-white">{item.title}</p>
                <p className="mt-1 text-xs text-slate-400">
                  Ortalama: {item.average_rating.toFixed(2)} • Oy: {item.rating_count}
                </p>
              </Link>
            ))}
          </div>
        </article>
      </div>

      <article className="card-surface p-5">
        <h2 className="text-lg font-semibold text-white">En Çok Yorum Alanlar</h2>
        <div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {dashboard.top_reviewed_animes.map((item) => (
            <Link key={item.anime_id} href={`/anime/${item.slug}`} className="block rounded-lg border border-slate-700 bg-slate-900 p-3">
              <p className="text-sm text-white">{item.title}</p>
              <p className="mt-1 text-xs text-slate-400">Yorum: {item.review_count}</p>
            </Link>
          ))}
        </div>
      </article>
    </section>
  );
}

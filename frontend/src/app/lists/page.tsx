"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";

import { EmptyState, ErrorState, LoadingState } from "@/components/ui/state-messages";
import { animeService } from "@/services/anime-service";
import { authService } from "@/services/auth-service";
import { listService } from "@/services/list-service";
import type { Anime } from "@/types/anime";
import type { UserList } from "@/types/list";

export default function ListsPage() {
  const [lists, setLists] = useState<UserList[]>([]);
  const [animeOptions, setAnimeOptions] = useState<Anime[]>([]);
  const [newListName, setNewListName] = useState("");
  const [newListDescription, setNewListDescription] = useState("");
  const [selectedAnimeByList, setSelectedAnimeByList] = useState<Record<number, number>>({});
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const isAuthenticated = authService.isAuthenticated();

  const fetchData = async () => {
    if (!isAuthenticated) {
      setLoading(false);
      return;
    }

    try {
      setLoading(true);
      setError(null);

      const [myLists, animeResponse] = await Promise.all([
        listService.getMyLists(),
        animeService.getAllAnime(1, 200),
      ]);

      setLists(myLists);
      setAnimeOptions(animeResponse.items);
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "Listeler alınamadı.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [isAuthenticated]);

  const subtitle = useMemo(() => {
    if (!isAuthenticated) {
      return "Listelerini görmek için giriş yap.";
    }
    return `${lists.length} özel liste bulundu.`;
  }, [isAuthenticated, lists.length]);

  const handleCreateList = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const trimmedName = newListName.trim();
    if (!trimmedName) {
      setError("Liste adı zorunludur.");
      return;
    }

    try {
      setActionLoading(true);
      setError(null);
      await listService.createList({
        name: trimmedName,
        description: newListDescription.trim() || null,
      });
      setNewListName("");
      setNewListDescription("");
      await fetchData();
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "Liste oluşturulamadı.");
    } finally {
      setActionLoading(false);
    }
  };

  const handleDeleteList = async (listId: number) => {
    try {
      setActionLoading(true);
      setError(null);
      await listService.deleteList(listId);
      await fetchData();
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "Liste silinemedi.");
    } finally {
      setActionLoading(false);
    }
  };

  const handleAddAnime = async (listId: number) => {
    const animeId = selectedAnimeByList[listId];
    if (!animeId) {
      setError("Eklemek için bir anime seçin.");
      return;
    }

    try {
      setActionLoading(true);
      setError(null);
      await listService.addAnimeToList(listId, animeId);
      await fetchData();
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "Anime listeye eklenemedi.");
    } finally {
      setActionLoading(false);
    }
  };

  const handleRemoveItem = async (listId: number, itemId: number) => {
    try {
      setActionLoading(true);
      setError(null);
      await listService.removeItemFromList(listId, itemId);
      await fetchData();
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "Anime listeden kaldırılamadı.");
    } finally {
      setActionLoading(false);
    }
  };

  return (
    <section className="space-y-6">
      <div className="space-y-2">
        <h1 className="text-3xl font-bold text-white">Özel Listelerim</h1>
        <p className="text-sm text-slate-400">{subtitle}</p>
      </div>

      {!isAuthenticated ? (
        <EmptyState
          title="Oturum açık değil"
          description="Özel listelerine erişmek için giriş yapman gerekiyor."
          action={
            <Link href="/login" className="btn-primary inline-flex">
              Giriş Yap
            </Link>
          }
        />
      ) : null}

      {isAuthenticated ? (
        <article className="card-surface p-5">
          <h2 className="text-lg font-semibold text-white">Yeni Liste Oluştur</h2>
          <form onSubmit={handleCreateList} className="mt-4 grid gap-3 md:grid-cols-3">
            <input
              value={newListName}
              onChange={(event) => setNewListName(event.target.value)}
              placeholder="Örn: Sonra İzle"
              className="input-field"
              maxLength={120}
            />
            <input
              value={newListDescription}
              onChange={(event) => setNewListDescription(event.target.value)}
              placeholder="Açıklama (opsiyonel)"
              className="input-field"
              maxLength={300}
            />
            <button type="submit" className="btn-primary" disabled={actionLoading}>
              Liste Oluştur
            </button>
          </form>
        </article>
      ) : null}

      {loading ? <LoadingState /> : null}
      {error ? <ErrorState title="Liste hatası" description={error} /> : null}

      {!loading && !error && isAuthenticated && lists.length === 0 ? (
        <EmptyState title="Henüz özel listen yok" description="Yeni bir liste oluşturarak anime eklemeye başlayabilirsin." />
      ) : null}

      {!loading && !error && lists.length > 0 ? (
        <div className="space-y-4">
          {lists.map((list) => (
            <article key={list.id} className="card-surface p-5">
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div>
                  <h3 className="text-lg font-semibold text-white">{list.name}</h3>
                  {list.description ? <p className="mt-1 text-sm text-slate-400">{list.description}</p> : null}
                </div>
                <button
                  type="button"
                  onClick={() => handleDeleteList(list.id)}
                  className="btn-secondary"
                  disabled={actionLoading}
                >
                  Listeyi Sil
                </button>
              </div>

              <div className="mt-4 flex flex-wrap items-center gap-3">
                <select
                  value={selectedAnimeByList[list.id] || ""}
                  onChange={(event) =>
                    setSelectedAnimeByList((previous) => ({
                      ...previous,
                      [list.id]: Number(event.target.value),
                    }))
                  }
                  className="input-field min-w-[260px]"
                >
                  <option value="">Anime seç</option>
                  {animeOptions.map((anime) => (
                    <option key={anime.id} value={anime.id}>
                      {anime.title}
                    </option>
                  ))}
                </select>
                <button
                  type="button"
                  onClick={() => handleAddAnime(list.id)}
                  className="btn-primary"
                  disabled={actionLoading}
                >
                  Anime Ekle
                </button>
              </div>

              <div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                {list.items.map((item) => (
                  <div key={item.id} className="rounded-lg border border-slate-700 bg-slate-900 p-3">
                    <Link href={`/anime/${item.anime.slug}`} className="text-sm font-medium text-white hover:text-violet-300">
                      {item.anime.title}
                    </Link>
                    <button
                      type="button"
                      onClick={() => handleRemoveItem(list.id, item.id)}
                      className="mt-2 text-xs text-rose-300 hover:text-rose-200"
                      disabled={actionLoading}
                    >
                      Listeden kaldır
                    </button>
                  </div>
                ))}
              </div>
            </article>
          ))}
        </div>
      ) : null}
    </section>
  );
}

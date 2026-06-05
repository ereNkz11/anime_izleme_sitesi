"use client";

import { useEffect, useState } from "react";

import { EmptyState, ErrorState, LoadingState } from "@/components/ui/state-messages";
import { adminService } from "@/services/admin-service";
import type { AdminComment, AdminCommentStatus } from "@/types/admin";

const statusOptions: AdminCommentStatus[] = ["pending", "approved", "rejected"];

export default function AdminCommentsPage() {
  const [comments, setComments] = useState<AdminComment[]>([]);
  const [statuses, setStatuses] = useState<Record<number, AdminCommentStatus>>({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);

  const fetchComments = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await adminService.getComments();
      setComments(data);
      setStatuses(Object.fromEntries(data.map((comment) => [comment.id, comment.review_status])));
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "Yorumlar alınamadı.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchComments();
  }, []);

  const updateStatus = async (commentId: number) => {
    const status = statuses[commentId];
    if (!status) {
      setMessage("Yorum durumu seçimi zorunludur.");
      return;
    }

    try {
      setMessage(null);
      await adminService.updateCommentStatus(commentId, status);
      setMessage("Yorum durumu güncellendi.");
      await fetchComments();
    } catch (requestError) {
      setMessage(requestError instanceof Error ? requestError.message : "Durum güncellenemedi.");
    }
  };

  if (loading) {
    return <LoadingState title="Yorum yönetimi yükleniyor" />;
  }

  if (error) {
    return <ErrorState title="Yorum yönetimi hatası" description={error} />;
  }

  return (
    <section className="space-y-6">
      <h1 className="text-3xl font-bold text-white">Yorum Moderasyonu</h1>
      {message ? <p className="text-sm text-violet-300">{message}</p> : null}

      {comments.length === 0 ? (
        <EmptyState title="Yorum bulunamadı" description="Henüz moderasyon gerektiren yorum yok." />
      ) : (
        <div className="card-surface overflow-x-auto">
          <table className="min-w-full text-left text-sm">
            <thead className="border-b border-slate-800 text-slate-400">
              <tr>
                <th className="px-4 py-3">ID</th>
                <th className="px-4 py-3">Kullanıcı</th>
                <th className="px-4 py-3">Anime</th>
                <th className="px-4 py-3">Yorum</th>
                <th className="px-4 py-3">Durum</th>
                <th className="px-4 py-3">İşlem</th>
              </tr>
            </thead>
            <tbody>
              {comments.map((comment) => (
                <tr key={comment.id} className="border-b border-slate-800/70 align-top">
                  <td className="px-4 py-3 text-slate-200">{comment.id}</td>
                  <td className="px-4 py-3 text-slate-300">{comment.user_id}</td>
                  <td className="px-4 py-3 text-slate-300">{comment.anime_id}</td>
                  <td className="px-4 py-3 text-slate-200">{comment.comment}</td>
                  <td className="px-4 py-3">
                    <select
                      className="input-field"
                      value={statuses[comment.id] ?? comment.review_status}
                      onChange={(event) =>
                        setStatuses((prev) => ({
                          ...prev,
                          [comment.id]: event.target.value as AdminCommentStatus,
                        }))
                      }
                    >
                      {statusOptions.map((status) => (
                        <option key={status} value={status}>
                          {status}
                        </option>
                      ))}
                    </select>
                  </td>
                  <td className="px-4 py-3">
                    <button className="btn-secondary" type="button" onClick={() => updateStatus(comment.id)}>
                      Güncelle
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}

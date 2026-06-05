"use client";

import { useEffect, useState } from "react";

import { EmptyState, ErrorState, LoadingState } from "@/components/ui/state-messages";
import { adminService } from "@/services/admin-service";
import type { AdminSubscription } from "@/types/admin";

export default function AdminSubscriptionsPage() {
  const [subscriptions, setSubscriptions] = useState<AdminSubscription[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchSubscriptions = async () => {
      try {
        setLoading(true);
        setError(null);
        const data = await adminService.getSubscriptions();
        setSubscriptions(data);
      } catch (requestError) {
        setError(requestError instanceof Error ? requestError.message : "Abonelikler alınamadı.");
      } finally {
        setLoading(false);
      }
    };

    fetchSubscriptions();
  }, []);

  if (loading) {
    return <LoadingState title="Abonelikler yükleniyor" />;
  }

  if (error) {
    return <ErrorState title="Abonelik listesi hatası" description={error} />;
  }

  return (
    <section className="space-y-6">
      <h1 className="text-3xl font-bold text-white">Abonelik Kayıtları</h1>

      {subscriptions.length === 0 ? (
        <EmptyState title="Abonelik bulunamadı" description="Sistemde abonelik kaydı yok." />
      ) : (
        <div className="card-surface overflow-x-auto">
          <table className="min-w-full text-left text-sm">
            <thead className="border-b border-slate-800 text-slate-400">
              <tr>
                <th className="px-4 py-3">ID</th>
                <th className="px-4 py-3">Kullanıcı ID</th>
                <th className="px-4 py-3">E-posta</th>
                <th className="px-4 py-3">Plan</th>
                <th className="px-4 py-3">Başlangıç</th>
                <th className="px-4 py-3">Bitiş</th>
              </tr>
            </thead>
            <tbody>
              {subscriptions.map((subscription) => (
                <tr key={subscription.id} className="border-b border-slate-800/70">
                  <td className="px-4 py-3 text-slate-200">{subscription.id}</td>
                  <td className="px-4 py-3 text-slate-300">{subscription.user_id}</td>
                  <td className="px-4 py-3 text-slate-300">{subscription.user_email}</td>
                  <td className="px-4 py-3 text-slate-200">{subscription.plan_name}</td>
                  <td className="px-4 py-3 text-slate-300">
                    {new Date(subscription.start_date).toLocaleDateString("tr-TR")}
                  </td>
                  <td className="px-4 py-3 text-slate-300">
                    {new Date(subscription.end_date).toLocaleDateString("tr-TR")}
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

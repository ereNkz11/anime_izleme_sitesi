"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { EmptyState, ErrorState, LoadingState } from "@/components/ui/state-messages";
import { authService } from "@/services/auth-service";
import { subscriptionService } from "@/services/subscription-service";
import type { SubscriptionMe } from "@/types/common";

export default function SubscriptionPage() {
  const [subscription, setSubscription] = useState<SubscriptionMe | null>(null);
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);

  const isAuthenticated = authService.isAuthenticated();

  const fetchSubscription = async () => {
    if (!isAuthenticated) {
      setLoading(false);
      return;
    }

    try {
      setLoading(true);
      setError(null);
      const data = await subscriptionService.getMySubscription();
      setSubscription(data);
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Abonelik bilgisi alınırken beklenmeyen bir hata oluştu.",
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchSubscription();
  }, [isAuthenticated]);

  const handleMockBuy = async () => {
    try {
      setActionLoading(true);
      setMessage(null);
      await subscriptionService.mockBuySubscription();
      await fetchSubscription();
      setMessage("Premium abonelik başarıyla aktif edildi.");
    } catch (requestError) {
      setMessage(
        requestError instanceof Error
          ? requestError.message
          : "Abonelik işlemi sırasında hata oluştu.",
      );
    } finally {
      setActionLoading(false);
    }
  };

  return (
    <section className="mx-auto max-w-3xl space-y-6">
      <div className="space-y-2">
        <h1 className="text-3xl font-bold text-white">Abonelik</h1>
        <p className="text-sm text-slate-400">Premium içerik erişimini buradan yönetebilirsin.</p>
      </div>

      {!isAuthenticated ? (
        <EmptyState
          title="Oturum açık değil"
          description="Abonelik durumunu görmek için giriş yapman gerekiyor."
          action={
            <Link href="/login" className="btn-primary inline-flex">
              Giriş Yap
            </Link>
          }
        />
      ) : null}

      {loading ? <LoadingState /> : null}
      {error ? <ErrorState title="Abonelik bilgisi alınamadı" description={error} /> : null}

      {!loading && !error && isAuthenticated && subscription ? (
        <div className="card-surface space-y-4 p-6">
          <p className="text-sm text-slate-200">
            Durum: {subscription.has_active_subscription ? "Aktif Premium" : "Aktif abonelik yok"}
          </p>

          {subscription.subscription ? (
            <div className="grid gap-3 text-sm text-slate-300 sm:grid-cols-2">
              <div>
                <p className="text-xs uppercase text-slate-500">Plan</p>
                <p>{subscription.subscription.plan_name}</p>
              </div>
              <div>
                <p className="text-xs uppercase text-slate-500">Başlangıç</p>
                <p>{new Date(subscription.subscription.start_date).toLocaleDateString("tr-TR")}</p>
              </div>
              <div>
                <p className="text-xs uppercase text-slate-500">Bitiş</p>
                <p>{new Date(subscription.subscription.end_date).toLocaleDateString("tr-TR")}</p>
              </div>
            </div>
          ) : null}

          {!subscription.has_active_subscription ? (
            <button
              type="button"
              onClick={handleMockBuy}
              disabled={actionLoading}
              className="btn-primary"
            >
              Mock Premium Satın Al
            </button>
          ) : null}

          {message ? <p className="text-sm text-violet-300">{message}</p> : null}
        </div>
      ) : null}
    </section>
  );
}
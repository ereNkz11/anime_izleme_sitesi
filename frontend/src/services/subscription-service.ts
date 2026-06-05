import { apiRequest } from "@/services/api-client";
import type { Subscription, SubscriptionMe } from "@/types/common";

/**
 * Abonelik işlemlerini backend API ile haberleştiren servis katmanı.
 * Kullanıcının premium abonelik durumunu yönetir.
 */
export const subscriptionService = {
  /**
   * Giriş yapan kullanıcının abonelik durumunu alır.
   *
   * @returns {Promise<SubscriptionMe>} Abonelik bilgisi
   */
  async getMySubscription(): Promise<SubscriptionMe> {
    return apiRequest<SubscriptionMe>("/subscriptions/me", {
      method: "GET",
    });
  },

  /**
   * Test amaçlı abonelik satın alma işlemini simüle eder.
   * (Üretimde ödeme sistemi ile entegre edilecek)
   *
   * @returns {Promise<Subscription>} Satın alınan abonelik bilgisi
   */
  async mockBuySubscription(): Promise<Subscription> {
    return apiRequest<Subscription>("/subscriptions/mock-buy", {
      method: "POST",
    });
  },
};

import {
  apiRequest,
  clearAccessToken,
  getAccessToken,
  setAccessToken,
} from "@/services/api-client";
import type { AuthTokenResponse, LoginPayload, RegisterPayload } from "@/types/auth";
import type { User } from "@/types/user";

/**
 * Kimlik doğrulama işlemlerini backend API ile haberleştiren servis katmanı.
 * Giriş, kayıt, avatar güncellemesi ve oturum yönetimini sağlar.
 */
export const authService = {
  /**
   * Kullanıcı girişi yapar ve access token'ı kaydeder.
   *
   * @param {LoginPayload} payload - Email ve şifre
   * @returns {Promise<AuthTokenResponse>} Token ve kullanıcı bilgisi
   */
  async login(payload: LoginPayload): Promise<AuthTokenResponse> {
    const response = await apiRequest<AuthTokenResponse>("/auth/login", {
      method: "POST",
      body: payload,
      auth: false,
    });

    setAccessToken(response.access_token);
    return response;
  },

  /**
   * Yeni kullanıcı kaydı oluşturur.
   *
   * @param {RegisterPayload} payload - İsim, email ve şifre
   * @returns {Promise<User>} Oluşturulan kullanıcı bilgisi
   */
  async register(payload: RegisterPayload): Promise<User> {
    return apiRequest<User>("/auth/register", {
      method: "POST",
      body: payload,
      auth: false,
    });
  },

  /**
   * Giriş yapan kullanıcının profil bilgisini alır.
   *
   * @returns {Promise<User>} Kullanıcı profil bilgisi
   */
  async getCurrentUser(): Promise<User> {
    return apiRequest<User>("/users/me", {
      method: "GET",
    });
  },

  /**
   * Kullanıcının avatar URL'sini günceller.
   *
   * @param {string | null} avatarUrl - Yeni avatar URL'si veya null
   * @returns {Promise<User>} Güncellenmiş kullanıcı bilgisi
   */
  async updateAvatar(avatarUrl: string | null): Promise<User> {
    return apiRequest<User>("/users/me/avatar", {
      method: "PUT",
      body: { avatar_url: avatarUrl },
    });
  },

  /**
   * Kullanıcıyı çıkarır ve token'ı temizler.
   */
  logout(): void {
    clearAccessToken();
  },

  /**
   * Kullanıcının giriş yapıp yapmadığını kontrol eder.
   *
   * @returns {boolean} true eğer token varsa, false aksi takdirde
   */
  isAuthenticated(): boolean {
    return Boolean(getAccessToken());
  },
};

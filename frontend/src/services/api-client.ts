import type { ApiErrorResponse } from "@/types/common";

/** JWT token local storage anahtar değeri */
const TOKEN_KEY = "anime_platform_access_token";

/**
 * API isteği sırasında oluşan hataları temsil eden custom error sınıfı.
 *
 * @class ApiClientError
 * @extends {Error}
 * @property {number} status - HTTP durum kodu
 * @property {unknown} data - Hata detay verisi
 */
export class ApiClientError extends Error {
  status: number;
  data?: unknown;

  /**
   * ApiClientError sınıfının yapıcısı.
   *
   * @param {string} message - Hata mesajı
   * @param {number} status - HTTP durum kodu
   * @param {unknown} data - Hata detay verisi (opsiyonel)
   */
  constructor(message: string, status: number, data?: unknown) {
    super(message);
    this.name = "ApiClientError";
    this.status = status;
    this.data = data;
  }
}

/** Yetkisiz erişim durumunda çağrılacak handler fonksiyonu */
let onUnauthorizedHandler: (() => void) | null = null;

/**
 * Runtime ortamına göre API temel URL'sini döndürür.
 *
 * @returns {string} API temel URL'si
 */
function getApiBaseUrl(): string {
  const runtimeProcess = globalThis as {
    process?: { env?: Record<string, string | undefined> };
  };
  const baseUrl = runtimeProcess.process?.env?.NEXT_PUBLIC_API_BASE_URL;
  if (baseUrl) {
    return baseUrl;
  }

  if (isBrowser()) {
    return "/api/v1";
  }

  return runtimeProcess.process?.env?.NEXT_SERVER_API_BASE_URL ?? "http://localhost:8000/api/v1";
}

/**
 * Kodun tarayıcı ortamında mı çalıştığını kontrol eder.
 *
 * @returns {boolean} true eğer tarayıcıda, false eğer sunucu tarafında
 */
function isBrowser(): boolean {
  return typeof window !== "undefined";
}

/**
 * LocalStorage'dan JWT access token'ı alır.
 *
 * @returns {string | null} Access token veya null
 */
export function getAccessToken(): string | null {
  if (!isBrowser()) {
    return null;
  }
  return localStorage.getItem(TOKEN_KEY);
}

/**
 * JWT access token'ı LocalStorage'a kaydeder.
 *
 * @param {string} token - Kaydedilecek access token
 */
export function setAccessToken(token: string): void {
  if (!isBrowser()) {
    return;
  }
  localStorage.setItem(TOKEN_KEY, token);
}

/**
 * LocalStorage'dan JWT access token'ı siler.
 * Tipik olarak çıkış işleminde kullanılır.
 */
export function clearAccessToken(): void {
  if (!isBrowser()) {
    return;
  }
  localStorage.removeItem(TOKEN_KEY);
}

/**
 * 401 Unauthorized hatası oluştuğunda çağrılacak handler fonksiyonunu ayarlar.
 *
 * @param {(() => void) | null} handler - Çağrılacak handler fonksiyonu
 */
export function setOnUnauthorized(handler: (() => void) | null): void {
  onUnauthorizedHandler = handler;
}

/**
 * API isteği için seçenek arayüzü.
 *
 * @interface RequestOptions
 * @property {unknown} body - İstek gövdesi (opsiyonel)
 * @property {boolean} auth - JWT token eklensin mi? (varsayılan: true)
 */
interface RequestOptions extends Omit<RequestInit, "body"> {
  body?: unknown;
  auth?: boolean;
}

/**
 * API hata yanıtından okunabilir hata mesajı çıkarır.
 *
 * @param {unknown} responseData - API'den gelen hata yanıt verileri
 * @returns {string} Okunabilir hata mesajı
 */
function getReadableErrorMessage(responseData: unknown): string {
  if (typeof responseData === "string" && responseData.trim()) {
    return responseData;
  }

  const errorPayload = responseData as ApiErrorResponse & {
    detail?: unknown;
  };

  if (typeof errorPayload?.message === "string" && errorPayload.message.trim()) {
    return errorPayload.message;
  }

  if (typeof errorPayload?.detail === "string" && errorPayload.detail.trim()) {
    return errorPayload.detail;
  }

  if (Array.isArray(errorPayload?.detail) && errorPayload.detail.length > 0) {
    const firstDetail = errorPayload.detail[0] as { msg?: string };
    if (typeof firstDetail?.msg === "string" && firstDetail.msg.trim()) {
      return firstDetail.msg;
    }
    return "Doğrulama hatası oluştu.";
  }

  return "İstek sırasında beklenmeyen bir hata oluştu.";
}

/**
 * Tip güvenli API isteği gerçekleştirir ve yanıtı döndürür.
 *
 * @template T - Yanıt veri tipi
 * @param {string} path - API endpoint yolu
 * @param {RequestOptions} options - İstek seçenekleri
 * @returns {Promise<T>} API yanıtı
 * @throws {ApiClientError} İstek başarısız olursa
 */
export async function apiRequest<T>(
  path: string,
  options: RequestOptions = {},
): Promise<T> {
  const { body, auth = true, headers, ...restOptions } = options;

  const requestHeaders = new Headers(headers);
  requestHeaders.set("Accept", "application/json");

  if (body !== undefined) {
    requestHeaders.set("Content-Type", "application/json");
  }

  if (auth) {
    const token = getAccessToken();
    if (token) {
      requestHeaders.set("Authorization", `Bearer ${token}`);
    }
  }

  const response = await fetch(`${getApiBaseUrl()}${path}`, {
    ...restOptions,
    headers: requestHeaders,
    body: body !== undefined ? JSON.stringify(body) : undefined,
    cache: "no-store",
  });

  const contentType = response.headers.get("content-type") ?? "";
  const isJson = contentType.includes("application/json");
  const responseData: unknown = isJson ? await response.json() : await response.text();

  if (!response.ok) {
    if (response.status === 401) {
      clearAccessToken();
      onUnauthorizedHandler?.();
    }

    const errorMessage = getReadableErrorMessage(responseData);

    throw new ApiClientError(errorMessage, response.status, responseData);
  }

  return responseData as T;
}

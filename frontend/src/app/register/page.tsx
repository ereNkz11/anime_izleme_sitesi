"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";

import { authService } from "@/services/auth-service";

export default function RegisterPage() {
  const router = useRouter();

  const [name, setName] = useState("");
  const [surname, setSurname] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    try {
      setLoading(true);
      setError(null);
      await authService.register({ name, surname, email, password });
      await authService.login({ email, password });
      router.push("/");
      router.refresh();
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Kayıt sırasında beklenmeyen bir hata oluştu.",
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="mx-auto max-w-xl">
      <div className="card-surface p-6 sm:p-8">
        <div className="mb-6 space-y-2">
          <h1 className="text-3xl font-semibold text-white">Kayıt Ol</h1>
          <p className="text-sm text-slate-400">Yeni hesap oluştur ve anime dünyasına katıl.</p>
        </div>

        <form className="space-y-4" onSubmit={handleSubmit}>
          <div className="grid gap-4 sm:grid-cols-2">
            <div className="space-y-2">
              <label htmlFor="name" className="text-sm font-medium text-slate-200">
                Ad
              </label>
              <input
                id="name"
                name="name"
                type="text"
                required
                value={name}
                onChange={(event) => setName(event.target.value)}
                placeholder="Ad"
                className="input-field"
              />
            </div>

            <div className="space-y-2">
              <label htmlFor="surname" className="text-sm font-medium text-slate-200">
                Soyad
              </label>
              <input
                id="surname"
                name="surname"
                type="text"
                required
                value={surname}
                onChange={(event) => setSurname(event.target.value)}
                placeholder="Soyad"
                className="input-field"
              />
            </div>
          </div>

          <div className="space-y-2">
            <label htmlFor="registerEmail" className="text-sm font-medium text-slate-200">
              E-posta
            </label>
            <input
              id="registerEmail"
              name="registerEmail"
              type="email"
              required
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              placeholder="ornek@mail.com"
              className="input-field"
            />
          </div>

          <div className="space-y-2">
            <label htmlFor="registerPassword" className="text-sm font-medium text-slate-200">
              Şifre
            </label>
            <input
              id="registerPassword"
              name="registerPassword"
              type="password"
              required
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              placeholder="********"
              className="input-field"
            />
          </div>

          {error ? <p className="text-sm text-rose-300">{error}</p> : null}

          <button type="submit" disabled={loading} className="btn-primary w-full disabled:opacity-50">
            {loading ? "Hesap oluşturuluyor..." : "Hesap Oluştur"}
          </button>
        </form>

        <p className="mt-4 text-sm text-slate-400">
          Zaten hesabın var mı? <Link href="/login" className="text-violet-300">Giriş yap</Link>
        </p>
      </div>
    </section>
  );
}

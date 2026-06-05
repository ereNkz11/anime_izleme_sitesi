"use client";

import Link from "next/link";
import { useEffect, useState, type ChangeEvent } from "react";

import { ErrorState, LoadingState } from "@/components/ui/state-messages";
import { authService } from "@/services/auth-service";
import type { User } from "@/types/user";

export default function ProfilePage() {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [uploadingAvatar, setUploadingAvatar] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchProfile = async () => {
      if (!authService.isAuthenticated()) {
        setLoading(false);
        return;
      }

      try {
        setLoading(true);
        setError(null);
        const me = await authService.getCurrentUser();
        setUser(me);
      } catch (requestError) {
        setError(
          requestError instanceof Error
            ? requestError.message
            : "Profil bilgisi alınırken beklenmeyen bir hata oluştu.",
        );
      } finally {
        setLoading(false);
      }
    };

    fetchProfile();
  }, []);

  if (loading) {
    return <LoadingState />;
  }

  const handleAvatarUpload = async (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) {
      return;
    }

    const reader = new FileReader();
    reader.onloadend = async () => {
      try {
        setUploadingAvatar(true);
        setMessage(null);
        const raw = typeof reader.result === "string" ? reader.result : null;
        if (!raw) {
          setMessage("Avatar okunamadı.");
          return;
        }
        const updated = await authService.updateAvatar(raw);
        setUser(updated);
        setMessage("Avatar güncellendi.");
      } catch (requestError) {
        setMessage(requestError instanceof Error ? requestError.message : "Avatar güncellenemedi.");
      } finally {
        setUploadingAvatar(false);
      }
    };
    reader.readAsDataURL(file);
  };

  if (error) {
    return <ErrorState title="Profil yüklenemedi" description={error} />;
  }

  if (!user) {
    return (
      <section className="mx-auto max-w-xl rounded-2xl border border-slate-800 bg-slate-900/70 p-6 text-center">
        <h1 className="text-2xl font-semibold text-white">Profil</h1>
        <p className="mt-3 text-sm text-slate-400">
          Profil bilgilerini görmek için <Link href="/login" className="text-violet-300">giriş yap</Link>.
        </p>
      </section>
    );
  }

  return (
    <section className="mx-auto max-w-2xl space-y-6">
      <h1 className="text-3xl font-bold text-white">Profil</h1>

      <div className="card-surface flex flex-wrap items-center gap-4 p-6">
        <img
          src={user.avatar_url || "/images/placeholders/anime-cover.jpg"}
          alt="Avatar"
          className="h-16 w-16 rounded-full object-cover"
        />
        <label className="btn-secondary cursor-pointer">
          {uploadingAvatar ? "Yükleniyor..." : "Avatar Yükle"}
          <input type="file" accept="image/*" className="hidden" onChange={handleAvatarUpload} disabled={uploadingAvatar} />
        </label>
        {message ? <p className="text-sm text-violet-300">{message}</p> : null}
      </div>

      <div className="card-surface grid gap-4 p-6 sm:grid-cols-2">
        <div>
          <p className="text-xs uppercase text-slate-500">Kullanıcı ID</p>
          <p className="mt-1 text-sm text-slate-200">{user.id}</p>
        </div>
        <div>
          <p className="text-xs uppercase text-slate-500">Ad</p>
          <p className="mt-1 text-sm text-slate-200">{user.name}</p>
        </div>
        <div>
          <p className="text-xs uppercase text-slate-500">Soyad</p>
          <p className="mt-1 text-sm text-slate-200">{user.surname}</p>
        </div>
        <div>
          <p className="text-xs uppercase text-slate-500">E-posta</p>
          <p className="mt-1 text-sm text-slate-200">{user.email}</p>
        </div>
        <div>
          <p className="text-xs uppercase text-slate-500">Rol</p>
          <p className="mt-1 text-sm text-slate-200">{user.role.name}</p>
        </div>
        <div>
          <p className="text-xs uppercase text-slate-500">Durum</p>
          <p className="mt-1 text-sm text-slate-200">{user.account_status}</p>
        </div>
        <div>
          <p className="text-xs uppercase text-slate-500">Kayıt</p>
          <p className="mt-1 text-sm text-slate-200">
            {new Date(user.created_at).toLocaleDateString("tr-TR")}
          </p>
        </div>
      </div>
    </section>
  );
}

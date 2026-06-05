"use client";

import { useEffect, useState } from "react";

import { EmptyState, ErrorState, LoadingState } from "@/components/ui/state-messages";
import { adminService } from "@/services/admin-service";
import type { AdminAccountStatus, AdminRoleName, AdminUser } from "@/types/admin";

const roleOptions: AdminRoleName[] = ["member", "content_manager", "admin"];
const statusOptions: AdminAccountStatus[] = ["active", "inactive", "banned"];

export default function AdminUsersPage() {
  const [users, setUsers] = useState<AdminUser[]>([]);
  const [roles, setRoles] = useState<Record<number, AdminRoleName>>({});
  const [statuses, setStatuses] = useState<Record<number, AdminAccountStatus>>({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);

  const fetchUsers = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await adminService.getUsers();
      setUsers(data);
      setRoles(Object.fromEntries(data.map((user) => [user.id, user.role])));
      setStatuses(Object.fromEntries(data.map((user) => [user.id, user.account_status])));
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "Kullanıcılar alınamadı.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchUsers();
  }, []);

  const updateRole = async (userId: number) => {
    const roleName = roles[userId];
    if (!roleName) {
      setMessage("Rol seçimi zorunludur.");
      return;
    }

    try {
      setMessage(null);
      await adminService.updateUserRole(userId, roleName);
      setMessage("Kullanıcı rolü güncellendi.");
      await fetchUsers();
    } catch (requestError) {
      setMessage(requestError instanceof Error ? requestError.message : "Rol güncellenemedi.");
    }
  };

  const updateStatus = async (userId: number) => {
    const accountStatus = statuses[userId];
    if (!accountStatus) {
      setMessage("Durum seçimi zorunludur.");
      return;
    }

    try {
      setMessage(null);
      await adminService.updateUserStatus(userId, accountStatus);
      setMessage("Kullanıcı durumu güncellendi.");
      await fetchUsers();
    } catch (requestError) {
      setMessage(requestError instanceof Error ? requestError.message : "Durum güncellenemedi.");
    }
  };

  const deleteUser = async (userId: number) => {
    try {
      setMessage(null);
      await adminService.deleteUser(userId);
      setMessage("Kullanıcı silindi.");
      await fetchUsers();
    } catch (requestError) {
      setMessage(requestError instanceof Error ? requestError.message : "Kullanıcı silinemedi.");
    }
  };

  if (loading) {
    return <LoadingState title="Kullanıcılar yükleniyor" />;
  }

  if (error) {
    return <ErrorState title="Kullanıcı listesi hatası" description={error} />;
  }

  return (
    <section className="space-y-6">
      <h1 className="text-3xl font-bold text-white">Kullanıcı Yönetimi</h1>
      {message ? <p className="text-sm text-violet-300">{message}</p> : null}

      {users.length === 0 ? (
        <EmptyState title="Kullanıcı bulunamadı" description="Sistemde kullanıcı kaydı yok." />
      ) : (
        <div className="card-surface overflow-x-auto">
          <table className="min-w-full text-left text-sm">
            <thead className="border-b border-slate-800 text-slate-400">
              <tr>
                <th className="px-4 py-3">ID</th>
                <th className="px-4 py-3">Ad Soyad</th>
                <th className="px-4 py-3">E-posta</th>
                <th className="px-4 py-3">Rol</th>
                <th className="px-4 py-3">Durum</th>
                <th className="px-4 py-3">İşlemler</th>
              </tr>
            </thead>
            <tbody>
              {users.map((user) => (
                <tr key={user.id} className="border-b border-slate-800/70">
                  <td className="px-4 py-3 text-slate-200">{user.id}</td>
                  <td className="px-4 py-3 text-slate-200">{user.name} {user.surname}</td>
                  <td className="px-4 py-3 text-slate-300">{user.email}</td>
                  <td className="px-4 py-3">
                    <div className="flex gap-2">
                      <select
                        className="input-field max-w-[170px]"
                        value={roles[user.id] ?? user.role}
                        onChange={(event) =>
                          setRoles((prev) => ({ ...prev, [user.id]: event.target.value as AdminRoleName }))
                        }
                      >
                        {roleOptions.map((role) => (
                          <option key={role} value={role}>
                            {role}
                          </option>
                        ))}
                      </select>
                      <button className="btn-secondary" onClick={() => updateRole(user.id)} type="button">
                        Kaydet
                      </button>
                    </div>
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex gap-2">
                      <select
                        className="input-field max-w-[170px]"
                        value={statuses[user.id] ?? user.account_status}
                        onChange={(event) =>
                          setStatuses((prev) => ({
                            ...prev,
                            [user.id]: event.target.value as AdminAccountStatus,
                          }))
                        }
                      >
                        {statusOptions.map((status) => (
                          <option key={status} value={status}>
                            {status}
                          </option>
                        ))}
                      </select>
                      <button className="btn-secondary" onClick={() => updateStatus(user.id)} type="button">
                        Kaydet
                      </button>
                    </div>
                  </td>
                  <td className="px-4 py-3">
                    <button className="btn-secondary" onClick={() => deleteUser(user.id)} type="button">
                      Sil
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

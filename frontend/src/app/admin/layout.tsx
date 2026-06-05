"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState, type ReactNode } from "react";

import { LoadingState } from "@/components/ui/state-messages";
import { authService } from "@/services/auth-service";
import type { UserRoleName } from "@/types/user";

const adminOnlyNavItems = [
  { href: "/admin", label: "Dashboard" },
  { href: "/admin/users", label: "Kullanıcılar" },
  { href: "/admin/subscriptions", label: "Abonelik" },
];

const managerNavItems = [
  { href: "/admin/anime", label: "Anime" },
  { href: "/admin/seasons", label: "Sezon" },
  { href: "/admin/episodes", label: "Bölüm" },
  { href: "/admin/comments", label: "Yorum" },
];

const managerAllowedPaths = new Set([
  "/admin/anime",
  "/admin/seasons",
  "/admin/episodes",
  "/admin/comments",
]);

export default function AdminLayout({ children }: { children: ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();

  const [checking, setChecking] = useState(true);
  const [role, setRole] = useState<UserRoleName | null>(null);

  useEffect(() => {
    const checkAdminAccess = async () => {
      if (!authService.isAuthenticated()) {
        router.replace("/login");
        return;
      }

      try {
        const currentUser = await authService.getCurrentUser();
        setRole(currentUser.role.name);

        if (currentUser.role.name !== "admin" && currentUser.role.name !== "content_manager") {
          router.replace("/");
          return;
        }

        if (currentUser.role.name === "content_manager" && !managerAllowedPaths.has(pathname)) {
          router.replace("/admin/anime");
          return;
        }
      } catch {
        router.replace("/login");
        return;
      } finally {
        setChecking(false);
      }
    };

    setChecking(true);
    checkAdminAccess();
  }, [pathname, router]);

  if (checking) {
    return <LoadingState title="Admin erişimi kontrol ediliyor" />;
  }

  return (
    <section className="space-y-6">
      <nav className="card-surface overflow-x-auto p-3">
        <ul className="flex min-w-max gap-2">
          {(role === "admin" ? [...adminOnlyNavItems, ...managerNavItems] : managerNavItems).map((item) => {
            const isActive = pathname === item.href;
            return (
              <li key={item.href}>
                <Link
                  href={item.href}
                  className={`inline-flex rounded-lg px-3 py-2 text-sm transition ${
                    isActive
                      ? "bg-violet-600 text-white"
                      : "border border-slate-700 bg-slate-900 text-slate-200 hover:bg-slate-800"
                  }`}
                >
                  {item.label}
                </Link>
              </li>
            );
          })}
        </ul>
      </nav>

      {children}
    </section>
  );
}

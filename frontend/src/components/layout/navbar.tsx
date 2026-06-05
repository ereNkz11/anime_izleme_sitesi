"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { authService } from "@/services/auth-service";
import type { User } from "@/types/user";

const mainItems = [
  { href: "/", label: "Ana Sayfa" },
  { href: "/anime", label: "Keşfet" },
];

const memberItems = [
  { href: "/favorites", label: "Favoriler" },
  { href: "/lists", label: "Listelerim" },
  { href: "/history", label: "Geçmiş" },
  { href: "/profile", label: "Profil" },
];

export function Navbar() {
  const router = useRouter();
  const pathname = usePathname();

  const [query, setQuery] = useState("");
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [currentUser, setCurrentUser] = useState<User | null>(null);
  const [showLogo, setShowLogo] = useState(true);
  const [theme, setTheme] = useState<"light" | "dark">("dark");

  const isManagerOrAdmin = currentUser?.role.name === "admin" || currentUser?.role.name === "content_manager";
  const navItems = isAuthenticated ? [...mainItems, ...memberItems] : mainItems;

  useEffect(() => {
    const savedTheme = window.localStorage.getItem("theme");
    const resolvedTheme = savedTheme === "light" ? "light" : "dark";
    setTheme(resolvedTheme);
    document.documentElement.classList.toggle("dark", resolvedTheme === "dark");

    setIsAuthenticated(authService.isAuthenticated());
    if (authService.isAuthenticated()) {
      authService.getCurrentUser().then(setCurrentUser).catch(() => setCurrentUser(null));
    } else {
      setCurrentUser(null);
    }

    const handleStorage = () => {
      setIsAuthenticated(authService.isAuthenticated());
    };

    window.addEventListener("storage", handleStorage);
    return () => window.removeEventListener("storage", handleStorage);
  }, [pathname]);

  const handleSearch = (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const search = query.trim();
    if (!search) {
      router.push("/search");
      return;
    }
    router.push(`/search?q=${encodeURIComponent(search)}`);
  };

  const toggleTheme = () => {
    const nextTheme = theme === "dark" ? "light" : "dark";
    setTheme(nextTheme);
    window.localStorage.setItem("theme", nextTheme);
    document.documentElement.classList.toggle("dark", nextTheme === "dark");
  };

  return (
    <header className="fixed top-0 left-0 right-0 z-50 border-b border-white/5 bg-black/55 backdrop-blur-xl">
      <div className="page-container py-3">
        <div className="flex flex-row items-center justify-between gap-4">
          <div className="flex flex-row items-center gap-5">
            <Link href="/" className="flex items-center gap-3 text-xl font-semibold tracking-tight text-white">
              {showLogo ? (
                <img
                  src="/images/logo/site-logo.png"
                  alt="KUROHI logosu"
                  className="h-16 w-auto object-contain drop-shadow-[0_0_12px_rgba(139,92,246,0.6)]"
                  onError={() => setShowLogo(false)}
                />
              ) : null}
            </Link>

            <nav>
              <ul className="flex items-center gap-1">
                {navItems.map((item) => (
                  <li key={item.href}>
                    <Link
                      href={item.href}
                      className="nav-glow-item"
                    >
                      {item.label}
                    </Link>
                  </li>
                ))}
              </ul>
            </nav>
          </div>

          <div className="flex flex-row items-center gap-2">
            <button
              type="button"
              onClick={toggleTheme}
              className="btn-secondary h-10 gap-2 px-3"
              aria-label={theme === "dark" ? "Açık temaya geç" : "Koyu temaya geç"}
              title={theme === "dark" ? "Açık temaya geç" : "Koyu temaya geç"}
            >
              <span aria-hidden>{theme === "dark" ? "☀" : "🌙"}</span>
              <span className="hidden sm:inline">Tema</span>
            </button>

            <form onSubmit={handleSearch} className="flex items-center gap-2">
              <input
                value={query}
                onChange={(event) => setQuery(event.target.value)}
                placeholder="Anime ara..."
                className="input-field h-10 min-w-[180px]"
              />
              <button type="submit" className="btn-secondary h-10">
                <i className="fa-solid fa-magnifying-glass" />
              </button>
            </form>

            <Link href="/subscription" className="btn-secondary">
              <i className="fa-solid fa-crown mr-2" /> Premium
            </Link>

            {isManagerOrAdmin ? (
              <Link href="/admin" className="btn-secondary">
                Yönetim
              </Link>
            ) : null}

            {isAuthenticated ? (
              <button
                type="button"
                onClick={() => {
                  authService.logout();
                  setIsAuthenticated(false);
                  router.push("/login");
                  router.refresh();
                }}
                className="btn-primary"
              >
                Çıkış
              </button>
            ) : (
              <div className="flex items-center gap-2">
                <Link href="/login" className="btn-secondary">
                  Giriş
                </Link>
                <Link href="/register" className="btn-primary">
                  Kayıt
                </Link>
              </div>
            )}
          </div>
        </div>
      </div>
    </header>
  );
}

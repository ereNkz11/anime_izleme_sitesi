"use client";

import Link from "next/link";
import { useEffect } from "react";

import { resolveCoverImage } from "@/services/media-utils";
import type { Anime } from "@/types/anime";

interface HomeHeroProps {
  items: Anime[];
  onOpenLogin: () => void;
  isAuthenticated: boolean;
}

export function HomeHero({ items, onOpenLogin, isAuthenticated }: HomeHeroProps) {
  useEffect(() => {
    const initEffects = () => {
      const swiperCtor = (window as { Swiper?: new (...args: unknown[]) => { destroy: () => void } })
        .Swiper;
      const aos = (window as { AOS?: { init: (options?: Record<string, unknown>) => void } }).AOS;

      if (!swiperCtor) {
        return null;
      }

      const swiper = new swiperCtor(".aniwach-hero-swiper", {
        loop: items.length > 1,
        effect: "fade",
        autoplay: {
          delay: 6000,
          disableOnInteraction: false,
        },
        pagination: {
          el: ".aniwach-hero-pagination",
          clickable: true,
        },
      });

      if (aos) {
        aos.init({
          duration: 700,
          once: true,
        });
      }

      return swiper;
    };

    const created = initEffects();
    if (created) {
      return () => {
        created.destroy();
      };
    }

    const intervalId = window.setInterval(() => {
      const newSwiper = initEffects();
      if (newSwiper) {
        window.clearInterval(intervalId);
      }
    }, 200);

    return () => {
      window.clearInterval(intervalId);
    };
  }, [items]);

  if (items.length === 0) {
    return (
      <section className="card-surface overflow-hidden" data-aos="fade-up">
        <div className="grid gap-6 p-8 lg:grid-cols-[1.15fr_0.85fr] lg:items-center">
          <div className="space-y-4">
            <span className="inline-flex rounded-full border border-violet-500/30 bg-violet-500/10 px-4 py-1 text-xs font-semibold text-violet-200">
              KUROHI Showcase
            </span>
            <h1 className="text-4xl font-black leading-tight text-white sm:text-5xl">KUROHI</h1>
            <p className="max-w-2xl text-sm text-slate-300 sm:text-base">
              Favori animelerini keşfet, premium bölümlere eriş ve izleme geçmişini tek panelden yönet.
            </p>
            <div className="flex flex-wrap gap-3">
              <Link href="/anime" className="btn-primary">
                Anime Keşfet
              </Link>
              <Link href="/subscription" className="btn-secondary">
                Premium
              </Link>
              {!isAuthenticated ? (
                <button type="button" onClick={onOpenLogin} className="btn-secondary">
                  Giriş Yap
                </button>
              ) : null}
            </div>
          </div>
          <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6 text-sm text-slate-300">
            Kütüphanede gösterilecek anime henüz bulunamadı.
          </div>
        </div>
      </section>
    );
  }

  return (
    <section className="relative overflow-hidden rounded-3xl border border-slate-800 bg-slate-950" data-aos="fade-up">
      <div className="aniwach-hero-swiper h-[70vh] min-h-[420px] w-full">
        <div className="swiper-wrapper">
          {items.map((anime) => (
            <div key={anime.id} className="swiper-slide relative">
              <img
                src={resolveCoverImage(anime.cover_image_url)}
                alt={anime.title}
                className="h-full w-full object-cover opacity-45"
                onError={(event) => {
                  event.currentTarget.src = "/images/placeholders/anime-cover.jpg";
                }}
              />
              <div className="absolute inset-0 bg-gradient-to-r from-background via-background/85 to-transparent" />
              <div className="absolute inset-0 bg-gradient-to-t from-background to-transparent" />

              <div className="absolute inset-0 z-10 flex items-center px-6 py-10 sm:px-10 lg:px-16">
                <div className="max-w-3xl space-y-5">
                  <span className="inline-flex rounded-md bg-violet-600 px-3 py-1 text-xs font-semibold text-white">
                    KUROHI Öne Çıkan
                  </span>
                  <h1 className="text-4xl font-black leading-tight text-white sm:text-5xl lg:text-6xl">
                    {anime.title}
                  </h1>
                  <div className="flex flex-wrap items-center gap-3 text-sm text-slate-300">
                    <span>{anime.release_year ?? "Yıl bilinmiyor"}</span>
                    <span className="rounded border border-slate-500 px-2 py-0.5 text-xs">
                      {anime.age_rating ?? "Genel"}
                    </span>
                    <span className="rounded bg-slate-800 px-2 py-0.5 text-xs">KUROHI</span>
                  </div>
                  <p className="max-w-2xl text-sm leading-7 text-slate-200 sm:text-base">
                    {anime.description ?? "Bu anime için açıklama bilgisi henüz eklenmedi."}
                  </p>
                  <div className="flex flex-wrap gap-3">
                    <Link href={`/anime/${anime.slug}`} className="btn-primary">
                      <i className="fa-solid fa-play mr-2" /> İzlemeye Başla
                    </Link>
                    <Link href="/subscription" className="btn-secondary">
                      Premium&apos;a Geç
                    </Link>
                    {!isAuthenticated ? (
                      <button type="button" onClick={onOpenLogin} className="btn-secondary">
                        Giriş Yap
                      </button>
                    ) : null}
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
      <div className="aniwach-hero-pagination absolute bottom-6 left-6 z-20" />
    </section>
  );
}

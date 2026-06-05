"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useRef, useState } from "react";

import { ErrorState, LoadingState } from "@/components/ui/state-messages";
import { animeService } from "@/services/anime-service";
import { authService } from "@/services/auth-service";
import { historyService } from "@/services/history-service";
import { getYoutubeEmbedUrl } from "@/services/media-utils";
import { subscriptionService } from "@/services/subscription-service";
import type { Episode } from "@/types/anime";

declare global {
  interface Window {
    YT?: any;
    onYouTubeIframeAPIReady?: () => void;
    __ytReadyCallbacks?: Array<() => void>;
  }
}

let youtubeApiLoaderPromise: Promise<void> | null = null;

function loadYoutubeIframeApi(): Promise<void> {
  if (typeof window === "undefined") {
    return Promise.resolve();
  }

  if (window.YT?.Player) {
    return Promise.resolve();
  }

  if (!youtubeApiLoaderPromise) {
    youtubeApiLoaderPromise = new Promise<void>((resolve) => {
      if (!window.__ytReadyCallbacks) {
        window.__ytReadyCallbacks = [];
      }
      window.__ytReadyCallbacks.push(resolve);

      const existingScript = document.querySelector('script[src="https://www.youtube.com/iframe_api"]');
      if (!existingScript) {
        const script = document.createElement("script");
        script.src = "https://www.youtube.com/iframe_api";
        document.head.appendChild(script);
      }

      const previousHandler = window.onYouTubeIframeAPIReady;
      window.onYouTubeIframeAPIReady = () => {
        previousHandler?.();
        const callbacks = window.__ytReadyCallbacks ?? [];
        window.__ytReadyCallbacks = [];
        callbacks.forEach((cb) => cb());
      };
    });
  }

  return youtubeApiLoaderPromise;
}

export default function WatchEpisodePage() {
  const params = useParams<{ episodeId: string }>();
  const episodeId = Number(params?.episodeId);

  const [episode, setEpisode] = useState<Episode | null>(null);
  const [hasSubscription, setHasSubscription] = useState(false);
  const [duration, setDuration] = useState(0);
  const [completed, setCompleted] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [videoError, setVideoError] = useState(false);
  const [useDirectVideoSource, setUseDirectVideoSource] = useState(false);
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const lastPersistedDurationRef = useRef(0);
  const isPersistingRef = useRef(false);
  // YouTube IFrame Player API
  const ytPlayerRef = useRef<any>(null);
  const ytIntervalRef = useRef<number | null>(null);
  const completedRef = useRef(false);

  const isAuthenticated = authService.isAuthenticated();

  useEffect(() => {
    const fetchEpisode = async () => {
      try {
        setLoading(true);
        setError(null);

        const episodeData = await animeService.getEpisodeById(episodeId);
        setEpisode(episodeData);

        if (isAuthenticated) {
          const subscription = await subscriptionService.getMySubscription();
          setHasSubscription(subscription.has_active_subscription);

          try {
            const history = await historyService.getEpisodeHistory(episodeData.id);
            setDuration(history.watched_duration);
            setCompleted(history.completed_flag);
          } catch {
            setDuration(0);
            setCompleted(false);
          }
        }
      } catch (requestError) {
        setError(
          requestError instanceof Error
            ? requestError.message
            : "Bölüm bilgisi alınırken beklenmeyen bir hata oluştu.",
        );
      } finally {
        setLoading(false);
      }
    };

    if (Number.isNaN(episodeId)) {
      setLoading(false);
      setError("Geçersiz bölüm kimliği.");
      return;
    }

    fetchEpisode();
  }, [episodeId, isAuthenticated]);

  // completedRef'i state ile senkronize tut (interval closure'larında stale olmamasi icin)
  useEffect(() => {
    completedRef.current = completed;
  }, [completed]);

  const canWatch = episode ? isAuthenticated && (!episode.is_premium || hasSubscription) : false;
  const youtubeEmbedUrl = episode ? getYoutubeEmbedUrl(episode.video_url) : null;
  const youtubePlayerContainerId = episode ? `yt-player-container-${episode.id}` : "yt-player-container";
  const streamUrl = episode ? `/api/v1/episodes/${episode.id}/stream` : "";
  const resolvedVideoSrc = useDirectVideoSource && episode ? episode.video_url : streamUrl;

  useEffect(() => {
    setUseDirectVideoSource(false);
    setVideoError(false);
  }, [episode?.id]);

  const saveProgress = async (payloadDuration: number, payloadCompleted: boolean, silent = false) => {
    if (!episode || !isAuthenticated) {
      return;
    }

    if (isPersistingRef.current) {
      return;
    }

    try {
      isPersistingRef.current = true;
      if (!silent) {
        setActionLoading(true);
        setMessage(null);
      }
      await historyService.sendEpisodeProgress(episode.id, {
        watched_duration: payloadDuration,
        completed_flag: payloadCompleted,
      });
      lastPersistedDurationRef.current = payloadDuration;
      if (!silent) {
        setMessage("İzleme geçmişi güncellendi.");
      }
    } catch (requestError) {
      if (!silent) {
        setMessage(
          requestError instanceof Error
            ? requestError.message
            : "İzleme geçmişi güncellenirken hata oluştu.",
        );
      }
    } finally {
      isPersistingRef.current = false;
      if (!silent) {
        setActionLoading(false);
      }
    }
  };

  const handleTimeUpdate = async () => {
    if (!episode || !videoRef.current) {
      return;
    }

    const current = Math.floor(videoRef.current.currentTime);
    const totalDuration = Math.max(episode.duration_seconds, Math.floor(videoRef.current.duration || 0));
    const clampedCurrent = Math.min(current, totalDuration || current);
    setDuration(clampedCurrent);

    const autoCompleted = totalDuration > 0 && clampedCurrent >= Math.max(totalDuration - 3, 1);
    if (autoCompleted && !completed) {
      setCompleted(true);
    }

    const delta = Math.abs(clampedCurrent - lastPersistedDurationRef.current);
    if (delta >= 10 || autoCompleted) {
      await saveProgress(clampedCurrent, autoCompleted || completed, true);
    }
  };

  const handleVideoEnded = async () => {
    if (!episode) {
      return;
    }
    setCompleted(true);
    setDuration(episode.duration_seconds);
    await saveProgress(episode.duration_seconds, true, false);
  };

  useEffect(() => {
    if (!episode || !canWatch || youtubeEmbedUrl || !videoRef.current) {
      return;
    }

    const interval = window.setInterval(() => {
      const current = Math.floor(videoRef.current?.currentTime ?? 0);
      if (current > 0 && current !== duration) {
        setDuration(current);
      }
    }, 1000);

    return () => window.clearInterval(interval);
  }, [episode, canWatch, youtubeEmbedUrl, duration]);

  // YouTube IFrame Player API ile süre takibi
  useEffect(() => {
    if (!youtubeEmbedUrl || !canWatch || !episode) {
      return;
    }

    const videoIdMatch = youtubeEmbedUrl.match(/\/embed\/([a-zA-Z0-9_-]+)/);
    const videoId = videoIdMatch?.[1];
    if (!videoId) {
      return;
    }

    let isCancelled = false;

    const pushProgress = (silent = true, ended = false) => {
      if (!ytPlayerRef.current) {
        return;
      }

      const current = Math.floor(ytPlayerRef.current.getCurrentTime?.() ?? 0);
      const totalDuration = Math.max(
        episode.duration_seconds,
        Math.floor(ytPlayerRef.current.getDuration?.() || 0),
      );

      setDuration(current);

      const autoCompleted = ended || (totalDuration > 0 && current >= Math.max(totalDuration - 3, 1));
      if (autoCompleted && !completedRef.current) {
        setCompleted(true);
      }

      const delta = Math.abs(current - lastPersistedDurationRef.current);
      if (delta >= 10 || autoCompleted) {
        saveProgress(current, autoCompleted || completedRef.current, silent).catch(() => undefined);
      }
    };

    const startHeartbeat = () => {
      if (ytIntervalRef.current) {
        clearInterval(ytIntervalRef.current);
      }

      ytIntervalRef.current = window.setInterval(() => {
        if (!ytPlayerRef.current) {
          return;
        }

        const playerState = ytPlayerRef.current.getPlayerState?.();
        if (playerState === 1) {
          pushProgress(true, false);
        }
      }, 1000);
    };

    const initPlayer = async () => {
      await loadYoutubeIframeApi();
      if (isCancelled || !window.YT?.Player) {
        return;
      }

      if (ytPlayerRef.current?.destroy) {
        ytPlayerRef.current.destroy();
      }

      ytPlayerRef.current = new window.YT.Player(youtubePlayerContainerId, {
        videoId,
        playerVars: {
          rel: 0,
          modestbranding: 1,
          playsinline: 1,
          origin: window.location.origin,
        },
        events: {
          onReady: (event: any) => {
            if (duration > 0) {
              event.target.seekTo(duration, true);
            }
          },
          onStateChange: (event: any) => {
            const PLAYING = 1;
            const PAUSED = 2;
            const ENDED = 0;

            if (event.data === PLAYING) {
              startHeartbeat();
              return;
            }

            if (event.data === PAUSED || event.data === ENDED) {
              pushProgress(event.data !== ENDED, event.data === ENDED);
            }
          },
          onError: () => {
            setVideoError(true);
          },
        },
      });
    };

    initPlayer().catch(() => {
      setVideoError(true);
    });

    return () => {
      isCancelled = true;
      if (ytIntervalRef.current) {
        clearInterval(ytIntervalRef.current);
        ytIntervalRef.current = null;
      }
      if (ytPlayerRef.current?.destroy) {
        ytPlayerRef.current.destroy();
        ytPlayerRef.current = null;
      }
    };
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [youtubeEmbedUrl, canWatch, episode?.id]);

  if (loading) {
    return <LoadingState />;
  }

  if (error) {
    return <ErrorState title="Bölüm açılamadı" description={error} />;
  }

  if (!episode) {
    return <ErrorState title="Bölüm bulunamadı" description="Geçersiz bölüm bağlantısı." />;
  }

  return (
    <section className="mx-auto max-w-4xl space-y-6">
      <div className="card-surface space-y-4 p-6">
        <h1 className="text-2xl font-bold text-white">
          Bölüm {episode.episode_number}: {episode.title}
        </h1>

        <div className="text-sm text-slate-300">
          Süre: {(episode.duration_seconds / 60).toFixed(0)} dk • Erişim: {episode.is_premium ? "Premium" : "Ücretsiz"}
        </div>

        {!isAuthenticated ? (
          <div className="rounded-xl border border-amber-500/40 bg-amber-500/10 p-4 text-sm text-amber-100">
            Video izlemek için giriş yapman gerekiyor.
            {" "}
            <Link href="/login" className="font-semibold underline underline-offset-4">
              Giriş yap
            </Link>
            .
          </div>
        ) : !canWatch ? (
          <div className="rounded-xl border border-amber-500/40 bg-amber-500/10 p-4 text-sm text-amber-100">
            Bu bölüm premium. İzlemek için aktif abonelik gerekir.
            {" "}
            <Link href="/subscription" className="font-semibold underline underline-offset-4">
              Abonelik al
            </Link>
            .
          </div>
        ) : (
          <div className="space-y-3 rounded-2xl border border-slate-800 bg-black p-4 text-sm text-slate-300">
            {youtubeEmbedUrl ? (
              <div
                id={youtubePlayerContainerId}
                className="aspect-video w-full overflow-hidden rounded-xl"
              />
            ) : (
              <video
                ref={videoRef}
                key={resolvedVideoSrc}
                src={resolvedVideoSrc}
                controls
                preload="metadata"
                playsInline
                className="h-auto w-full rounded-xl"
                onError={() => {
                  if (!useDirectVideoSource && episode?.video_url) {
                    setUseDirectVideoSource(true);
                    return;
                  }
                  setVideoError(true);
                }}
                onLoadedMetadata={() => {
                  if (!videoRef.current || duration <= 0) {
                    return;
                  }
                  const resolvedDuration = Math.max(episode.duration_seconds, Math.floor(videoRef.current.duration || 0));
                  const resumeTime = Math.min(duration, Math.max(resolvedDuration - 2, 0));
                  videoRef.current.currentTime = resumeTime;
                }}
                onTimeUpdate={() => {
                  handleTimeUpdate().catch(() => undefined);
                }}
                onEnded={() => {
                  handleVideoEnded().catch(() => undefined);
                }}
              >
                Tarayıcın video oynatmayı desteklemiyor.
              </video>
            )}
            {videoError ? (
              <p className="text-amber-200">
                Video kaynağı oynatılamadı. URL: {episode.video_url}
              </p>
            ) : null}
            <a
              href={resolvedVideoSrc || episode.video_url}
              target="_blank"
              rel="noreferrer"
              className="text-violet-300 hover:text-violet-200"
            >
              Video bağlantısını yeni sekmede aç
            </a>
          </div>
        )}
      </div>

      {isAuthenticated ? (
        <div className="card-surface space-y-4 p-6">
          <h2 className="text-xl font-semibold text-white">İzleme İlerlemesi</h2>
          <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-sm text-slate-300">
            <p>İzlenen süre: {duration} saniye</p>
            <p className="mt-1">Durum: {completed ? "Tamamlandı" : "İzleniyor"}</p>

          </div>

          <button
            type="button"
            onClick={() => {
              let current: number;
              let totalDuration: number;
              if (youtubeEmbedUrl && ytPlayerRef.current) {
                current = Math.floor(ytPlayerRef.current.getCurrentTime?.() ?? duration);
                totalDuration = Math.max(episode.duration_seconds, Math.floor(ytPlayerRef.current.getDuration?.() || 0));
              } else {
                current = Math.floor(videoRef.current?.currentTime ?? duration);
                totalDuration = Math.max(episode.duration_seconds, Math.floor(videoRef.current?.duration || 0));
              }
              const done = totalDuration > 0 && current >= Math.max(totalDuration - 3, 1);
              setDuration(current);
              setCompleted(done || completed);
              saveProgress(current, done || completed, false).catch(() => undefined);
            }}
            disabled={actionLoading}
            className="btn-primary"
          >
            Şimdi Kaydet
          </button>

          {message ? <p className="text-sm text-violet-300">{message}</p> : null}
        </div>
      ) : (
        <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-sm text-slate-400">
          İzleme geçmişi tutmak için <Link href="/login" className="text-violet-300">giriş yap</Link>.
        </div>
      )}
    </section>
  );
}

import type { ReactNode } from "react";

interface StateMessageProps {
  title: string;
  description: string;
}

interface EmptyStateProps extends StateMessageProps {
  action?: ReactNode;
}

export function LoadingState({
  title = "Yükleniyor...",
  description = "Veriler hazırlanıyor, lütfen bekleyin.",
}: Partial<StateMessageProps>) {
  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-8 text-center">
      <p className="text-lg font-semibold text-white">{title}</p>
      <p className="mt-2 text-sm text-slate-400">{description}</p>
    </div>
  );
}

export function ErrorState({ title, description }: StateMessageProps) {
  return (
    <div className="rounded-2xl border border-red-500/30 bg-red-500/10 p-8 text-center">
      <p className="text-lg font-semibold text-red-200">{title}</p>
      <p className="mt-2 text-sm text-red-100/80">{description}</p>
    </div>
  );
}

export function EmptyState({ title, description, action }: EmptyStateProps) {
  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-8 text-center">
      <p className="text-lg font-semibold text-white">{title}</p>
      <p className="mt-2 text-sm text-slate-400">{description}</p>
      {action ? <div className="mt-4 flex justify-center">{action}</div> : null}
    </div>
  );
}

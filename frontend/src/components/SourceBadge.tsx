export function SourceBadge({ source }: { source: string }) {
  const isUrl = source.startsWith("http");
  const label = isUrl ? source.replace(/^https?:\/\/(www\.)?/, "").replace(/\/$/, "") : source;

  const badge = (
    <span className="inline-flex items-center gap-1 rounded-full border border-zinc-300 bg-zinc-50 px-2.5 py-1 text-xs text-zinc-600 dark:border-zinc-700 dark:bg-zinc-900 dark:text-zinc-400">
      {label}
    </span>
  );

  if (!isUrl) return badge;

  return (
    <a
      href={source}
      target="_blank"
      rel="noopener noreferrer"
      className="transition-opacity hover:opacity-80"
    >
      {badge}
    </a>
  );
}

export default SourceBadge;

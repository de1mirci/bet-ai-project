export default function Loading() {
  return (
    <div className="space-y-3">
      {[1, 2, 3].map((i) => (
        <div
          key={i}
          className="h-24 rounded-md border border-[var(--turf-line)] bg-[var(--turf-panel)] motion-safe:animate-pulse"
        />
      ))}
    </div>
  );
}

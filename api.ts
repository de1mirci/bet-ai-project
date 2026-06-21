export default function Loading() {
  return (
    <div className="space-y-4">
      {[1, 2, 3].map((i) => (
        <div
          key={i}
          className="h-40 rounded-md border border-[var(--turf-line)] bg-[var(--turf-panel)] motion-safe:animate-pulse"
        />
      ))}
    </div>
  );
}

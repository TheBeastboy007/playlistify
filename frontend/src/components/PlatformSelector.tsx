const PLATFORMS = [
  { id: "spotify", label: "Spotify", available: true },
  { id: "youtube", label: "YouTube Music", available: true },
  { id: "apple", label: "Apple Music", available: false },
  { id: "amazon", label: "Amazon Music", available: false },
  { id: "deezer", label: "Deezer", available: false },
  { id: "tidal", label: "TIDAL", available: false },
  { id: "soundcloud", label: "SoundCloud", available: false },
];

interface PlatformSelectorProps {
  label: string;
  value: string;
  onChange: (value: string) => void;
}

export default function PlatformSelector({
  label,
  value,
  onChange,
}: PlatformSelectorProps) {
  return (
    <div className="neo-card bg-neo-cyan">
      <label className="block font-black uppercase text-sm mb-2">{label}</label>
      <select
        className="neo-select"
        value={value}
        onChange={(e) => onChange(e.target.value)}
      >
        {PLATFORMS.map((p) => (
          <option key={p.id} value={p.id} disabled={!p.available}>
            {p.label}
            {!p.available ? " (coming soon)" : ""}
          </option>
        ))}
      </select>
    </div>
  );
}

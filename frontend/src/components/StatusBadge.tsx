const statusStyles: Record<string, string> = {
  pending: "bg-neo-yellow text-black",
  running: "bg-neo-cyan text-black",
  completed: "bg-neo-green text-black",
  failed: "bg-neo-red text-black",
};

export default function StatusBadge({ status }: { status: string }) {
  const style = statusStyles[status] ?? "bg-white text-black";
  return (
    <span className={`neo-badge ${style}`}>
      {status}
    </span>
  );
}

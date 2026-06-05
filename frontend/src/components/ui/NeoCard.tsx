import type { HTMLAttributes } from "react";

interface NeoCardProps extends HTMLAttributes<HTMLDivElement> {
  accent?: "white" | "yellow" | "cyan" | "green" | "pink";
}

const accents = {
  white: "bg-white",
  yellow: "bg-neo-yellow",
  cyan: "bg-neo-cyan",
  green: "bg-neo-green",
  pink: "bg-neo-pink",
};

export default function NeoCard({
  accent = "white",
  className = "",
  children,
  ...props
}: NeoCardProps) {
  return (
    <div className={`neo-card ${accents[accent]} ${className}`} {...props}>
      {children}
    </div>
  );
}

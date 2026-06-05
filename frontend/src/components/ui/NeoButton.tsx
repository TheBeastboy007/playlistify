import type { ButtonHTMLAttributes } from "react";

const variants = {
  primary: "bg-black text-white hover:bg-neo-yellow hover:text-black",
  secondary: "bg-white text-black hover:bg-neo-cyan",
  accent: "bg-neo-green text-black hover:bg-neo-pink",
  danger: "bg-neo-red text-black hover:bg-white",
  spotify: "bg-neo-green text-black hover:bg-white",
  youtube: "bg-neo-red text-black hover:bg-white",
} as const;

interface NeoButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: keyof typeof variants;
  fullWidth?: boolean;
}

export default function NeoButton({
  variant = "primary",
  fullWidth,
  className = "",
  children,
  ...props
}: NeoButtonProps) {
  return (
    <button
      className={`neo-btn ${variants[variant]} ${fullWidth ? "w-full" : ""} ${className}`}
      {...props}
    >
      {children}
    </button>
  );
}

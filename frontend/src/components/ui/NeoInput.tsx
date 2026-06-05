import type { InputHTMLAttributes } from "react";

interface NeoInputProps extends InputHTMLAttributes<HTMLInputElement> {
  label?: string;
}

export default function NeoInput({ label, className = "", ...props }: NeoInputProps) {
  return (
    <label className="block">
      {label && <span className="block font-black mb-2 text-sm uppercase">{label}</span>}
      <input className={`neo-input ${className}`} {...props} />
    </label>
  );
}

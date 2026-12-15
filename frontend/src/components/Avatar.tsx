import { initials } from "../lib/format";

const colors = ["avatar-coral", "avatar-sage", "avatar-lilac", "avatar-gold"];

export function Avatar({ name, index = 0, size = "normal" }: { name: string; index?: number; size?: "normal" | "small" }) {
  return <span aria-label={name} className={`avatar ${colors[index % colors.length]} ${size === "small" ? "avatar-small" : ""}`}>{initials(name)}</span>;
}

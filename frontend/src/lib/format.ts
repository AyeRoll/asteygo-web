export function formatDateRange(start: string, end: string): string {
  const options: Intl.DateTimeFormatOptions = { month: "short", day: "numeric" };
  const first = new Date(`${start}T12:00:00`);
  const last = new Date(`${end}T12:00:00`);
  if (first.getFullYear() === last.getFullYear() && first.getMonth() === last.getMonth()) {
    return `${new Intl.DateTimeFormat("en", options).format(first).split(" ")[0]} ${first.getDate()}–${last.getDate()}`;
  }
  return `${new Intl.DateTimeFormat("en", options).format(first)} – ${new Intl.DateTimeFormat("en", options).format(last)}`;
}

export function initials(name: string): string {
  return name.split(/\s+/).slice(0, 2).map((part) => part[0] ?? "").join("").toUpperCase();
}

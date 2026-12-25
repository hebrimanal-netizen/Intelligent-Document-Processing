const MOJIBAKE = /Ã.|Â.|â€.|â€™|â€œ|â€/;

export function repairText(value: string | null | undefined): string {
  if (!value) return "";
  if (!MOJIBAKE.test(value)) return value;
  try {
    const bytes = Uint8Array.from(value, (char) => char.charCodeAt(0) & 0xff);
    const decoded = new TextDecoder("utf-8", { fatal: false }).decode(bytes);
    if (decoded && !decoded.includes("\uFFFD") && decoded !== value) return decoded;
  } catch {
    /* keep original */
  }
  return value
    .replaceAll("Ã©", "é")
    .replaceAll("Ã¨", "è")
    .replaceAll("Ãª", "ê")
    .replaceAll("Ã ", "à")
    .replaceAll("Ã¢", "â")
    .replaceAll("Ã§", "ç")
    .replaceAll("Ã´", "ô")
    .replaceAll("Ã®", "î")
    .replaceAll("Ã»", "û")
    .replaceAll("Ã¹", "ù")
    .replaceAll("Ã‰", "É")
    .replaceAll("Ã€", "À")
    .replaceAll("Ã‡", "Ç");
}

export function repairUnknown(value: unknown): string {
  if (value == null) return "";
  return repairText(String(value));
}

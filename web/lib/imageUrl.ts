// opennana image URL patterns:
// 1. "pthumbs/https://img.opennana.com/prompts/..." → double-path bug from old scraper
//    FIX: keep as pthumbs proxy → "https://img.opennana.com/pthumbs/prompts/..."
// 2. "pthumbs/prompts/assets/..." → missing domain prefix
//    FIX: add domain → "https://img.opennana.com/pthumbs/prompts/assets/..."
// 3. "https://img.opennana.com/prompts/..." → direct link, often 404 for old images
//    FIX: route through pthumbs proxy → "https://img.opennana.com/pthumbs/https://img.opennana.com/prompts/..."
//    Actually pthumbs/https://... works, we just need correct format

export function fixImageUrl(url: string): string {
  if (!url) return url;

  // Case 1: "pthumbs/https://img.opennana.com/..." → extract inner path and make proper pthumbs URL
  const doublePath = url.match(/pthumbs\/https:\/\/img\.opennana\.com\/(.+)/);
  if (doublePath) {
    return `https://img.opennana.com/pthumbs/${doublePath[1]}`;
  }

  // Case 2: "pthumbs/prompts/..." → add domain
  if (url.startsWith("pthumbs/")) {
    return "https://img.opennana.com/" + url;
  }

  // Case 3: direct img.opennana.com link (no pthumbs) → route through pthumbs
  const directMatch = url.match(/https:\/\/img\.opennana\.com\/prompts\/(.+)/);
  if (directMatch) {
    return `https://img.opennana.com/pthumbs/prompts/${directMatch[1]}`;
  }

  return url;
}

// Next.js (App Router): salve em components/PixelMeta.tsx e ponha <PixelMeta /> no layout principal, dentro do <body>.
// O arquivo public/pixel-meta.js sai do pixel.py (veja "Next.js" no README do seu idioma: PT, EN ou ES).
import Script from 'next/script'

export function PixelMeta() {
  return <Script src="/pixel-meta.js" strategy="afterInteractive" />
}

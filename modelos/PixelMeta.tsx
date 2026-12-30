// Next.js (App Router): salve em components/PixelMeta.tsx e ponha <PixelMeta /> no layout principal, dentro do <body>.
// O arquivo public/pixel-meta.js sai de:  python3 pixel.py gerar --id SEU_ID --formato js
import Script from 'next/script'

export function PixelMeta() {
  return <Script src="/pixel-meta.js" strategy="afterInteractive" />
}

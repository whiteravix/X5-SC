import { Download } from 'lucide-react'

// Web store is look-only: downloading happens in the PS5 app
// GitHub redirects /releases/latest/download/<asset> to the newest release's asset
export const APP_PAGE = 'https://github.com/Xavirplay/XG5/releases/latest/download/XG5-PPSA07070.exfat.zip'

type DownloadButtonProps = { sizeGb: number | null; label: string; onInstalled: () => void }

export function DownloadButton(props: DownloadButtonProps) {
  return (
    <a
      href={APP_PAGE}
      target="_blank"
      rel="noreferrer"
      data-nav
      data-autofocus
      className="shine flex h-12 w-full cursor-pointer items-center justify-center gap-2 rounded-md px-5 text-[0.9375rem] font-medium bg-accent text-accent-fg hover:bg-accent-hover focus-visible:bg-accent-hover"
    >
      <Download className="size-4" />
      {props.label}
    </a>
  )
}

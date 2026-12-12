import { Github, Instagram } from 'lucide-react'
import type { FC } from 'react'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Separator } from '@/components/ui/separator'

/**
 * About GalaxyOS.
 *
 * Content is fixed by the product brief. Attribution to BrowserOS and the
 * AGPL-3.0 source offer are required by the licence, so they are rendered
 * rather than linked away — a user must be able to read them offline.
 *
 * The Guardian is loaded from the extension's own `public/` folder, which WXT
 * copies to the bundle root. It is intentionally not inlined as a React
 * component: it is artwork, and keeping it a file means it can be swapped
 * without touching this screen.
 */
export const AboutPage: FC = () => {
  return (
    <div className="mx-auto flex max-w-2xl flex-col gap-6 p-8">
      <header className="flex items-center gap-4">
        <img
          src="/guardian/galaxyos-guardian-compact.svg"
          alt=""
          aria-hidden="true"
          className="size-16 shrink-0 rounded-2xl"
        />
        <div className="min-w-0">
          <h1 className="font-semibold text-2xl tracking-tight">
            GalaxyOS Browser
          </h1>
          <p className="text-muted-foreground text-sm">
            An intelligent browsing experience, designed for everyone.
          </p>
        </div>
      </header>

      <section className="flex flex-col gap-3">
        <h2 className="font-semibold text-muted-foreground text-xs uppercase tracking-[0.18em]">
          Created by
        </h2>
        <p className="text-sm">
          <span className="font-semibold">Umaiz Sufiyan</span>
        </p>
        <div className="flex flex-wrap gap-2">
          <Button variant="outline" size="sm" asChild>
            <a
              href="https://github.com/sabeel-sufiyan"
              target="_blank"
              rel="noopener noreferrer"
            >
              <Github className="size-4" />
              sabeel-sufiyan
            </a>
          </Button>
          <Button variant="outline" size="sm" asChild>
            <a
              href="https://instagram.com/umaizsufiyan.78"
              target="_blank"
              rel="noopener noreferrer"
            >
              <Instagram className="size-4" />
              @umaizsufiyan.78
            </a>
          </Button>
        </div>
      </section>

      <Separator />

      <section className="flex flex-col gap-2">
        <h2 className="font-semibold text-muted-foreground text-xs uppercase tracking-[0.18em]">
          Built on
        </h2>
        <p className="text-muted-foreground text-sm leading-relaxed">
          GalaxyOS Browser is a derivative work of{' '}
          <a
            className="text-primary underline underline-offset-4"
            href="https://github.com/browseros-ai/BrowserOS"
            target="_blank"
            rel="noopener noreferrer"
          >
            BrowserOS
          </a>
          , which is built on Chromium. The Chromium patch set, the agent
          runtime and the build system are upstream work. The GalaxyOS name, the
          Guardian Prism mark and this product profile are original.
        </p>
        <div className="flex flex-wrap gap-2">
          <Badge variant="secondary">AGPL-3.0</Badge>
          <Badge variant="outline">Chromium 155.0.8059.26</Badge>
        </div>
        <p className="text-muted-foreground text-xs leading-relaxed">
          The AGPL requires that anyone interacting with this software over a
          network be offered its corresponding source. The full licence and the
          attribution notice ship with the application; the source is at{' '}
          <a
            className="text-primary underline underline-offset-4"
            href="https://github.com/sufiyan-sabeel/Galaxyos-browser"
            target="_blank"
            rel="noopener noreferrer"
          >
            sufiyan-sabeel/Galaxyos-browser
          </a>
          .
        </p>
      </section>

      <Separator />

      <section className="flex flex-col gap-2">
        <h2 className="font-semibold text-muted-foreground text-xs uppercase tracking-[0.18em]">
          Your data
        </h2>
        <p className="text-muted-foreground text-sm leading-relaxed">
          GalaxyOS adds no telemetry of its own. The AI assistant only sends
          what you send, to the provider you configure, with the key you supply.
          Local models keep page content on this machine.
        </p>
      </section>
    </div>
  )
}

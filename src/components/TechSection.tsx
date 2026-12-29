import { useEffect, useRef, useState } from 'react';
import type { CSSProperties, PointerEvent } from 'react';
import { cx } from '../lib/cx';
import { useReveal } from '../lib/hooks';
import { srcSet } from '../lib/img';
import type { Content } from '../i18n/content';
import { track } from '../lib/track';

const VIDEO_EXT_RE = /\.(mp4|webm|mov)(\?|$)/i;

// Desde este ancho las cuatro líneas van una al lado de la otra; por debajo se
// apilan. El mismo corte está en global.css (sección "Cuatro líneas").
const WIDE = '(min-width: 1081px)';

// Encuadre de cada foto, elegido a ojo: `tall` es el recorte alto (las cuatro
// cerradas), `slim` el más angosto (cerrada al lado de una abierta) y `wide`
// el apaisado (abierta, o apilada en el teléfono). La
// máquina queda reconocible y afuera lo que no tiene que ver con ella. En
// fluidos la portada es la foto de los filtros de banda: la general muestra
// material acopiado detrás del equipo.
const FRAMING: Record<string, { src?: string; tall: string; slim: string; wide: string }> = {
  // Transportador de viruta propio (foto de Trans-Fil), con el fondo del
  // taller desenfocado.
  conveyors: { src: '/img/t01-hinged-conveyor.webp', tall: '24% 50%', slim: '30% 50%', wide: '50% 12%' },
  washing: { tall: '65% 50%', slim: '62% 50%', wide: '50% 62%' },
  filtration: { src: '/img/t02-band-filters.webp', tall: '26% 50%', slim: '25% 50%', wide: '50% 40%' },
  // Foto de Rizky Nuriman en Unsplash (Ws8SCmDS9mw), licencia Unsplash: uso
  // comercial libre. Se le quitó la etiqueta de marca de la careta.
  metalwork: { src: '/img/t04-welder.webp', tall: '43% 50%', slim: '42% 50%', wide: '50% 88%' },
};
// Lo mismo para las fotos de equipos que no van centradas.
const ITEM_FRAMING: Record<string, string> = {
  '/img/t01-drying.webp': '50% 45%',
  '/img/t02-cabin.webp': '50% 60%',
  '/img/t02-filtration.webp': '50% 95%',
  '/img/t03-advanced-filtration.webp': '50% 60%',
};

function TileMedia({ src, poster, kind, label, sizes, position }: { position?: string; src: string; poster?: string; kind: 'photo' | 'video'; label: string; sizes: string }) {
  const videoRef = useRef<HTMLVideoElement>(null);
  const isVideo = kind === 'video' && VIDEO_EXT_RE.test(src);

  // Only play the video while it's a fair chunk in the viewport — avoids
  // four simultaneous autoplay-loop streams downloading and decoding when
  // the user scrolls past the tech section quickly. Threshold 0.5 + a
  // rootMargin that contracts the viewport top/bottom keeps videos
  // paused unless the user actually stops on a tile.
  useEffect(() => {
    if (!isVideo || !videoRef.current) return;
    // Con movimiento reducido queda el póster.
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const el = videoRef.current;
    const io = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          el.play().catch(() => {});
        } else {
          el.pause();
        }
      },
      { threshold: 0.5, rootMargin: '-10% 0px -10% 0px' }
    );
    io.observe(el);
    return () => {
      io.disconnect();
      el.pause();
    };
  }, [isVideo]);

  if (isVideo) {
    return (
      <video
        ref={videoRef}
        src={src}
        poster={poster}
        muted
        loop
        playsInline
        preload="none"
        aria-label={label}
      />
    );
  }
  return <img src={src} srcSet={srcSet(src)} sizes={sizes} alt={label} loading="lazy" decoding="async" style={position ? { objectPosition: position } : undefined} />;
}

type Props = {
  // Narrow props, like Header and ContactSection: an island serialises
  // everything it receives into the page's HTML, and the whole `Content`
  // dictionary is ~32 KB per island.
  capabilities: Content['capabilities'];
  tech: Content['tech'];
};

/**
 * "Cuatro líneas": cuatro fotos altas una al lado de la otra. Al pasar el mouse
 * (o con clic, toque o teclado) una se agranda y muestra qué hace la línea y
 * sus equipos; las demás se achican. Elegir un equipo cambia la foto y el
 * texto. En pantallas angostas las líneas se apilan, se abren al tocarlas y
 * los equipos pasan de costado.
 */
export function TechSection({ capabilities: c, tech: items }: Props) {
  const [sectionRef, vis] = useReveal(0.1);
  // Lado a lado hay a lo sumo una abierta. Apiladas puede haber varias, para
  // que cerrar una no mueva de lugar la que el visitante acaba de tocar.
  const [open, setOpen] = useState<boolean[]>(() => items.map(() => false));
  // Equipo elegido por línea (-1 = ninguno: foto y texto de la línea).
  const [picked, setPicked] = useState<number[]>(() => items.map(() => -1));
  const hoverTimer = useRef(0);
  const readTimer = useRef(0);
  const openedAt = useRef(0);
  const closedAt = useRef(-1e4);

  // Medición (docs/MEDICION.md): qué tecnología abre el visitante, una vez
  // por tecnología y por página. El deep-link del footer no cuenta: no es
  // un clic acá. Lo que se abre solo por pasar el mouse cuenta recién cuando
  // queda abierto un rato: cruzar la sección no es interés.
  const tracked = useRef(new Set<string>());
  const trackOpen = (ti: number) => {
    const t = items[ti];
    if (!t || tracked.current.has(t.id)) return;
    tracked.current.add(t.id);
    track('content_open', { component: 'tecnologia', item: t.id, label: t.title });
  };

  const showOnly = (ti: number) => {
    window.clearTimeout(readTimer.current);
    openedAt.current = performance.now();
    setOpen(items.map((_, i) => i === ti));
    // Las que se cierran vuelven a su foto de portada, que es la que está
    // encuadrada para el recorte alto.
    setPicked((prev) => prev.map((b, i) => (i === ti ? b : -1)));
  };

  // A footer/deep-link to #tech-<id> opens that line.
  useEffect(() => {
    const openFromHash = () => {
      const m = location.hash.match(/^#tech-(.+)$/);
      if (!m) return;
      const idx = items.findIndex((t) => t.id === m[1]);
      if (idx >= 0) showOnly(idx);
    };
    openFromHash();
    window.addEventListener('hashchange', openFromHash);
    // De apiladas a lado a lado: queda abierta solo la primera.
    const mq = window.matchMedia(WIDE);
    const onWide = () => {
      if (mq.matches) setOpen((prev) => prev.map((o, i) => o && prev.indexOf(true) === i));
    };
    mq.addEventListener('change', onWide);
    return () => {
      window.removeEventListener('hashchange', openFromHash);
      mq.removeEventListener('change', onWide);
      window.clearTimeout(hoverTimer.current);
      window.clearTimeout(readTimer.current);
    };
  }, [items]);

  const onEnter = (e: PointerEvent, ti: number) => {
    if (e.pointerType !== 'mouse' || !window.matchMedia(WIDE).matches) return;
    window.clearTimeout(hoverTimer.current);
    if (open[ti]) return;
    // Al cerrar con clic las líneas se corren y otra puede quedar justo
    // debajo del mouse quieto: esa no se abre sola.
    if (performance.now() - closedAt.current < 700) return;
    hoverTimer.current = window.setTimeout(() => {
      showOnly(ti);
      readTimer.current = window.setTimeout(() => trackOpen(ti), 1500);
    }, 110);
  };
  const onLeave = () => window.clearTimeout(hoverTimer.current);

  const onToggle = (ti: number) => {
    window.clearTimeout(hoverTimer.current);
    if (open[ti]) {
      // El mouse la acaba de abrir y el clic llega enseguida: la persona
      // quiso abrirla, no cerrarla.
      if (performance.now() - openedAt.current < 600) return trackOpen(ti);
      window.clearTimeout(readTimer.current);
      closedAt.current = performance.now();
      setOpen((prev) => prev.map((o, i) => (i === ti ? false : o)));
      setPicked((prev) => prev.map((b, i) => (i === ti ? -1 : b)));
      return;
    }
    if (window.matchMedia(WIDE).matches) showOnly(ti);
    else {
      openedAt.current = performance.now();
      setOpen((prev) => prev.map((o, i) => (i === ti ? true : o)));
    }
    trackOpen(ti);
  };

  const onPick = (ti: number, bi: number, el: HTMLElement) => {
    trackOpen(ti);
    if (window.matchMedia(WIDE).matches) {
      setPicked((prev) => prev.map((b, i) => (i === ti ? (b === bi ? -1 : bi) : b)));
      return;
    }
    // Apiladas: los equipos son una tira que pasa de costado; tocar un nombre
    // trae ese equipo al frente.
    const li = el.closest('li');
    const strip = li?.parentElement;
    if (!li || !strip) return;
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    strip.scrollTo({ left: li.offsetLeft - strip.offsetLeft, behavior: reduce ? 'auto' : 'smooth' });
  };

  const anyOpen = open.includes(true);

  return (
    <section
      id="tech"
      ref={sectionRef as React.RefObject<HTMLElement>}
      className={cx('tf-section', vis && 'is-visible')}
      data-screen-label="02 Technologies"
    >
      <header className="tf-section-head" data-num="02">
        <div className="tf-eyebrow">{c.eyebrow}</div>
        <h2 className="tf-h2">{c.title}</h2>
        <p className="tf-section-sub">{c.sub}</p>
      </header>

      <div className="tf-lines" data-any-open={anyOpen}>
        {items.map((t, ti) => {
          const isOpen = open[ti];
          const pick = picked[ti];
          const frame = FRAMING[t.id];
          const shown = pick >= 0 ? t.bullets[pick] : null;
          return (
            <section
              id={`tech-${t.id}`}
              className="tf-line"
              data-open={isOpen}
              key={t.id}
              aria-labelledby={`tech-title-${t.id}`}
              onPointerEnter={(e) => onEnter(e, ti)}
              onPointerLeave={onLeave}
            >
              <div
                className="tf-line-cover"
                style={frame && ({ '--tall': frame.tall, '--slim': frame.slim, '--wide': frame.wide } as CSSProperties)}
              >
                <div className="tf-line-media" aria-hidden="true">
                  <TileMedia src={frame?.src ?? t.img} kind="photo" label={t.title} sizes="(max-width: 1080px) 100vw, 62vw" />
                  {shown && (
                    <div className="tf-line-swap" key={shown.name}>
                      <TileMedia src={shown.img} poster={shown.poster} kind={shown.kind} label={shown.name} sizes="62vw" position={ITEM_FRAMING[shown.img]} />
                    </div>
                  )}
                </div>
                <h3 className="tf-line-title">
                  <button
                    type="button"
                    id={`tech-title-${t.id}`}
                    aria-expanded={isOpen}
                    aria-controls={`tech-body-${t.id}`}
                    onClick={() => onToggle(ti)}
                  >
                    {t.title}
                  </button>
                </h3>
                <span className="tf-line-plus" aria-hidden="true" />
              </div>

              <div className="tf-line-body" id={`tech-body-${t.id}`}>
                <div className="tf-line-clip">
                  <div className="tf-line-inner">
                    <p className="tf-line-desc" data-on={pick < 0}>{t.desc}</p>
                    <ul className="tf-line-list">
                      {t.bullets.map((b, bi) => (
                        <li key={b.name} data-on={pick === bi}>
                          <div className="tf-line-item-media" aria-hidden="true">
                            <TileMedia src={b.img} poster={b.poster} kind={b.kind} label={b.name} sizes="(max-width: 1080px) 84vw, 1px" position={ITEM_FRAMING[b.img]} />
                          </div>
                          <h4>
                            <button
                              type="button"
                              aria-pressed={pick === bi}
                              onClick={(e) => onPick(ti, bi, e.currentTarget)}
                            >
                              {b.name}
                            </button>
                          </h4>
                          <p>{b.desc}</p>
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>
              </div>
            </section>
          );
        })}
      </div>
    </section>
  );
}

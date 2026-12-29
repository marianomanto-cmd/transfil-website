import { Fragment, useEffect, useRef, useState } from 'react';
import { cx } from '../lib/cx';
import { goToAnchor } from '../lib/anchor';
import { srcSet } from '../lib/img';
import type { Content, Lang } from '../i18n/content';
import { LOCALES, LOCALE_META, pathFor, type PageKey } from '../i18n/routes';

type NavItem = { href: string; label: string };

type Props = {
  lang: Lang;
  /**
   * Only the two branches the header reads. Passing the whole `Content`
   * would serialise the entire site dictionary into the island's props —
   * ~30 KB of unrelated copy on every page.
   */
  nav: Content['nav'];
  langSwitch: Content['langSwitch'];
  /**
   * Which routable page this header sits on. The language switcher jumps to
   * the same page in the target locale (home ↔ home, landing ↔ landing) and
   * the logo goes to that locale's home.
   */
  page?: PageKey;
  /**
   * Section links. Defaults to the home's six anchors; a campaign landing
   * passes its own (or `[]` for a bare header with just logo + switcher + CTA).
   */
  navItems?: NavItem[];
  /** Header CTA. Defaults to the contact section of the home. */
  /** `track` es el data-cta del botón para la medición (docs/MEDICION.md). */
  cta?: { href: string; label: string; track?: string };
};

function LangSwitch({ lang, labels, page, className }: {
  lang: Lang;
  labels: Content['langSwitch'];
  page: PageKey;
  className?: string;
}) {
  return (
    <div className={cx('tf-lang', className)} role="group" aria-label="Language">
      {LOCALES.map((l, i) => (
        <Fragment key={l}>
          {i > 0 && <span aria-hidden="true">/</span>}
          <a data-on={lang === l} href={pathFor(page, l)} hrefLang={LOCALE_META[l].hreflang}>
            {labels[l]}
          </a>
        </Fragment>
      ))}
    </div>
  );
}

export function Header({ lang, nav, langSwitch, page = 'home', navItems, cta }: Props) {
  const [scrolled, setScrolled] = useState(false);
  const [open, setOpen] = useState(false);
  const [progress, setProgress] = useState(0);
  const [activeId, setActiveId] = useState<string | null>(null);
  const drawerRef = useRef<HTMLDivElement>(null);
  const burgerRef = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    const onScroll = () => {
      setScrolled(window.scrollY > 24);
      const max = document.documentElement.scrollHeight - window.innerHeight;
      setProgress(max > 0 ? Math.min(1, window.scrollY / max) : 0);
    };
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  // Mobile drawer: trap focus, close on Escape, lock body scroll while open.
  useEffect(() => {
    if (!open) return;
    const drawer = drawerRef.current;
    if (!drawer) return;
    const prevOverflow = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    const focusables = () =>
      Array.from(
        drawer.querySelectorAll<HTMLElement>('a[href], button:not([disabled])')
      ).filter((el) => el.offsetParent !== null);
    focusables()[0]?.focus();
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        setOpen(false);
        burgerRef.current?.focus();
        return;
      }
      if (e.key !== 'Tab') return;
      const items = focusables();
      if (items.length === 0) return;
      const firstEl = items[0];
      const lastEl = items[items.length - 1];
      if (e.shiftKey && document.activeElement === firstEl) {
        e.preventDefault();
        lastEl.focus();
      } else if (!e.shiftKey && document.activeElement === lastEl) {
        e.preventDefault();
        firstEl.focus();
      }
    };
    document.addEventListener('keydown', onKey);
    return () => {
      document.removeEventListener('keydown', onKey);
      document.body.style.overflow = prevOverflow;
    };
  }, [open]);

  useEffect(() => {
    // 'top' (el hero) también se observa: al volver arriba ningún ítem del
    // menú queda marcado como activo.
    const ids = ['top', 'tech', 'applications', 'catalogs', 'process', 'services', 'industries', 'history', 'contact'];
    const nodes = ids.map((id) => document.getElementById(id)).filter(Boolean) as HTMLElement[];
    if (!nodes.length) return;
    const io = new IntersectionObserver(
      (entries) => {
        const visible = entries
          .filter((e) => e.isIntersecting)
          .sort((a, b) => b.intersectionRatio - a.intersectionRatio);
        if (visible[0]) setActiveId(visible[0].target.id === 'top' ? null : visible[0].target.id);
      },
      { rootMargin: '-40% 0px -50% 0px', threshold: [0, 0.25, 0.5, 1] }
    );
    nodes.forEach((n) => io.observe(n));
    return () => io.disconnect();
  }, []);

  const items: NavItem[] =
    navItems ?? [
      { href: '#tech', label: nav.tech },
      { href: '#applications', label: nav.applications },
      { href: '#catalogs', label: nav.catalogs },
      { href: '#services', label: nav.services },
      { href: '#industries', label: nav.industries },
      { href: '#history', label: nav.history },
      // Contacto no va en la lista: es el botón azul de al lado.
    ];
  const headerCta = cta ?? { href: '#contact', label: nav.contact, track: 'contacto' };

  const onNav = (e: React.MouseEvent, href: string) => {
    e.preventDefault();
    setOpen(false);
    goToAnchor(href);
  };

  return (
    <header className={cx('tf-header', scrolled && 'is-scrolled')}>
      <div className="tf-header-inner">
        <a href={pathFor('home', lang)} className="tf-logo" aria-label="Trans-Fil">
          <span className="tf-logo-mark" aria-hidden="true">
            <img src="/img/logo-mark.png" srcSet={srcSet('/img/logo-mark.png')} sizes="34px" width="34" height="28" alt="" />
          </span>
          <span className="tf-logo-text">
            {/* El nombre es parte del logo: va dibujado, no escrito, para que no
                cambie si cambia la tipografía del sitio. */}
            <svg className="tf-logo-word" viewBox="0 0 7790 1100" aria-hidden="true">
              <path d="M31 175V9H902V175H565V1100H369V175ZM1072 1100V9H1482Q1607 9 1693 53Q1778 96 1822 175Q1866 254 1866 358Q1866 463 1822 540Q1778 617 1691 658Q1605 700 1479 700H1188V537H1452Q1526 537 1573 516Q1620 496 1642 456Q1665 416 1665 358Q1665 300 1642 259Q1619 218 1572 196Q1525 174 1451 174H1270V1100ZM1685 1100 1421 605H1636L1907 1100ZM2192 1100H1981L2366 9H2610L2994 1100H2783L2492 233H2483ZM2200 672H2775V831H2200ZM4039 9V1100H3862L3349 357H3339V1100H3141V9H3318L3832 752H3841V9ZM4642 1117Q4515 1117 4421 1077Q4328 1038 4275 962Q4222 886 4218 778H4412Q4417 835 4448 873Q4478 910 4528 929Q4579 948 4641 948Q4705 948 4754 929Q4803 909 4831 874Q4859 839 4859 792Q4859 749 4834 722Q4809 694 4765 675Q4721 656 4662 642L4538 609Q4403 575 4326 504Q4248 433 4248 316Q4248 219 4300 147Q4352 75 4443 34Q4533 -6 4647 -6Q4764 -6 4851 34Q4939 75 4989 146Q5039 217 5041 309H4850Q4843 239 4788 200Q4733 162 4645 162Q4583 162 4539 180Q4495 198 4471 230Q4448 263 4448 304Q4448 349 4475 378Q4503 407 4546 425Q4588 442 4633 454L4735 480Q4796 494 4853 519Q4911 543 4957 580Q5002 617 5029 670Q5056 723 5056 794Q5056 889 5007 962Q4958 1035 4866 1076Q4773 1117 4642 1117ZM5367 746Q5317 746 5283 712Q5249 678 5249 628Q5249 579 5283 545Q5317 511 5367 511Q5416 511 5451 545Q5485 579 5485 628Q5485 678 5451 712Q5416 746 5367 746ZM5718 1100V9H6418V175H5915V501H6369V665H5915V1100ZM6798 9V1100H6600V9ZM7016 1100V9H7214V934H7695V1100Z" fill="currentColor" />
            </svg>
            <em>Industrial Machinery</em>
          </span>
        </a>
        <nav className="tf-nav" aria-label="Primary">
          {items.map((it) => {
            const id = it.href.slice(1);
            return (
              <a
                key={it.href}
                href={it.href}
                data-active={activeId === id}
                onClick={(e) => onNav(e, it.href)}
              >
                {it.label}
              </a>
            );
          })}
        </nav>
        <div className="tf-header-aside">
          <LangSwitch lang={lang} labels={langSwitch} page={page} />
          <a href={headerCta.href} className="tf-cta-mini" data-cta={headerCta.track ?? 'contacto'} onClick={(e) => onNav(e, headerCta.href)}>
            <span>{headerCta.label}</span>
            <svg viewBox="0 0 16 16" width="12" height="12" aria-hidden="true">
              <path d="M3 8h10M9 4l4 4-4 4" fill="none" stroke="currentColor" strokeWidth="1.4" strokeLinecap="square" />
            </svg>
          </a>
          <button
            ref={burgerRef}
            type="button"
            className="tf-burger"
            aria-label="Menu"
            aria-expanded={open}
            aria-controls="tf-mobile-nav"
            data-open={open}
            onClick={() => setOpen(!open)}
          >
            <i /><i /><i />
          </button>
        </div>
      </div>
      <div
        id="tf-mobile-nav"
        ref={drawerRef}
        className="tf-mobile-nav"
        data-open={open}
        role="dialog"
        aria-modal="true"
        aria-label="Menu"
      >
        {items.map((it) => (
          <a key={it.href} href={it.href} onClick={(e) => onNav(e, it.href)}>
            {it.label}
          </a>
        ))}
        <div className="tf-mobile-nav-foot">
          <LangSwitch lang={lang} labels={langSwitch} page={page} className="tf-mobile-lang" />
          <a href={headerCta.href} className="tf-mobile-cta" data-cta={headerCta.track ?? 'contacto'} onClick={(e) => onNav(e, headerCta.href)}>
            <span>{headerCta.label}</span>
            <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true">
              <path d="M3 8h10M9 4l4 4-4 4" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="square" />
            </svg>
          </a>
        </div>
      </div>
      <div
        className="tf-header-progress"
        aria-hidden="true"
        style={{ transform: `scaleX(${progress})` }}
      />
    </header>
  );
}

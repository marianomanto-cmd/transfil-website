import { useEffect, useRef, useState, type ReactNode } from 'react';
import { cx } from '../lib/cx';
import { useReveal } from '../lib/hooks';
import type { Content } from '../i18n/content';
import { hashedUserData, newLeadId, track, type Touch } from '../lib/track';

function Field({
  label, children, err, req, full, htmlFor,
}: {
  label: string;
  children: ReactNode;
  err?: string;
  req?: boolean;
  full?: boolean;
  htmlFor?: string;
}) {
  return (
    <label className={cx('tf-field', full && 'is-full', err && 'is-err')} htmlFor={htmlFor}>
      <span className="tf-field-label">
        {label}
        {req && <i className="tf-req" aria-hidden="true">*</i>}
        {err && <em className="tf-field-err" role="alert">{err}</em>}
      </span>
      {children}
    </label>
  );
}

type FormState = {
  name: string; company: string; email: string; phone: string;
  industry: string; linea: string; lineType: string; message: string;
  website: string; // honeypot — must stay empty for real visitors
};

const EMAIL_RE = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;

/**
 * UTM / click-id params worth forwarding to the sales inbox. La misma lista
 * (`AP`) está en el script de medición de Base.astro, que los guarda al
 * llegar: si se suma uno, va en los dos lados.
 */
const TRACKED_PARAMS = [
  'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content',
  'gclid', 'gbraid', 'wbraid', 'fbclid', 'li_fat_id', 'msclkid',
];

/**
 * Click IDs that survive in cookies when the URL no longer has them — the
 * visitor came in from an ad on one page and wrote from another, or came
 * back days later. Without them the sales email loses the gclid that the
 * offline "Lead calificado" import needs. Checked in order: a cookie with
 * the parameter's own name (what GTM's "UTIL - Capturar click IDs" may set),
 * then the vendors' own cookies — Google's Conversion Linker (`_gcl_aw` /
 * `_gcl_gb`: `GCL.<ts>.<id>`), Meta (`_fbc`: `fb.1.<ts>.<id>`) and
 * Microsoft UET (`_uetmsclkid`: `_uet<id>`).
 */
const CLICK_ID_COOKIES: Record<string, [string, (v: string) => string][]> = {
  gclid: [['gclid', (v) => v], ['_gcl_aw', (v) => v.split('.').slice(2).join('.')]],
  gbraid: [['gbraid', (v) => v], ['_gcl_gb', (v) => v.split('.').slice(2).join('.')]],
  fbclid: [['fbclid', (v) => v], ['_fbc', (v) => v.split('.').slice(3).join('.')]],
  msclkid: [['msclkid', (v) => v], ['_uetmsclkid', (v) => v.replace(/^_uet/, '')]],
  li_fat_id: [['li_fat_id', (v) => v]],
};

const readCookie = (name: string): string => {
  const hit = document.cookie.split('; ').find((c) => c.startsWith(name + '='));
  if (!hit) return '';
  try {
    return decodeURIComponent(hit.slice(name.length + 1));
  } catch {
    return hit.slice(name.length + 1);
  }
};

const day = (t: number) => new Date(t).toISOString().slice(0, 10);

/** `utm_source=google · gclid=… · /conformado · 2026-11-03`, para el mail. */
const describeTouch = (touch: Touch): string =>
  [...Object.entries(touch.p).map(([k, v]) => `${k}=${v}`), touch.l, day(touch.t)].join(' · ').slice(0, 500);

/**
 * Atribución que va al mail de ventas. El último contacto sale de la URL o,
 * si ya no la trae (navegó por el sitio o volvió otro día), del que guardó
 * Base.astro en `tf_attr` (90 días): las UTM llegan igual. Va con la página
 * donde entró (`landing_page`) y, si no es de hoy, la fecha. El primer
 * contacto se manda aparte, solo si es otro.
 */
const readTrackedParams = (): { utm: Record<string, string>; firstTouch?: string } => {
  if (typeof window === 'undefined') return { utm: {} };
  const q = new URLSearchParams(window.location.search);
  let out: Record<string, string> = {};
  for (const k of TRACKED_PARAMS) {
    const v = q.get(k);
    if (v) out[k] = v.slice(0, 200);
  }
  let attr: ReturnType<NonNullable<Window['tfAttribution']>> = null;
  try {
    attr = window.tfAttribution?.() ?? null;
  } catch {
    attr = null;
  }
  const last = attr?.last ?? null;
  if (Object.keys(out).length) {
    out.landing_page = window.location.pathname.slice(0, 100);
  } else if (last) {
    out = { ...last.p, landing_page: last.l };
    if (day(last.t) !== day(Date.now())) out.landing_date = day(last.t);
  }
  for (const [param, sources] of Object.entries(CLICK_ID_COOKIES)) {
    if (out[param]) continue;
    for (const [cookie, extract] of sources) {
      const v = extract(readCookie(cookie));
      if (v) {
        out[param] = v.slice(0, 200);
        break;
      }
    }
  }
  const first = attr?.first ?? null;
  const firstTouch = first && (!last || first.t !== last.t) ? describeTouch(first) : undefined;
  return { utm: out, firstTouch };
};

type Props = {
  /**
   * Only the branches the form reads. Passing the whole `Content` would
   * serialise the entire site dictionary into the island's props — ~30 KB
   * of unrelated copy on every page.
   */
  contact: Content['contact'];
  lang: Content['lang'];
  whatsappMessage: string;
  workshopActive: string;
  /** Section id — campaign landings anchor on `contacto`. */
  id?: string;
  /**
   * Landing key. Present only on campaign landings; it goes into the email
   * subject (`[Conformado][es] …`) and into the `generate_lead` event, and
   * is what tells the section to render its landing variant.
   */
  page?: string;
  /** Pre-selected "Línea de interés" (must be one of `lineaOpts`). */
  defaultLinea?: string;
  /** Extra select rendered on landings only. */
  lineType?: { label: string; options: string[] };
  /** Section header override. Falls back to the home's contact copy. */
  heading?: { eyebrow: string; title: string; sub: string };
  /** Richer success panel, with a WhatsApp fallback. */
  success?: { title: string; body: string; waCta: string };
  /** "¿Preferís WhatsApp?" block under the form. */
  waPrompt?: { text: string; cta: string };
  /** WhatsApp prefill for this page. Defaults to the site-wide message. */
  waMessage?: string;
};

export function ContactSection({
  contact: c,
  lang,
  whatsappMessage,
  workshopActive,
  id = 'contact',
  page,
  defaultLinea,
  lineType,
  heading,
  success,
  waPrompt,
  waMessage,
}: Props) {
  const initialLinea = defaultLinea ?? c.form.lineaOpts[0];
  const waHref = `https://wa.me/5493513820321?text=${encodeURIComponent(waMessage ?? whatsappMessage)}`;
  const [data, setData] = useState<FormState>({
    name: '', company: '', email: '', phone: '',
    industry: c.form.industryOpts[0], linea: initialLinea,
    lineType: lineType?.options[0] ?? '', message: '',
    website: '',
  });
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [sent, setSent] = useState(false);
  const [sending, setSending] = useState(false);
  const [sendErr, setSendErr] = useState(false);
  const [sectionRef, vis] = useReveal(0.1);

  const nameRef = useRef<HTMLInputElement>(null);
  const emailRef = useRef<HTMLInputElement>(null);
  const messageRef = useRef<HTMLTextAreaElement>(null);

  // Medición del embudo (form_start / form_abandon, más abajo).
  const formRef = useRef<HTMLFormElement>(null);
  const started = useRef(false);
  const lastField = useRef('');
  /** Hubo un envío confirmado: después de eso irse no es abandonar. */
  const done = useRef(false);
  const dataRef = useRef(data);
  dataRef.current = data;

  useEffect(() => {
    setData((d) => ({
      ...d,
      industry: c.form.industryOpts[0],
      linea: initialLinea,
      lineType: lineType?.options[0] ?? '',
    }));
  }, [c]);

  const set = (k: keyof FormState) => (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) =>
    setData((d) => ({ ...d, [k]: e.target.value }));

  const validate = (d: FormState): Record<string, string> => {
    const errs: Record<string, string> = {};
    if (!d.name.trim()) errs.name = c.form.required;
    if (!d.email.trim()) errs.email = c.form.required;
    else if (!EMAIL_RE.test(d.email)) errs.email = c.form.emailErr;
    if (!d.message.trim()) errs.message = c.form.required;
    return errs;
  };

  // Surface a single field's error on blur — never on focus or first paint.
  const onBlur = (k: 'name' | 'email' | 'message') => () => {
    const errs = validate(data);
    setErrors((prev) => ({ ...prev, [k]: errs[k] || '' }));
  };

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (sending) return;
    const errs = validate(data);
    setErrors(errs);
    const refMap = { name: nameRef, email: emailRef, message: messageRef };
    const firstInvalid = (['name', 'email', 'message'] as const).find((k) => errs[k]);
    if (firstInvalid) {
      track('form_error', {
        error_type: 'validation',
        error_fields: Object.keys(errs).filter((k) => errs[k]).join(','),
      });
      refMap[firstInvalid].current?.focus();
      return;
    }

    setSendErr(false);
    setSending(true);
    // Hash de los datos de contacto para las conversiones avanzadas. Se
    // calcula en paralelo con el envío, antes de que se limpien los campos.
    const userData = hashedUserData(data.email, data.phone).catch(() => undefined);
    // El mismo ID va al mail de ventas y a generate_lead (docs/MEDICION.md).
    const leadId = newLeadId();
    const attribution = readTrackedParams();
    try {
      const res = await fetch('/api/contact', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          nombre: data.name,
          empresa: data.company,
          email: data.email,
          telefono: data.phone,
          industria: data.industry,
          linea: data.linea,
          mensaje: data.message,
          website: data.website, // honeypot
          // Landing-only context. Absent on the home, where the endpoint
          // keeps its original subject and body.
          ...(page ? { page, locale: lang } : {}),
          ...(data.lineType ? { tipoLinea: data.lineType } : {}),
          lead_id: leadId,
          utm: attribution.utm,
          ...(attribution.firstTouch ? { first_touch: attribution.firstTouch } : {}),
        }),
      });
      const payload = res.ok ? await res.json().catch(() => null) : null;
      if (!payload?.ok) {
        track('form_error', { error_type: 'send', status: res.status });
        setSendErr(true);
        return;
      }

      // Conversión — solo con el envío confirmado y antes de limpiar los
      // campos. Página e idioma los suma tfTrack (docs/MEDICION.md).
      // Con el honeypot lleno el servidor responde ok sin mandar el mail
      // (para no darle pistas al bot), así que acá tampoco cuenta como lead:
      // si no, cada bot sería una conversión en GA4 y en Google Ads.
      if (!data.website) {
        done.current = true;
        track('generate_lead', {
          lead_id: leadId,
          lead_type: 'form',
          linea: data.linea || 'general',
          industria: data.industry,
          tipo_linea: data.lineType || undefined,
          user_data: await userData,
        });
      }

      setSent(true);
      // The landing keeps its success panel up (it replaces the form CTA);
      // the home's inline toast still auto-clears.
      if (!success) setTimeout(() => setSent(false), 5000);
      setData({
        name: '', company: '', email: '', phone: '',
        industry: c.form.industryOpts[0], linea: initialLinea,
        lineType: lineType?.options[0] ?? '', message: '',
        website: '',
      });
    } catch {
      track('form_error', { error_type: 'network' });
      setSendErr(true);
    } finally {
      setSending(false);
    }
  };

  // Primer contacto con el formulario: una vez por montaje. También anota
  // el último campo que tocó, para form_abandon. El evento sale como
  // lead_form_start y GTM lo manda a GA4 como form_start: con el nombre
  // form_start se duplicaba, porque la etiqueta de Google Ads, una vez
  // cargada, emite el suyo con ese mismo nombre (docs/MEDICION.md §2).
  const onFormFocus = (e: React.FocusEvent<HTMLFormElement>) => {
    const fid = (e.target as HTMLElement).id;
    if (fid && fid !== 'tf-website') lastField.current = fid.replace(/^tf-/, '');
    if (started.current) return;
    started.current = true;
    track('lead_form_start');
  };

  // Abandono: empezó el formulario y se va (cierra, recarga o navega con
  // View Transitions) sin un envío confirmado. Una vez por montaje, con el
  // último campo que tocó y cuáles completó; nunca los valores. pagehide y
  // no visibilitychange: cambiar de pestaña y volver no es abandonar. Es un
  // piso: algún navegador móvil puede cerrar la pestaña sin avisar.
  // Con View Transitions la isla vieja no se desmonta, así que el listener
  // se suelta solo cuando el formulario ya no está en el documento.
  useEffect(() => {
    const off = () => {
      window.removeEventListener('pagehide', onLeave);
      document.removeEventListener('astro:before-swap', onLeave);
    };
    function onLeave() {
      if (!formRef.current?.isConnected) return off();
      if (!started.current || done.current) return;
      done.current = true;
      off();
      const d = dataRef.current;
      const filled = (['name', 'company', 'email', 'phone', 'message'] as const).filter((k) => d[k].trim());
      track('form_abandon', {
        last_field: lastField.current || 'ninguno',
        fields_filled: filled.join(',') || 'ninguno',
      });
    }
    window.addEventListener('pagehide', onLeave);
    document.addEventListener('astro:before-swap', onLeave);
    return off;
  }, []);

  const errIds = {
    name: errors.name ? 'tf-err-name' : undefined,
    email: errors.email ? 'tf-err-email' : undefined,
    message: errors.message ? 'tf-err-message' : undefined,
  };

  return (
    <section
      id={id}
      ref={sectionRef as React.RefObject<HTMLElement>}
      className={cx('tf-section', 'is-dark', vis && 'is-visible')}
      data-screen-label="08 Contact"
    >
      <header className="tf-section-head" data-num={heading ? undefined : '08'}>
        <div className="tf-eyebrow">{heading?.eyebrow ?? c.eyebrow}</div>
        <h2 className="tf-h2">{heading?.title ?? c.title}</h2>
        <p className="tf-section-sub">{heading?.sub ?? c.sub}</p>
      </header>
      <div className="tf-contact">
        <form ref={formRef} className="tf-form" onSubmit={submit} onFocusCapture={onFormFocus} noValidate>
          {/* Honeypot: kept off-screen (not display:none) so bots fill it but
              users never see it. A filled value is rejected server-side. */}
          <div
            aria-hidden="true"
            style={{ position: 'absolute', left: '-9999px', width: 1, height: 1, overflow: 'hidden' }}
          >
            <label htmlFor="tf-website">Website</label>
            <input
              id="tf-website"
              type="text"
              name="website"
              tabIndex={-1}
              autoComplete="off"
              value={data.website}
              onChange={set('website')}
            />
          </div>
          <div className="tf-form-grid">
            <Field label={c.form.name} err={errors.name} req htmlFor="tf-name">
              <input
                id="tf-name"
                type="text"
                value={data.name}
                onChange={set('name')}
                onBlur={onBlur('name')}
                autoComplete="name"
                aria-required="true"
                aria-invalid={!!errors.name}
                aria-describedby={errIds.name}
                ref={nameRef}
              />
            </Field>
            <Field label={c.form.company} htmlFor="tf-company">
              <input id="tf-company" type="text" value={data.company} onChange={set('company')} autoComplete="organization" />
            </Field>
            <Field label={c.form.email} err={errors.email} req htmlFor="tf-email">
              <input
                id="tf-email"
                type="email"
                value={data.email}
                onChange={set('email')}
                onBlur={onBlur('email')}
                autoComplete="email"
                inputMode="email"
                aria-required="true"
                aria-invalid={!!errors.email}
                aria-describedby={errIds.email}
                ref={emailRef}
              />
            </Field>
            <Field label={c.form.phone} htmlFor="tf-phone">
              <input id="tf-phone" type="tel" value={data.phone} onChange={set('phone')} autoComplete="tel" inputMode="tel" />
            </Field>
            <Field label={c.form.industry} full htmlFor="tf-industry">
              <select id="tf-industry" value={data.industry} onChange={set('industry')}>
                {c.form.industryOpts.map((o) => (
                  <option key={o} value={o}>{o}</option>
                ))}
              </select>
            </Field>
            <Field label={c.form.linea} full htmlFor="tf-linea">
              <select id="tf-linea" value={data.linea} onChange={set('linea')}>
                {c.form.lineaOpts.map((o) => (
                  <option key={o} value={o}>{o}</option>
                ))}
              </select>
            </Field>
            {lineType && (
              <Field label={lineType.label} full htmlFor="tf-line-type">
                <select id="tf-line-type" value={data.lineType} onChange={set('lineType')}>
                  {lineType.options.map((o) => (
                    <option key={o} value={o}>{o}</option>
                  ))}
                </select>
              </Field>
            )}
            <Field label={c.form.message} err={errors.message} full req htmlFor="tf-message">
              <textarea
                id="tf-message"
                rows={5}
                value={data.message}
                onChange={set('message')}
                onBlur={onBlur('message')}
                aria-required="true"
                aria-invalid={!!errors.message}
                aria-describedby={errIds.message}
                ref={messageRef}
              />
            </Field>
          </div>
          <div className="tf-form-foot">
            <button
              type="submit"
              className="tf-btn tf-btn-primary tf-btn-lg"
              disabled={sending}
              aria-busy={sending}
              data-cta={page ? 'relevamiento' : undefined}
            >
              <span>{sending ? c.form.sending : c.form.send}</span>
              <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true">
                <path d="M3 8h10M9 4l4 4-4 4" fill="none" stroke="currentColor" strokeWidth="1.6" />
              </svg>
            </button>
            <span className="tf-form-sent" role="status" aria-live="polite">
              {sent && !success ? `✓ ${c.form.sent}` : ''}
            </span>
            <span className="tf-form-err" role="alert" aria-live="assertive">
              {sendErr ? c.form.sendErr : ''}
            </span>
          </div>

          {success && sent && (
            <div className="tf-form-success" role="status" aria-live="polite">
              <strong>✓ {success.title}</strong>
              <p>{success.body}</p>
              <a
                className="tf-btn tf-btn-ghost"
                href={waHref}
                target="_blank"
                rel="noopener noreferrer"
                data-cta="whatsapp"
              >
                {success.waCta}
              </a>
            </div>
          )}

          {waPrompt && (
            <div className="tf-form-wa">
              <span>{waPrompt.text}</span>
              <a
                className="tf-form-wa-cta"
                href={waHref}
                target="_blank"
                rel="noopener noreferrer"
                data-cta="whatsapp"
              >
                <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true">
                  <path d="M2 14 3 11 A6 6 0 1 1 5.3 13L2 14Z" fill="none" stroke="currentColor" strokeWidth="1.3" />
                </svg>
                <span>{waPrompt.cta}</span>
              </a>
            </div>
          )}
        </form>
        <div className="tf-contact-side">
          <div className="tf-contact-block">
            <div className="tf-contact-h">{c.direct}</div>
            <a href="mailto:ventas@transfil.com.ar" className="tf-contact-link">
              ventas@transfil.com.ar
            </a>
            <a href="tel:+5493513820321" className="tf-contact-link">+54 9 3513 82-0321</a>
            <a
              className="tf-contact-wa"
              href={waHref}
              target="_blank"
              rel="noopener noreferrer"
              data-cta={page ? 'whatsapp' : undefined}
            >
              <svg viewBox="0 0 16 16" width="13" height="13" aria-hidden="true">
                <path d="M2 14 3 11 A6 6 0 1 1 5.3 13L2 14Z" fill="none" stroke="currentColor" strokeWidth="1.3" />
              </svg>
              <span>WhatsApp</span>
            </a>
            <div className="tf-contact-hours" aria-hidden="true">
              <i />
              <span>{workshopActive} 24/7</span>
            </div>
          </div>
          <div className="tf-contact-block">
            <div className="tf-contact-h">{c.addressLabel}</div>
            <p className="tf-contact-addr">{c.addr}</p>
            <p className="tf-contact-coord">31°24′17″S, 64°11′31″W</p>
          </div>
          <div className="tf-contact-map">
            <iframe
              title={`Trans-Fil · ${c.addr}`}
              src="https://maps.google.com/maps?q=Francisco+de+Arteaga+2895,+C%C3%B3rdoba,+Argentina&z=15&output=embed"
              loading="lazy"
              referrerPolicy="no-referrer-when-downgrade"
            />
          </div>
        </div>
      </div>
    </section>
  );
}

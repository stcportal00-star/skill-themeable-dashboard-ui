// Accessible, token-driven React components (React 18/19, TypeScript). Needs tokens.css + components.css.
// Design choices: one `variant` / `status` union instead of boolean-prop sprawl; status is never colour alone (glyph + text);
// missing values render the word MISSING, never a blank or a zero.
import { useId } from 'react';
import type { ButtonHTMLAttributes, InputHTMLAttributes, ReactNode } from 'react';

export type Status = 'critical' | 'alert' | 'resolved' | 'info';
const GLYPH: Record<Status, string> = { critical: '▲', alert: '●', resolved: '✓', info: 'ℹ' };

export interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> { variant?: 'default' | 'primary' | 'critical'; }
export function Button({ variant = 'default', className = '', type = 'button', ...rest }: ButtonProps) {
  const v = variant === 'default' ? '' : ` btn--${variant}`;
  return <button type={type} className={`btn${v} ${className}`.trim()} {...rest} />;
}

export function StatusChip({ status, children }: { status: Status; children: ReactNode }) {
  return (
    <span className={`chip chip--${status}`}>
      <span aria-hidden="true">{GLYPH[status]}</span>
      {children}
    </span>
  );
}

export interface KpiCardProps { label: string; value: string | number | null; delta?: string; asOf?: { iso: string; text: string }; source?: string; }
export function KpiCard({ label, value, delta, asOf, source }: KpiCardProps) {
  return (
    <div className="kpi" role="group" aria-label={label}>
      <p className="kpi__label">{label}</p>
      <p className="kpi__value">{value === null ? 'MISSING' : value}</p>
      {delta && <p className="kpi__delta">{delta}</p>}
      {(asOf || source) && (
        <p className="kpi__meta">
          {asOf && <>As of <time dateTime={asOf.iso}>{asOf.text}</time></>}
          {asOf && source && ' · '}
          {source && `Source: ${source}`}
        </p>
      )}
    </div>
  );
}

export interface FormFieldProps extends Omit<InputHTMLAttributes<HTMLInputElement>, 'id'> { label: string; hint?: string; error?: string; }
export function FormField({ label, hint, error, required = false, ...input }: FormFieldProps) {
  const id = useId();
  const hintId = hint ? `${id}-hint` : undefined;
  const errId = error ? `${id}-err` : undefined;
  return (
    <div className="field" data-invalid={error ? 'true' : undefined}>
      <label className="field__label" htmlFor={id}>{label}{required ? ' (required)' : ''}</label>
      {hint && <span className="field__hint" id={hintId}>{hint}</span>}
      <input
        id={id} className="field__control" required={required} aria-invalid={error ? true : undefined}
        aria-describedby={[hintId, errId].filter(Boolean).join(' ') || undefined} {...input}
      />
      {error && <span className="field__error" id={errId}><span aria-hidden="true">{'▲ '}</span>{error}</span>}
    </div>
  );
}

export function Alert({ status, title, children, onClose }: { status: Status; title: string; children?: ReactNode; onClose?: () => void }) {
  return (
    <div className={`alert alert--${status}`} role={status === 'critical' ? 'alert' : 'status'}>
      <span aria-hidden="true">{GLYPH[status]}</span>
      <div className="alert__body"><p className="alert__title">{title}</p>{children}</div>
      {onClose && <button type="button" className="alert__close" aria-label="Dismiss" onClick={onClose}>{'×'}</button>}
    </div>
  );
}

export interface ChartFrameProps {
  title: string; takeaway: string; asOf?: { iso: string; text: string }; source?: string; children: ReactNode;
  table?: { caption: string; headers: string[]; rows: (string | number | null)[][] };
}
/** Wraps ANY chart (canvas, SVG, library): adds the takeaway sentence, an equivalent data table, and provenance. */
export function ChartFrame({ title, takeaway, asOf, source, children, table }: ChartFrameProps) {
  return (
    <figure className="chart-frame">
      <figcaption><p className="chart-frame__title">{title}</p><p className="chart-frame__takeaway">{takeaway}</p></figcaption>
      {children}
      {table && (
        <details>
          <summary>Data table</summary>
          <table>
            <caption className="sr-only">{table.caption}</caption>
            <thead><tr>{table.headers.map((h) => <th key={h} scope="col">{h}</th>)}</tr></thead>
            <tbody>{table.rows.map((r, i) => <tr key={i}>{r.map((c, j) => <td key={j}>{c === null ? 'MISSING' : c}</td>)}</tr>)}</tbody>
          </table>
        </details>
      )}
      <p className="chart-frame__meta">
        {asOf && <>As of <time dateTime={asOf.iso}>{asOf.text}</time></>}{asOf && source && ' · '}{source && `Source: ${source}`}
      </p>
    </figure>
  );
}

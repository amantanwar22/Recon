import { useQuery } from '@tanstack/react-query'
import { Activity, ArrowDown, BookOpen, CalendarDays, MessageSquare, RefreshCw, ShieldCheck } from 'lucide-react'
import { create } from 'zustand'
import { AnimatedBadge } from './beui/components/motion/animated-badge'

const useSelection = create((set) => ({
  selectedId: null,
  selectCheck: (selectedId) => set({ selectedId }),
}))

const statuses = {
  signoff_required: { label: 'Sign-off required', tone: 'warning' },
  friday_requirement_met: { label: 'Sign-off recorded', tone: 'success' },
  friday_rule_not_applicable: { label: 'Friday rule does not apply', tone: 'neutral' },
}

const dateFormat = new Intl.DateTimeFormat('en', { dateStyle: 'long', timeZone: 'UTC' })

async function fetchChecks({ signal }) {
  const response = await fetch('/api/checks', { signal })
  if (!response.ok) throw new Error('Could not load release checks.')
  return response.json()
}

function ReviewBadge({ status, small = false }) {
  const { label, tone } = statuses[status]
  return (
    <AnimatedBadge
      status={tone}
      size={small ? 'sm' : 'md'}
      className="review-badge"
      data-tone={tone}
    >
      {label}
    </AnimatedBadge>
  )
}

function ReviewDetails({ check }) {
  const { decision, policy_text, follow_up, follow_up_source } = check.review
  const [policyTitle, ...paragraphs] = policy_text.split('\n\n')

  return (
    <article className="panel details" aria-labelledby="review-title">
      <div className="detail-header">
        <div className="detail-meta">
          <span className="check-id">Check #{String(check.id).padStart(2, '0')}</span>
          <time dateTime={check.release_date}>
            <CalendarDays size={15} aria-hidden="true" /> {dateFormat.format(new Date(check.release_date))}
          </time>
        </div>
        <h2 id="review-title">{check.question}</h2>
      </div>

      <section className="review-section" aria-labelledby="decision-title">
        <div className="section-header">
          <h3 id="decision-title"><ShieldCheck size={18} aria-hidden="true" /> Recon’s decision</h3>
          <ReviewBadge status={decision.status} />
        </div>
        <p>{decision.message}</p>
      </section>

      {follow_up && (
        <section className="review-section follow-up" aria-labelledby="follow-up-title">
          <div className="section-header">
            <h3 id="follow-up-title"><MessageSquare size={18} aria-hidden="true" /> Follow-up question</h3>
            <span className="source-label">{follow_up_source === 'model' ? 'Model-selected' : 'Built-in fallback'}</span>
          </div>
          <blockquote>{follow_up}</blockquote>
        </section>
      )}

      <details className="policy" open>
        <summary>
          <span><BookOpen size={18} aria-hidden="true" /> Policy source</span>
          <ArrowDown className="policy-chevron" size={16} aria-hidden="true" />
        </summary>
        <div className="policy-content">
          <h3>{policyTitle.replace(/^#\s+/, '')}</h3>
          {paragraphs.map((paragraph) => <p key={paragraph}>{paragraph}</p>)}
          <code>{decision.policy_source}</code>
        </div>
      </details>
    </article>
  )
}

export function App() {
  const { data: checks = [], isPending, isError, isFetching, refetch } = useQuery({
    queryKey: ['release-checks'],
    queryFn: fetchChecks,
    refetchInterval: 5000,
    retry: 1,
  })
  const selectedId = useSelection((state) => state.selectedId)
  const selectCheck = useSelection((state) => state.selectCheck)
  const selected = checks.find((check) => check.id === selectedId) ?? checks[0]

  return (
    <>
      <header className="topbar">
        <div className="topbar-inner">
          <span className="brand"><span className="brand-mark"><ShieldCheck size={20} aria-hidden="true" /></span> Recon</span>
          <span className="workspace">Northwind</span>
        </div>
      </header>

      <main className="page">
        <div className="page-header">
          <div>
            <h1>Release reviews</h1>
            <p>See what Recon advised and which policy shaped the answer.</p>
          </div>
          <button className="refresh" type="button" onClick={() => refetch()} disabled={isFetching}>
            <RefreshCw size={16} aria-hidden="true" /> {isFetching ? 'Refreshing…' : 'Refresh'}
          </button>
        </div>

        {isError && <p className="error" role="alert">Could not load checks. Confirm the Recon API is running, then refresh.</p>}

        {selected ? (
          <div className="review-layout">
            <section className="panel history" aria-labelledby="history-title">
              <div className="history-header">
                <h2 id="history-title">Recent checks</h2>
                <span>{checks.length}</span>
              </div>
              <ul>
                {checks.map((check) => (
                  <li key={check.id}>
                    <button
                      type="button"
                      className="history-item"
                      aria-pressed={check.id === selected.id}
                      onClick={() => selectCheck(check.id)}
                    >
                      <span className="history-question">{check.question}</span>
                      <time dateTime={check.release_date}>{dateFormat.format(new Date(check.release_date))}</time>
                      <ReviewBadge status={check.review.decision.status} small />
                    </button>
                  </li>
                ))}
              </ul>
            </section>
            <ReviewDetails check={selected} />
          </div>
        ) : !isError && (
          <section className="panel empty" aria-live="polite">
            <Activity size={25} aria-hidden="true" />
            <h2>{isPending ? 'Loading release checks…' : 'No release checks yet'}</h2>
            {!isPending && <p>Run <code>check_release</code> from your MCP client. The result will appear here.</p>}
          </section>
        )}
      </main>
    </>
  )
}

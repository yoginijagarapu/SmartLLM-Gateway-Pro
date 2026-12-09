
import { Activity, Coins, Cpu, Server } from 'lucide-react'

export interface UsageStatistics {
  overall: {
    total_requests: number
    total_input_tokens: number
    total_output_tokens: number
    total_tokens: number
    total_estimated_cost: number
  }
  by_provider: {
    provider: string
    total_requests: number
    input_tokens: number
    output_tokens: number
    total_tokens: number
    estimated_cost: number
  }[]
}

export interface UsageRecord {
  id: number
  request_id: string
  provider: string
  model: string
  input_tokens: number
  output_tokens: number
  total_tokens: number
  estimated_cost: number
  created_at: string
  latency_seconds: number
  status: string
  error_message: string | null
}

interface UsagePageProps {
  statistics: UsageStatistics | null
  records: UsageRecord[]
  loading: boolean
}

function UsagePage({ statistics, records, loading }: UsagePageProps) {
  if (loading) {
    return <div className="page-message">Loading usage analytics...</div>
  }

  if (!statistics) {
    return <div className="page-message">Unable to load usage statistics.</div>
  }

  const overall = statistics.overall

  function formatCost(cost: number) {
    return `$${cost.toFixed(6)}`
  }

  return (
    <section className="usage-page">
      <div className="page-heading">
        <div>
          <h1>Usage & Analytics</h1>
          <p>Track API requests, token consumption and estimated costs.</p>
        </div>
        <Activity size={28} />
      </div>

      <div className="usage-stats-grid">
        <article className="usage-stat-card">
          <Activity size={22} />
          <span>Total Requests</span>
          <h2>{overall.total_requests}</h2>
        </article>

        <article className="usage-stat-card">
          <Cpu size={22} />
          <span>Total Tokens</span>
          <h2>{overall.total_tokens.toLocaleString()}</h2>
        </article>

        <article className="usage-stat-card">
          <Server size={22} />
          <span>Input / Output Tokens</span>
          <h2>
            {overall.total_input_tokens.toLocaleString()} /{' '}
            {overall.total_output_tokens.toLocaleString()}
          </h2>
        </article>

        <article className="usage-stat-card">
          <Coins size={22} />
          <span>Estimated Cost</span>
          <h2>{formatCost(overall.total_estimated_cost)}</h2>
        </article>
      </div>

      <div className="usage-section">
        <h2>Provider Usage</h2>

        <div className="usage-provider-grid">
          {statistics.by_provider.map((provider) => (
            <article className="usage-provider-card" key={provider.provider}>
              <h3>{provider.provider.toUpperCase()}</h3>
              <p>{provider.total_requests} requests</p>
              <div className="usage-provider-details">
                <span>Total tokens</span>
                <strong>{provider.total_tokens.toLocaleString()}</strong>
              </div>
              <div className="usage-provider-details">
                <span>Estimated cost</span>
                <strong>{formatCost(provider.estimated_cost)}</strong>
              </div>
            </article>
          ))}
        </div>
      </div>

      <div className="usage-section">
        <h2>Recent Usage History</h2>

        <div className="usage-table-wrapper">
          <table className="usage-table">
            <thead>
              <tr>
                <th>Provider</th>
                <th>Model</th>
                <th>Tokens</th>
                <th>Cost</th>
                <th>Latency</th>
                <th>Status</th>
                <th>Date</th>
              </tr>
            </thead>

            <tbody>
              {records.map((record) => (
                <tr key={record.id}>
                  <td>{record.provider.toUpperCase()}</td>
                  <td>{record.model}</td>
                  <td>{record.total_tokens.toLocaleString()}</td>
                  <td>{formatCost(record.estimated_cost)}</td>
                  <td>{Number(record.latency_seconds).toFixed(2)}s</td>
                  <td>
                    <span className={`usage-status ${record.status}`}>
                      {record.status}
                    </span>
                  </td>
                  <td>{new Date(record.created_at).toLocaleString()}</td>
                </tr>
              ))}

              {records.length === 0 && (
                <tr>
                  <td colSpan={7}>No usage records available.</td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </section>
  )
}

export default UsagePage

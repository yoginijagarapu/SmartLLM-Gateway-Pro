
import { useEffect, useState } from 'react'
import type { ReactNode } from 'react'
import {
  Activity,
  Coins,
  Cpu,
  RefreshCw,
  Server,
  Zap,
  TrendingUp,
  Clock,
  AlertTriangle,
  LayoutDashboard,
  MessageSquare,
  Settings,
} from 'lucide-react'
import {
  ResponsiveContainer,
  LineChart,
  Line,
  CartesianGrid,
  XAxis,
  YAxis,
  Tooltip,
  BarChart,
  Bar,
} from 'recharts'
import './App.css'
import ChatPlayground from './components/ChatPlayground'
import Sidebar from './components/Sidebar'
import ProvidersPage from './pages/ProvidersPage'
import UsagePage from './pages/UsagePage'
import type { UsageStatistics, UsageRecord } from './pages/UsagePage'
import EvaluationsPage from './pages/EvaluationsPage'
import AgentPage from './pages/AgentPage'
import SettingsPage from './pages/SettingsPage'

interface DashboardData {
  dashboard: string
  overall_statistics: {
    total_requests: number
    total_input_tokens: number
    total_output_tokens: number
    total_tokens: number
    total_estimated_cost: number
  }
  provider_statistics: {
    provider: string
    total_requests: number
    input_tokens: number
    output_tokens: number
    total_tokens: number
    estimated_cost: number
  }[]
}

interface ProviderHealth {
  providers: Record<string, {
    provider: string
    status: string
    circuit_state: string
    failure_count: number
  }>
}

interface UsageTrend {
  date: string
  total_requests: number
  total_tokens: number
  estimated_cost: number
}

interface RecentRequest {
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

interface RecentRequestsData {
  total_records: number
  recent_requests: RecentRequest[]
}

interface ProviderPerformance {
  provider: string
  total_requests: number
  successful_requests: number
  failed_requests: number
  average_latency_seconds: number
  total_estimated_cost: number
}

interface FailureStatistics {
  failure_statistics: {
    total_requests: number
    successful_requests: number
    failed_requests: number
  }
}

function App() {
  const [activePage, setActivePage] = useState('dashboard')
  const [dashboard, setDashboard] = useState<DashboardData | null>(null)
  const [health, setHealth] = useState<ProviderHealth | null>(null)
  const [usageStatistics, setUsageStatistics] = useState<UsageStatistics | null>(null)
  const [usageRecords, setUsageRecords] = useState<UsageRecord[]>([])
  const [trends, setTrends] = useState<UsageTrend[]>([])
  const [recentRequests, setRecentRequests] = useState<RecentRequest[]>([])
  const [performance, setPerformance] = useState<ProviderPerformance[]>([])
  const [failures, setFailures] = useState<FailureStatistics['failure_statistics'] | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  async function loadDashboard() {
    try {
      setLoading(true)
      setError('')

      const responses = await Promise.all([
        fetch('/api/dashboard/statistics'),
        fetch('/api/health/providers'),
        fetch('/api/v1/usage/statistics'),
        fetch('/api/v1/usage/history?limit=100'),
        fetch('/api/dashboard/usage-trends'),
        fetch('/api/dashboard/recent-requests'),
        fetch('/api/dashboard/provider-performance'),
        fetch('/api/dashboard/failure-statistics'),
      ])

      if (responses.some((response) => !response.ok)) {
        throw new Error('Unable to load dashboard data. Please try refreshing.')
      }

      const [
        statsData,
        healthData,
        usageStatsData,
        usageRecordsData,
        trendsData,
        recentData,
        performanceData,
        failuresData,
      ] = await Promise.all(responses.map((response) => response.json()))

      setDashboard(statsData)
      setHealth(healthData)
      setUsageStatistics(usageStatsData)
      setUsageRecords(usageRecordsData.records)
      setTrends(trendsData.trends)
      setRecentRequests(recentData.recent_requests)
      setPerformance(performanceData.providers)
      setFailures(failuresData.failure_statistics)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Something went wrong.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadDashboard()
  }, [])

  const stats = dashboard?.overall_statistics

  const successRate = failures && failures.total_requests > 0
    ? (failures.successful_requests / failures.total_requests) * 100
    : 0

  return (
   <div className="app-layout">
      <Sidebar
        activePage={activePage}
        onNavigate={setActivePage}
      />
    <main className="dashboard">
      {activePage === 'dashboard' && (
          <>
      <header className="topbar">
        <div className="brand">
          <div className="brand-icon"><Cpu size={24} /></div>
          <div>
            <h1>SmartLLM Gateway Pro</h1>
            <p>Intelligent Multi-Provider LLM Gateway</p>
          </div>
        </div>

        <button className="refresh-button" onClick={loadDashboard} disabled={loading}>
          <RefreshCw size={16} className={loading ? 'spinning' : ''} />
          {loading ? 'Loading...' : 'Refresh'}
        </button>
      </header>

      <section className="welcome">
        <div>
          <p className="eyebrow">OVERVIEW</p>
          <h2>Gateway Dashboard</h2>
          <p>Monitor your LLM requests, providers, tokens and costs.</p>
        </div>
        <div className="live-status">
          <span className="status-dot" />
          Backend connected
        </div>
      </section>

      {loading && <p className="message">Loading dashboard data...</p>}
      {error && <p className="error-message">{error}</p>}

      {stats && (
        <>
          <section className="stats-grid">
            <StatCard title="Total Requests" value={stats.total_requests.toLocaleString()} icon={<Activity />} />
            <StatCard title="Total Tokens" value={stats.total_tokens.toLocaleString()} icon={<Zap />} />
            <StatCard title="Input Tokens" value={stats.total_input_tokens.toLocaleString()} icon={<Cpu />} />
            <StatCard title="Output Tokens" value={stats.total_output_tokens.toLocaleString()} icon={<Coins />} />
          </section>

          <section className="content-grid">
            <div className="panel">
              <div className="panel-heading">
                <h3>Provider Health</h3>
                <Server size={20} />
              </div>

              {health && Object.values(health.providers).map((provider) => (
                <div className="provider-row" key={provider.provider}>
                  <div>
                    <strong>{provider.provider.toUpperCase()}</strong>
                    <p>Circuit: {provider.circuit_state}</p>
                    <p>Failures: {provider.failure_count}</p>
                  </div>
                  <span className={`provider-status ${provider.status === 'healthy' ? 'healthy' : 'unhealthy'}`}>
                    {provider.status}
                  </span>
                </div>
              ))}
            </div>

            <div className="panel">
              <div className="panel-heading">
                <h3>Usage Cost</h3>
                <Coins size={20} />
              </div>
              <p className="cost-value">${stats.total_estimated_cost.toFixed(7)}</p>
              <p className="muted">Total estimated API cost</p>
            </div>
          </section>

          <section className="panel provider-panel">
            <div className="panel-heading">
              <h3>Provider Usage</h3>
            </div>
            <div className="table-wrapper">
              <table>
                <thead>
                  <tr>
                    <th>Provider</th>
                    <th>Requests</th>
                    <th>Tokens</th>
                    <th>Estimated Cost</th>
                  </tr>
                </thead>
                <tbody>
                  {dashboard.provider_statistics.map((provider) => (
                    <tr key={provider.provider}>
                      <td>{provider.provider.toUpperCase()}</td>
                      <td>{provider.total_requests}</td>
                      <td>{provider.total_tokens.toLocaleString()}</td>
                      <td>${provider.estimated_cost.toFixed(7)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>

          <section className="panel analytics-panel">
            <div className="panel-heading">
              <h3><TrendingUp size={19} /> Usage Trends</h3>
            </div>
            <p className="muted">Requests over time</p>

            <div className="chart-container">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={trends}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#26364d" />
                  <XAxis dataKey="date" stroke="#94a3b8" />
                  <YAxis allowDecimals={false} stroke="#94a3b8" />
                  <Tooltip contentStyle={{ background: '#111c2e', border: '1px solid #334155' }} />
                  <Line type="monotone" dataKey="total_requests" name="Requests" stroke="#60a5fa" strokeWidth={3} />
                </LineChart>
              </ResponsiveContainer>
            </div>

            <div className="chart-container secondary-chart">
              <p className="muted">Token usage by date</p>
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={trends}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#26364d" />
                  <XAxis dataKey="date" stroke="#94a3b8" />
                  <YAxis stroke="#94a3b8" />
                  <Tooltip contentStyle={{ background: '#111c2e', border: '1px solid #334155' }} />
                  <Bar dataKey="total_tokens" name="Tokens" fill="#818cf8" radius={[5, 5, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </section>

          <section className="panel analytics-panel">
            <div className="panel-heading">
              <h3><Server size={19} /> Provider Performance</h3>
            </div>
            <div className="table-wrapper">
              <table>
                <thead>
                  <tr>
                    <th>Provider</th>
                    <th>Requests</th>
                    <th>Successful</th>
                    <th>Failed</th>
                    <th>Avg. Latency</th>
                    <th>Success Rate</th>
                  </tr>
                </thead>
                <tbody>
                  {performance.map((provider) => {
                    const rate = provider.total_requests > 0
                      ? (provider.successful_requests / provider.total_requests) * 100
                      : 0

                    return (
                      <tr key={provider.provider}>
                        <td>{provider.provider.toUpperCase()}</td>
                        <td>{provider.total_requests}</td>
                        <td>{provider.successful_requests}</td>
                        <td>{provider.failed_requests}</td>
                        <td>{provider.average_latency_seconds.toFixed(4)} s</td>
                        <td>{rate.toFixed(1)}%</td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>
          </section>

          {failures && (
            <section className="stats-grid failure-grid">
              <StatCard title="Successful Requests" value={failures.successful_requests.toString()} icon={<Activity />} />
              <StatCard title="Failed Requests" value={failures.failed_requests.toString()} icon={<AlertTriangle />} />
              <StatCard title="Success Rate" value={`${successRate.toFixed(2)}%`} icon={<TrendingUp />} />
              <StatCard title="Average Request Latency" value={performance.length ? `${(performance.reduce((sum, item) => sum + item.average_latency_seconds * item.total_requests, 0) / Math.max(1, performance.reduce((sum, item) => sum + item.total_requests, 0))).toFixed(3)} s` : '0 s'} icon={<Clock />} />
            </section>
          )}

          <section className="panel analytics-panel">
            <div className="panel-heading">
              <h3><Activity size={19} /> Recent Requests</h3>
              <span className="muted">Latest {recentRequests.length} requests</span>
            </div>

            <div className="table-wrapper">
              <table>
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Provider</th>
                    <th>Model</th>
                    <th>Tokens</th>
                    <th>Cost</th>
                    <th>Latency</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  {recentRequests.map((request) => (
                    <tr key={request.id}>
                      <td>#{request.id}</td>
                      <td>{request.provider.toUpperCase()}</td>
                      <td>{request.model}</td>
                      <td>{request.total_tokens.toLocaleString()}</td>
                      <td>${request.estimated_cost.toFixed(7)}</td>
                      <td>{request.latency_seconds.toFixed(3)} s</td>
                      <td>
                        <span className={`request-status ${request.status === 'success' ? 'healthy' : 'unhealthy'}`}>
                          {request.status}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        </>
      )} 
         </>
      )}

            {activePage === 'chat' && <ChatPlayground />}
            {activePage === 'providers' && (
              <ProvidersPage
                health={health}
                loading={loading}
                />
            )}
            {activePage === 'usage' && (
              <UsagePage
                statistics={usageStatistics}
                records={usageRecords}
                loading={loading}
                />
              )}
            
          {activePage === 'evaluations' && <EvaluationsPage />} 
          {activePage === 'agent' && <AgentPage />}
          {activePage === 'settings' && (
            <SettingsPage health={health} loading={loading} />
          )}
    </main>
  </div>  
  )
}

function StatCard({
  title,
  value,
  icon,
}: {
  title: string
  value: string
  icon: ReactNode
}) {
  return (
    <div className="stat-card">
      <div className="stat-icon">{icon}</div>
      <p>{title}</p>
      <h3>{value}</h3>
    </div>
  )
}

export default App

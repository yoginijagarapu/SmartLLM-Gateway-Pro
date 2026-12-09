
import { Server, CheckCircle, AlertCircle, Activity } from 'lucide-react'

interface ProviderHealth {
  providers: Record<string, {
    provider: string
    status: string
    circuit_state: string
    failure_count: number
  }>
}

interface ProvidersPageProps {
  health: ProviderHealth | null
  loading: boolean
}

function ProvidersPage({ health, loading }: ProvidersPageProps) {
  if (loading) {
    return <div className="page-message">Loading provider information...</div>
  }

  if (!health || !health.providers) {
    return <div className="page-message">Unable to load provider information.</div>
  }

  const providers = Object.values(health.providers)

  return (
    <section className="providers-page">
      <div className="page-heading">
        <div>
          <h1>Providers</h1>
          <p>Monitor your connected LLM providers and their health.</p>
        </div>
        <Server size={28} />
      </div>

      <div className="provider-grid">
        {providers.map((provider) => {
          const isHealthy = provider.status.toLowerCase() === 'healthy'

          return (
            <article className="provider-card" key={provider.provider}>
              <div className="provider-card-header">
                <div className="provider-icon">
                  <Server size={22} />
                </div>

                <span className={`provider-status ${isHealthy ? 'healthy' : 'unhealthy'}`}>
                  {isHealthy ? (
                    <CheckCircle size={15} />
                  ) : (
                    <AlertCircle size={15} />
                  )}
                  {provider.status}
                </span>
              </div>

              <h2>{provider.provider.toUpperCase()}</h2>
              <p className="provider-description">LLM service provider</p>

              <div className="provider-details">
                <div>
                  <span>Circuit state</span>
                  <strong>{provider.circuit_state}</strong>
                </div>

                <div>
                  <span>Failure count</span>
                  <strong>{provider.failure_count}</strong>
                </div>
              </div>

              <div className="provider-card-footer">
                <Activity size={16} />
                Provider health monitoring active
              </div>
            </article>
          )
        })}
      </div>

      {providers.length === 0 && (
        <div className="page-message">No providers are currently registered.</div>
      )}
    </section>
  )
}

export default ProvidersPage

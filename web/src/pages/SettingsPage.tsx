
import { useState } from 'react'
import {
  Settings,
  Server,
  CheckCircle,
  AlertCircle,
  Save,
  RotateCcw,
  SlidersHorizontal,
} from 'lucide-react'

interface ProviderHealth {
  providers: Record<string, {
    provider: string
    status: string
    circuit_state: string
    failure_count: number
  }>
}

interface SettingsPageProps {
  health: ProviderHealth | null
  loading: boolean
}

export interface ChatPreferences {
  provider: string
  routingMode: string
  temperature: number
  maxTokens: number
}

const defaultPreferences: ChatPreferences = {
  provider: 'groq',
  routingMode: 'manual',
  temperature: 0.7,
  maxTokens: 1000,
}

function getSavedPreferences(): ChatPreferences {
  try {
    const saved = localStorage.getItem('smartllm_settings')

    if (saved) {
      return {
        ...defaultPreferences,
        ...JSON.parse(saved),
      }
    }
  } catch {
    console.error('Unable to load saved settings')
  }

  return defaultPreferences
}

function SettingsPage({ health, loading }: SettingsPageProps) {
  const [preferences, setPreferences] =
    useState<ChatPreferences>(getSavedPreferences)

  const [savedMessage, setSavedMessage] = useState('')

  function updatePreference(
    key: keyof ChatPreferences,
    value: string | number
  ) {
    setPreferences((previous) => ({
      ...previous,
      [key]: value,
    }))

    setSavedMessage('')
  }

  function saveSettings() {
    localStorage.setItem(
      'smartllm_settings',
      JSON.stringify(preferences)
    )

    setSavedMessage('Settings saved successfully.')
  }

  function resetSettings() {
    setPreferences(defaultPreferences)
    localStorage.setItem(
      'smartllm_settings',
      JSON.stringify(defaultPreferences)
    )

    setSavedMessage('Settings restored to default values.')
  }

  const providers = health?.providers
    ? Object.values(health.providers)
    : []

  return (
    <section className="settings-page">
      <div className="page-heading">
        <div>
          <h1>Settings</h1>
          <p>Manage your gateway preferences and configuration.</p>
        </div>
        <Settings size={28} />
      </div>

      <div className="settings-section">
        <div className="settings-section-heading">
          <Server size={20} />
          <div>
            <h2>Provider Configuration</h2>
            <p>View the connection health of your LLM providers.</p>
          </div>
        </div>

        {loading ? (
          <p className="settings-muted">Loading provider information...</p>
        ) : providers.length > 0 ? (
          <div className="settings-provider-list">
            {providers.map((provider) => {
              const isHealthy =
                provider.status.toLowerCase() === 'healthy'

              return (
                <div
                  className="settings-provider-card"
                  key={provider.provider}
                >
                  <div>
                    <strong>
                      {provider.provider.toUpperCase()}
                    </strong>
                    <p>
                      Circuit: {provider.circuit_state}
                      {' · '}
                      Failures: {provider.failure_count}
                    </p>
                  </div>

                  <span
                    className={`settings-status ${
                      isHealthy ? 'healthy' : 'unhealthy'
                    }`}
                  >
                    {isHealthy ? (
                      <CheckCircle size={15} />
                    ) : (
                      <AlertCircle size={15} />
                    )}
                    {provider.status}
                  </span>
                </div>
              )
            })}
          </div>
        ) : (
          <p className="settings-muted">
            Provider information is currently unavailable.
          </p>
        )}
      </div>

      <div className="settings-section">
        <div className="settings-section-heading">
          <SlidersHorizontal size={20} />
          <div>
            <h2>Chat Preferences</h2>
            <p>
              Choose the default settings for your Chat Playground.
            </p>
          </div>
        </div>

        <div className="settings-form">
          <label>
            Default Provider
            <select
              value={preferences.provider}
              onChange={(event) =>
                updatePreference('provider', event.target.value)
              }
            >
              <option value="groq">Groq</option>
              <option value="openai">OpenAI</option>
            </select>
          </label>

          <label>
            Default Routing Mode
            <select
              value={preferences.routingMode}
              onChange={(event) =>
                updatePreference('routingMode', event.target.value)
              }
            >
              <option value="manual">Manual</option>
              <option value="auto">Automatic</option>
            </select>
          </label>

          <label>
            Temperature: {preferences.temperature.toFixed(1)}
            <input
              type="range"
              min="0"
              max="2"
              step="0.1"
              value={preferences.temperature}
              onChange={(event) =>
                updatePreference(
                  'temperature',
                  Number(event.target.value)
                )
              }
            />
            <span className="settings-hint">
              Controls response creativity.
            </span>
          </label>

          <label>
            Maximum Output Tokens: {preferences.maxTokens}
            <input
              type="range"
              min="100"
              max="4000"
              step="100"
              value={preferences.maxTokens}
              onChange={(event) =>
                updatePreference(
                  'maxTokens',
                  Number(event.target.value)
                )
              }
            />
            <span className="settings-hint">
              Controls the maximum response length.
            </span>
          </label>
        </div>

        {savedMessage && (
          <p className="settings-success">{savedMessage}</p>
        )}

        <div className="settings-actions">
          <button
            className="settings-save-button"
            onClick={saveSettings}
          >
            <Save size={16} />
            Save Settings
          </button>

          <button
            className="settings-reset-button"
            onClick={resetSettings}
          >
            <RotateCcw size={16} />
            Reset Defaults
          </button>
        </div>
      </div>
    </section>
  )
}

export default SettingsPage

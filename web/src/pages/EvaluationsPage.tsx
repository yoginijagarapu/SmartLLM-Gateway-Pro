
import { useEffect, useState } from 'react'
import {
  Activity,
  CheckCircle,
  XCircle,
  Play,
  FileText,
  RefreshCw,
} from 'lucide-react'

interface EvaluationCase {
  id: number
  category: string
  question: string
  expected_answer: string
  keywords: string[]
}

interface EvaluationResult {
  test_id: number
  category: string
  question: string
  expected_answer?: string
  actual_answer?: string
  score: number
  passed: boolean
  matched_keywords?: string[]
  latency_seconds: number
  error?: string
}

interface EvaluationReport {
  provider: string
  total_cases: number
  passed_cases: number
  failed_cases: number
  average_score: number
  average_latency_seconds: number
  category_summary: Record<
    string,
    {
      total_cases: number
      average_score: number
    }
  >
  results: EvaluationResult[]
  saved_report?: {
    success: boolean
    filename: string
    file_path: string
  }
}

interface SavedReportsData {
  total_reports: number
  reports: {
    filename: string
    file_path: string
  }[]
}

function EvaluationsPage() {
  const [dataset, setDataset] = useState<EvaluationCase[]>([])
  const [savedReports, setSavedReports] = useState<SavedReportsData>({
    total_reports: 0,
    reports: [],
  })
  const [report, setReport] = useState<EvaluationReport | null>(null)
  const [provider, setProvider] = useState('groq')
  const [loading, setLoading] = useState(true)
  const [running, setRunning] = useState(false)
  const [error, setError] = useState('')

  async function loadEvaluationData() {
    setLoading(true)
    setError('')

    try {
      const [datasetResponse, reportsResponse] = await Promise.all([
        fetch('/api/v1/evaluation/dataset'),
        fetch('/api/v1/evaluation/saved-reports'),
      ])

      if (!datasetResponse.ok) {
        throw new Error('Unable to load evaluation dataset.')
      }

      if (!reportsResponse.ok) {
        throw new Error('Unable to load saved evaluation reports.')
      }

      const datasetData = await datasetResponse.json()
      const reportsData = await reportsResponse.json()

      setDataset(datasetData.dataset)
      setSavedReports(reportsData)
    } catch (err) {
      setError(
        err instanceof Error ? err.message : 'Unable to load evaluation data.'
      )
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadEvaluationData()
  }, [])

  async function runEvaluation() {
    setRunning(true)
    setError('')
    setReport(null)

    try {
      const response = await fetch(
        `/api/v1/evaluation/run?provider=${provider}`,
        {
          method: 'POST',
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Evaluation failed.')
      }

      setReport(data)

      const reportsResponse = await fetch(
        '/api/v1/evaluation/saved-reports'
      )

      if (reportsResponse.ok) {
        setSavedReports(await reportsResponse.json())
      }
    } catch (err) {
      setError(
        err instanceof Error ? err.message : 'Evaluation failed.'
      )
    } finally {
      setRunning(false)
    }
  }

  if (loading) {
    return (
      <div className="evaluation-page-message">
        Loading evaluation data...
      </div>
    )
  }

  return (
    <section className="evaluation-page">
      <div className="evaluation-heading">
        <div>
          <h1>Evaluations</h1>
          <p>Test LLM response quality and compare evaluation results.</p>
        </div>

        <button
          className="evaluation-refresh"
          onClick={loadEvaluationData}
          disabled={loading || running}
        >
          <RefreshCw size={16} />
          Refresh
        </button>
      </div>

      {error && (
        <div className="evaluation-error">
          {error}
        </div>
      )}

      <div className="evaluation-run-panel">
        <div>
          <h2>Run Automated Evaluation</h2>
          <p>
            Run all dataset questions against your selected LLM provider.
          </p>
        </div>

        <div className="evaluation-controls">
          <select
            value={provider}
            onChange={(event) => setProvider(event.target.value)}
            disabled={running}
          >
            <option value="groq">Groq</option>
            <option value="openai">OpenAI</option>
          </select>

          <button
            className="evaluation-run-button"
            onClick={runEvaluation}
            disabled={running || dataset.length === 0}
          >
            <Play size={16} />
            {running ? 'Running Evaluation...' : 'Run Evaluation'}
          </button>
        </div>
      </div>

      {running && (
        <div className="evaluation-progress">
          Evaluation is running. Please wait while the test cases are processed.
        </div>
      )}

      {report && (
        <>
          <div className="evaluation-summary-grid">
            <article className="evaluation-stat-card">
              <Activity size={22} />
              <span>Total Tests</span>
              <h2>{report.total_cases}</h2>
            </article>

            <article className="evaluation-stat-card">
              <CheckCircle size={22} />
              <span>Passed Tests</span>
              <h2>{report.passed_cases}</h2>
            </article>

            <article className="evaluation-stat-card">
              <XCircle size={22} />
              <span>Failed Tests</span>
              <h2>{report.failed_cases}</h2>
            </article>

            <article className="evaluation-stat-card">
              <Activity size={22} />
              <span>Average Score</span>
              <h2>{report.average_score.toFixed(2)}%</h2>
            </article>
          </div>

          <div className="evaluation-run-info">
            <span>Provider: <strong>{report.provider.toUpperCase()}</strong></span>
            <span>
              Average latency:{' '}
              <strong>{report.average_latency_seconds.toFixed(3)} s</strong>
            </span>
          </div>

          <div className="evaluation-section">
            <h2>Category Performance</h2>

            <div className="evaluation-category-grid">
              {Object.entries(report.category_summary).map(
                ([category, summary]) => (
                  <article className="evaluation-category-card" key={category}>
                    <h3>{category.replaceAll('_', ' ')}</h3>
                    <p>{summary.total_cases} test cases</p>
                    <strong>{summary.average_score.toFixed(2)}%</strong>
                  </article>
                )
              )}
            </div>
          </div>

          <div className="evaluation-section">
            <h2>Evaluation Results</h2>

            <div className="evaluation-results-list">
              {report.results.map((result) => (
                <article className="evaluation-result-card" key={result.test_id}>
                  <div className="evaluation-result-heading">
                    <div>
                      <span>Test #{result.test_id}</span>
                      <h3>{result.category.replaceAll('_', ' ')}</h3>
                    </div>

                    <span
                      className={`evaluation-result-status ${
                        result.passed ? 'passed' : 'failed'
                      }`}
                    >
                      {result.passed ? 'Passed' : 'Failed'}
                    </span>
                  </div>

                  <p className="evaluation-question">
                    {result.question}
                  </p>

                  {result.expected_answer && (
                    <p>
                      <strong>Expected:</strong> {result.expected_answer}
                    </p>
                  )}

                  {result.actual_answer && (
                    <p>
                      <strong>Actual:</strong> {result.actual_answer}
                    </p>
                  )}

                  {result.matched_keywords && (
                    <p>
                      <strong>Matched keywords:</strong>{' '}
                      {result.matched_keywords.join(', ') || 'None'}
                    </p>
                  )}

                  {result.error && (
                    <p className="evaluation-error">
                      {result.error}
                    </p>
                  )}

                  <div className="evaluation-result-footer">
                    <span>Score: {result.score.toFixed(2)}%</span>
                    <span>Latency: {result.latency_seconds.toFixed(3)} s</span>
                  </div>
                </article>
              ))}
            </div>
          </div>
        </>
      )}

      <div className="evaluation-section">
        <h2>Evaluation Dataset</h2>
        <p className="evaluation-muted">
          {dataset.length} test cases available
        </p>

        <div className="evaluation-table-wrapper">
          <table className="evaluation-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Category</th>
                <th>Question</th>
                <th>Expected Answer</th>
                <th>Keywords</th>
              </tr>
            </thead>

            <tbody>
              {dataset.map((item) => (
                <tr key={item.id}>
                  <td>{item.id}</td>
                  <td>{item.category.replaceAll('_', ' ')}</td>
                  <td>{item.question}</td>
                  <td>{item.expected_answer}</td>
                  <td>{item.keywords.join(', ')}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="evaluation-section">
        <h2>
          <FileText size={19} />
          Saved Evaluation Reports
        </h2>

        <p className="evaluation-muted">
          {savedReports.total_reports} saved reports
        </p>

        <div className="evaluation-saved-list">
          {savedReports.reports.map((savedReport) => (
            <div
              className="evaluation-saved-item"
              key={savedReport.filename}
            >
              <FileText size={18} />
              <span>{savedReport.filename}</span>
            </div>
          ))}

          {savedReports.reports.length === 0 && (
            <p className="evaluation-muted">
              No saved reports yet. Run an evaluation to create one.
            </p>
          )}
        </div>
      </div>
    </section>
  )
}

export default EvaluationsPage

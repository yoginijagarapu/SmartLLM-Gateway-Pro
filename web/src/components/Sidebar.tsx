
import {
  LayoutDashboard,
  MessageSquare,
  Server,
  BarChart3,
  FlaskConical,
  Bot,
  Settings,
} from 'lucide-react'
import './Sidebar.css'

interface SidebarProps {
  activePage: string
  onNavigate: (page: string) => void
}

const navigationItems = [
  { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { id: 'chat', label: 'Chat Playground', icon: MessageSquare },
  { id: 'providers', label: 'Providers', icon: Server },
  { id: 'usage', label: 'Usage & Analytics', icon: BarChart3 },
  { id: 'evaluations', label: 'Evaluations', icon: FlaskConical },
  { id: 'agent', label: 'AI Agent', icon: Bot },
  { id: 'settings', label: 'Settings', icon: Settings },
]

function Sidebar({ activePage, onNavigate }: SidebarProps) {
  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <div className="sidebar-logo">
          <Bot size={23} />
        </div>
        <div>
          <h2>SmartLLM</h2>
          <p>Gateway Pro</p>
        </div>
      </div>

      <p className="sidebar-section-label">WORKSPACE</p>

      <nav className="sidebar-nav">
        {navigationItems.map((item) => {
          const Icon = item.icon

          return (
            <button
              key={item.id}
              className={`nav-item ${activePage === item.id ? 'active' : ''}`}
              onClick={() => onNavigate(item.id)}
            >
              <Icon size={19} />
              <span>{item.label}</span>
            </button>
          )
        })}
      </nav>

      <div className="sidebar-footer">
        <span className="sidebar-status-dot" />
        Backend services
        <strong>Connected</strong>
      </div>
    </aside>
  )
}

export default Sidebar

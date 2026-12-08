import { useMemo, useState } from 'react'
import { Navigate, NavLink, Route, Routes, useLocation, useNavigate } from 'react-router-dom'
import {
  Activity,
  AlertTriangle,
  Anchor,
  ArrowDownRight,
  ArrowUpRight,
  Bell,
  CalendarDays,
  ChevronDown,
  CircleHelp,
  Crosshair,
  Database,
  Download,
  Filter,
  Layers3,
  MapPin,
  Menu,
  MoreHorizontal,
  Moon,
  Search,
  Settings2,
  ShieldCheck,
  SlidersHorizontal,
  Sun,
  Target,
  Waves,
  X,
} from 'lucide-react'

type Status = 'Needs review' | 'Matched' | 'Explained'
type Detection = {
  id: string
  name: string
  type: string
  location: string
  confidence: number
  status: Status
  risk: number
  distance: string
  time: string
  heading: number
  speed: number
  movement: 'Under way' | 'Loitering'
}

const detections: Detection[] = [
  { id: 'SAR-2048', name: 'Unidentified contact', type: 'Cargo', location: '13.842° N, 80.318° E', confidence: 94, status: 'Needs review', risk: 82, distance: '1.8 nm', time: '−18 min', heading: 68, speed: 12.4, movement: 'Under way' },
  { id: 'SAR-2047', name: 'Coastal freighter', type: 'Cargo', location: '13.916° N, 80.246° E', confidence: 89, status: 'Matched', risk: 24, distance: '0.3 nm', time: '+04 min', heading: 142, speed: 8.2, movement: 'Under way' },
  { id: 'SAR-2046', name: 'Unidentified contact', type: 'Tanker', location: '13.774° N, 80.441° E', confidence: 91, status: 'Needs review', risk: 67, distance: '3.2 nm', time: '−42 min', heading: 258, speed: 2.1, movement: 'Loitering' },
  { id: 'SAR-2045', name: 'Fishing vessel', type: 'Fishing', location: '13.682° N, 80.186° E', confidence: 86, status: 'Explained', risk: 18, distance: '0.8 nm', time: '+09 min', heading: 310, speed: 6.7, movement: 'Under way' },
  { id: 'SAR-2044', name: 'Bulk carrier', type: 'Cargo', location: '13.625° N, 80.359° E', confidence: 97, status: 'Matched', risk: 12, distance: '0.2 nm', time: '+02 min', heading: 24, speed: 14.8, movement: 'Under way' },
]

const navItems = [
  { label: 'Overview', path: '/overview', icon: Activity },
  { label: 'Map Explorer', path: '/map', icon: MapPin },
  { label: 'Detections', path: '/detections', icon: Target, count: '24' },
  { label: 'Alerts & Review', path: '/alerts', icon: AlertTriangle, count: '8' },
]
const managementItems = [
  { label: 'Scenes', path: '/scenes', icon: Layers3 },
  { label: 'Analytics', path: '/analytics', icon: Waves },
  { label: 'Data Sources', path: '/data-sources', icon: Database },
]

function App() {
  return (
    <Routes>
      <Route path="/" element={<Navigate to="/overview" replace />} />
      <Route path="/overview" element={<AppShell />} />
      <Route path="/map" element={<AppShell />} />
      <Route path="/detections" element={<AppShell />} />
      <Route path="/alerts" element={<AppShell />} />
      <Route path="/scenes" element={<AppShell />} />
      <Route path="/analytics" element={<AppShell />} />
      <Route path="/data-sources" element={<AppShell />} />
      <Route path="/settings" element={<AppShell />} />
      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  )
}

function AppShell() {
  const [darkMode, setDarkMode] = useState(true)
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const [selected, setSelected] = useState<Detection | null>(null)
  const [filterOpen, setFilterOpen] = useState(false)
  const [noticeVisible, setNoticeVisible] = useState(true)
  const [query, setQuery] = useState('')
  const location = useLocation()
  const navigate = useNavigate()
  const active = location.pathname === '/overview' ? 'Overview' : 'Workspace'

  const filteredDetections = useMemo(
    () => detections.filter((item) => `${item.id} ${item.name} ${item.type}`.toLowerCase().includes(query.toLowerCase())),
    [query],
  )

  return (
    <div className={`app ${darkMode ? 'theme-dark' : 'theme-light'}`}>
      <aside className={`sidebar ${sidebarOpen ? '' : 'sidebar-collapsed'}`}>
        <div className="brand">
          <div className="brand-mark"><img src="/brand/mark.svg" alt="" /></div>
          {sidebarOpen && <div><strong>mariscope</strong><span>MARITIME INTELLIGENCE</span></div>}
          {sidebarOpen && <button className="icon-btn sidebar-toggle" onClick={() => setSidebarOpen(false)} aria-label="Collapse navigation"><Menu size={18} /></button>}
        </div>
        {!sidebarOpen && <button className="icon-btn expand-btn" onClick={() => setSidebarOpen(true)} aria-label="Expand navigation"><Menu size={19} /></button>}
        {sidebarOpen && <div className="workspace-switcher"><div className="workspace-icon">AI</div><div><span>Workspace</span><strong>Coastal Watch</strong></div><ChevronDown size={16} /></div>}
        <nav>
          {sidebarOpen && <p className="nav-label">Monitor</p>}
          {navItems.map((item) => <NavItem key={item.label} item={item} collapsed={!sidebarOpen} />)}
          {sidebarOpen && <p className="nav-label management-label">Manage</p>}
          {managementItems.map((item) => <NavItem key={item.label} item={item} collapsed={!sidebarOpen} />)}
        </nav>
        <div className="sidebar-bottom">
          {sidebarOpen && <div className="help-card"><CircleHelp size={17} /><div><strong>Need a hand?</strong><span>Read the analyst guide</span></div><ArrowUpRight size={14} /></div>}
          <NavItem item={{ label: 'Settings', path: '/settings', icon: Settings2 }} collapsed={!sidebarOpen} />
          {sidebarOpen && <div className="profile"><div className="avatar">DS</div><div><strong>Dasari S.</strong><span>Analyst</span></div><MoreHorizontal size={17} /></div>}
        </div>
      </aside>

      <main className="main">
        <header className="topbar">
          <button className="mobile-menu icon-btn" onClick={() => setSidebarOpen(!sidebarOpen)} aria-label="Toggle navigation"><Menu size={20} /></button>
          <div className="breadcrumbs"><span>Workspace</span><span>/</span><strong>{routeTitle(location.pathname)}</strong></div>
          <div className="top-actions">
            <label className="global-search"><Search size={16} /><input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search detections..." /><kbd>⌘ K</kbd></label>
            <button className="icon-btn" aria-label="Notifications"><Bell size={18} /><i className="notification-dot" /></button>
            <button className="icon-btn theme-toggle" onClick={() => setDarkMode(!darkMode)} aria-label="Toggle theme">{darkMode ? <Sun size={18} /> : <Moon size={18} />}</button>
          </div>
        </header>

        <div className="content">
          {location.pathname === '/overview' ? <><section className="page-heading">
            <div><div className="eyebrow"><span className="live-dot" /> DATA AS OF 27 OCT 2026 · 09:42 UTC</div><h1>Good morning, Dasari <span>✦</span></h1><p>Here is what is happening across your monitored areas.</p></div>
            <div className="heading-actions"><span className="demo-badge"><span /> Synthetic demo data</span><button className="secondary-btn"><CalendarDays size={16} /> Last 7 days <ChevronDown size={15} /></button></div>
          </section>

          {noticeVisible && <div className="notice"><ShieldCheck size={18} /><span><strong>Human review required.</strong> This workspace is decision support — every alert needs analyst confirmation before action.</span><button aria-label="Dismiss notice" onClick={() => setNoticeVisible(false)}><X size={15} /></button></div>}
          <section className="metric-grid">
            <MetricCard label="Scenes processed" value="128" delta="+12.4%" trend="up" icon={<Layers3 size={18} />} />
            <MetricCard label="Vessels detected" value="1,284" delta="+8.7%" trend="up" icon={<Target size={18} />} />
            <MetricCard label="Matched to AIS" value="91.6%" delta="+2.1%" trend="up" icon={<Crosshair size={18} />} accent="green" />
            <MetricCard label="Potential unmatched" value="108" delta="−14.2%" trend="down" icon={<AlertTriangle size={18} />} accent="amber" />
          </section>

          <section className="dashboard-grid">
            <div className="panel map-panel">
              <PanelHeader title="Surveillance overview" subtitle="Bay of Bengal · 13.72° N, 80.28° E" action={<button className="text-btn" onClick={() => navigate('/map')}>Open map <ArrowUpRight size={14} /></button>} />
              <div className="map">
                <div className="map-grid" />
                <div className="map-label label-water">BAY OF BENGAL</div><div className="map-label label-coast">INDIA</div>
                <div className="land-shape" /><div className="map-route route-one" /><div className="map-route route-two" />
                <MovementTrack left="31%" top="32%" angle="-38deg" risk="low" /><MovementTrack left="49%" top="45%" angle="-25deg" risk="high" /><MovementTrack left="64%" top="28%" angle="165deg" risk="medium" /><MovementTrack left="72%" top="64%" angle="135deg" risk="low" /><MovementTrack left="43%" top="72%" angle="-82deg" risk="high" />
                <MapMarker x="31%" y="32%" risk="low" detection={detections[0]} onSelect={setSelected} /><MapMarker x="49%" y="45%" risk="high" detection={detections[1]} onSelect={setSelected} /><MapMarker x="64%" y="28%" risk="medium" detection={detections[2]} onSelect={setSelected} /><MapMarker x="72%" y="64%" risk="low" detection={detections[3]} onSelect={setSelected} /><MapMarker x="43%" y="72%" risk="high" detection={detections[4]} onSelect={setSelected} />
                <div className="map-legend"><span><i className="legend-dot green" /> Matched</span><span><i className="legend-dot red" /> Needs review</span><span><i className="legend-line" /> Recent movement</span><span><i className="legend-arrow" /> Projected course</span></div>
                <div className="map-controls"><button aria-label="Layers"><Layers3 size={16} /></button><button aria-label="Zoom in">+</button><button aria-label="Zoom out">−</button></div>
              </div>
            </div>
            <div className="panel trend-panel">
              <PanelHeader title="Alerts over time" subtitle="Potential unmatched vessels" action={<button className="icon-btn"><MoreHorizontal size={18} /></button>} />
              <div className="trend-summary"><strong>36</strong><span className="trend-positive"><ArrowDownRight size={14} /> 14.2% <small>vs previous period</small></span></div>
              <div className="chart"><div className="chart-y"><span>12</span><span>8</span><span>4</span><span>0</span></div><div className="chart-area"><div className="chart-lines" /><svg viewBox="0 0 500 170" preserveAspectRatio="none" aria-label="Alert trend chart"><path d="M0,144 C35,140 41,105 76,113 S111,80 140,98 S170,135 198,117 S230,93 255,99 S290,76 321,91 S352,123 376,104 S411,40 436,59 S469,87 500,45" fill="none" stroke="currentColor" strokeWidth="3" /></svg><div className="chart-x"><span>21 Oct</span><span>23 Oct</span><span>25 Oct</span><span>27 Oct</span></div></div></div>
              <div className="trend-foot"><span><i className="legend-dot amber" /> Alerts</span><span>Peak: 11 alerts</span></div>
            </div>
          </section>

          <section className="panel detections-panel">
            <div className="table-heading"><div><h2>Recent detections</h2><p>Review the latest vessel observations from your monitored areas.</p></div><div className="table-actions"><button className="secondary-btn" onClick={() => setFilterOpen(!filterOpen)}><Filter size={15} /> Filter <span className="filter-count">2</span></button><button className="secondary-btn"><Download size={15} /> Export</button><button className="primary-btn" onClick={() => navigate('/detections')}>View all <ArrowUpRight size={15} /></button></div></div>
            {filterOpen && <div className="filter-row"><span>Showing: All vessel types</span><span>Confidence: Above 80%</span><button className="text-btn" onClick={() => { setQuery(''); setFilterOpen(false) }}>Clear filters</button></div>}
            <div className="table-wrap"><table><thead><tr><th>Detection</th><th>Location</th><th>Detection confidence</th><th>Match status</th><th>Risk score</th><th>Last updated</th><th /></tr></thead><tbody>{filteredDetections.map((item) => <tr key={item.id} onClick={() => setSelected(item)}><td><div className="detection-name"><span className={`vessel-icon ${item.status === 'Needs review' ? 'alert' : ''}`}><Anchor size={14} /></span><div><strong>{item.id}</strong><span>{item.name} · {item.type}</span></div></div></td><td className="mono">{item.location}</td><td><div className="confidence"><div className="progress"><span style={{ width: `${item.confidence}%` }} /></div><strong>{item.confidence}%</strong></div></td><td><StatusPill status={item.status} /></td><td><div className={`risk ${item.risk > 60 ? 'high' : item.risk > 30 ? 'medium' : 'low'}`}><span>{item.risk}</span><small>/ 100</small></div></td><td className="muted-cell">{item.time} <span>· 4 min ago</span></td><td><button className="icon-btn" aria-label={`More options for ${item.id}`} onClick={(event) => event.stopPropagation()}><MoreHorizontal size={17} /></button></td></tr>)}</tbody></table></div>
            <div className="table-footer"><span>Showing 5 of 1,284 detections</span><button className="text-btn" onClick={() => navigate('/detections')}>View detection queue <ArrowUpRight size={14} /></button></div>
          </section>
          <p className="disclaimer"><AlertTriangle size={14} /> An AIS mismatch is an alert for review, not proof of wrongdoing.</p></> : <ComingSoonContent title={routeTitle(location.pathname)} />}
        </div>
      </main>
      {selected && <div className="drawer-backdrop" onClick={() => setSelected(null)}><aside className="detail-drawer" onClick={(event) => event.stopPropagation()}><div className="drawer-top"><span className="eyebrow">DETECTION DETAIL</span><button className="icon-btn" onClick={() => setSelected(null)}><X size={18} /></button></div><div className="drawer-title"><div className="vessel-icon alert"><Anchor size={18} /></div><div><h2>{selected.id}</h2><p>{selected.name} · {selected.type}</p></div></div><StatusPill status={selected.status} /><div className="risk-card"><span>Risk score</span><strong>{selected.risk}<small>/100</small></strong><div className="risk-meter"><i style={{ width: `${selected.risk}%` }} /></div><p>Prioritises this vessel for human review.</p></div><div className="movement-card"><div className="movement-card-title"><Waves size={16} /><strong>Movement &amp; projected course</strong></div><div className="movement-grid"><DetailRow label="Heading" value={`${selected.heading}° · ${headingLabel(selected.heading)}`} /><DetailRow label="Speed over ground" value={`${selected.speed} kn`} /><DetailRow label="Status" value={selected.movement} /></div><p>Projected direction follows the latest AIS heading. A confirmed destination requires destination/route data from the vessel or AIS provider.</p></div><DetailRow label="Detection confidence" value={`${selected.confidence}%`} /><DetailRow label="Coordinates" value={selected.location} mono /><DetailRow label="Nearest AIS distance" value={selected.distance} /><DetailRow label="SAR acquisition" value="27 Oct 2026 · 08:54 UTC" /><DetailRow label="AIS record time" value={`27 Oct 2026 · 09:12 UTC (${selected.time})`} /><div className="drawer-note"><AlertTriangle size={16} /><span>An AIS mismatch is an alert for review, not proof of wrongdoing.</span></div><button className="primary-btn full-btn">Open full investigation <ArrowUpRight size={15} /></button></aside></div>}
    </div>
  )
}

function NavItem({ item, collapsed }: { item: { label: string; path: string; icon: typeof Activity; count?: string }; collapsed: boolean }) {
  const Icon = item.icon
  return <NavLink to={item.path} className={({ isActive }) => `nav-item ${isActive ? 'active' : ''} ${collapsed ? 'collapsed' : ''}`} title={collapsed ? item.label : undefined} aria-label={item.label}><Icon size={18} /><span>{item.label}</span>{item.count && <em aria-hidden="true">{item.count}</em>}</NavLink>
}
function routeTitle(path: string) {
  const titles: Record<string, string> = {
    '/overview': 'Overview',
    '/map': 'Map Explorer',
    '/detections': 'Detections',
    '/alerts': 'Alerts & Review',
    '/scenes': 'Scenes',
    '/analytics': 'Analytics',
    '/data-sources': 'Data Sources',
    '/settings': 'Settings',
  }
  return titles[path] ?? 'Page not found'
}
function ComingSoonContent({ title }: { title: string }) {
  return <section className="page-heading"><div><div className="eyebrow">WORKSPACE</div><h1>{title}</h1><p>This workspace page is coming soon.</p></div></section>
}
function NotFoundPage() {
  return <div className="app theme-dark"><main className="main"><div className="content"><div className="page-heading"><div><div className="eyebrow">ERROR 404</div><h1>Page not found</h1><p>The requested workspace page does not exist.</p></div></div></div></main></div>
}
function MetricCard({ label, value, delta, trend, icon, accent = 'blue' }: { label: string; value: string; delta: string; trend: 'up' | 'down'; icon: React.ReactNode; accent?: string }) {
  return <div className={`metric-card ${accent}`}><div className="metric-top"><span>{label}</span><div className="metric-icon">{icon}</div></div><div className="metric-value">{value}</div><div className={`metric-delta ${trend === 'down' ? 'positive' : ''}`}>{trend === 'up' ? <ArrowUpRight size={14} /> : <ArrowDownRight size={14} />} {delta} <span>vs last 7 days</span></div></div>
}
function PanelHeader({ title, subtitle, action }: { title: string; subtitle: string; action: React.ReactNode }) {
  return <div className="panel-header"><div><h2>{title}</h2><p>{subtitle}</p></div>{action}</div>
}
function MapMarker({ x, y, risk, detection, onSelect }: { x: string; y: string; risk: 'low' | 'medium' | 'high'; detection: Detection; onSelect: (detection: Detection) => void }) {
  return <button className={`map-marker ${risk}`} style={{ left: x, top: y, '--course': `${detection.heading}deg` } as React.CSSProperties} aria-label={`${detection.id}, ${headingLabel(detection.heading)} projected course`} onClick={() => onSelect(detection)}><span /></button>
}
function MovementTrack({ left, top, angle, risk }: { left: string; top: string; angle: string; risk: 'low' | 'medium' | 'high' }) {
  return <div className={`movement-track ${risk}`} style={{ left, top, transform: `rotate(${angle})` }} aria-hidden="true" />
}
function headingLabel(heading: number) {
  if (heading >= 337.5 || heading < 22.5) return 'north'
  if (heading < 67.5) return 'north-east'
  if (heading < 112.5) return 'east'
  if (heading < 157.5) return 'south-east'
  if (heading < 202.5) return 'south'
  if (heading < 247.5) return 'south-west'
  if (heading < 292.5) return 'west'
  return 'north-west'
}
function StatusPill({ status }: { status: Status }) {
  const icon = status === 'Matched' ? <ShieldCheck size={13} /> : status === 'Explained' ? <ShieldCheck size={13} /> : <AlertTriangle size={13} />
  return <span className={`status-pill ${status.toLowerCase().replace(' ', '-')}`}>{icon}{status}</span>
}
function DetailRow({ label, value, mono = false }: { label: string; value: string; mono?: boolean }) {
  return <div className="detail-row"><span>{label}</span><strong className={mono ? 'mono' : ''}>{value}</strong></div>
}

export default App

import { useEffect, useState } from 'react'
import {
  getInventorySummary,
  getDemandForecast,
  getDecisionRecommendations,
  getSupplierMetricsSummary,
  type InventoryOptimizationSummary,
  type DemandForecastingResponse,
  type DecisionIntelligenceResponse,
  type SupplierMetricsSummary,
} from './services/dashboard'
import Login from './components/Login'
import UserManagement from './components/UserManagement'
import SupplierIntelligence from './components/SupplierIntelligence'
import DemandForecasting from './components/DemandForecasting'
import InventoryOptimization from './components/InventoryOptimization'
import DecisionIntelligence from './components/DecisionIntelligence'
import { logout, type AuthResponse } from './services/auth'
import {
  LayoutDashboard,
  Truck,
  TrendingUp,
  Package,
  BrainCircuit,
  Users,
  Bell,
  Search,
  Activity,
  Menu,
  X,
  LogOut,
} from 'lucide-react'

const navigation = [
  { name: 'Executive Overview', icon: LayoutDashboard },
  { name: 'Supplier Intelligence', icon: Truck },
  { name: 'Demand Forecasting', icon: TrendingUp },
  { name: 'Inventory Optimization', icon: Package },
  { name: 'Decision Intelligence', icon: BrainCircuit },
]

const adminNavigation = [
  { name: 'User Management', icon: Users },
]

const metrics = [
  { label: 'Total Suppliers', description: 'registered suppliers', icon: Truck },
  { label: 'On-Time Delivery', description: 'based on completed deliveries', icon: Activity },
  { label: 'Demand Forecast', description: 'units ? next 14 days ? historical demo', icon: TrendingUp },
  { label: 'Inventory Risk', description: 'products at stockout risk ? historical simulation', icon: Package },
]

function App() {
  const [activePage, setActivePage] = useState('Executive Overview')
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const [isAuthenticated, setIsAuthenticated] = useState(() => Boolean(localStorage.getItem('access_token')))
  const [currentUser, setCurrentUser] = useState<AuthResponse['user'] | null>(() => {
    const savedUser = localStorage.getItem('user')
    return savedUser ? JSON.parse(savedUser) as AuthResponse['user'] : null
  })
  const [inventorySummary, setInventorySummary] = useState<InventoryOptimizationSummary | null>(null)
  const [inventoryLoading, setInventoryLoading] = useState(true)
  const [inventoryError, setInventoryError] = useState("")
  const [demandForecast, setDemandForecast] = useState<DemandForecastingResponse | null>(null)
  const [forecastLoading, setForecastLoading] = useState(true)
  const [forecastError, setForecastError] = useState("")
  const [decisionData, setDecisionData] = useState<DecisionIntelligenceResponse | null>(null)
  const [decisionLoading, setDecisionLoading] = useState(true)
  const [decisionError, setDecisionError] = useState("")
  const [supplierMetrics, setSupplierMetrics] = useState<SupplierMetricsSummary | null>(null)
  const [supplierLoading, setSupplierLoading] = useState(true)
  const [supplierError, setSupplierError] = useState("")

  useEffect(() => {
    if (!isAuthenticated) return

    async function loadInventorySummary() {
      try {
        setInventoryLoading(true)
        const data = await getInventorySummary()
        setInventorySummary(data)
        setInventoryError("")
      } catch (error) {
        console.error("Failed to load inventory summary:", error)
        setInventoryError("Unable to load inventory data. Please log in.")
      } finally {
        setInventoryLoading(false)
      }
    }

    loadInventorySummary()
  }, [isAuthenticated])

  useEffect(() => {
    if (!isAuthenticated) return

    async function loadDemandForecast() {
      try {
        setForecastLoading(true)
        const data = await getDemandForecast(14)
        setDemandForecast(data)
        setForecastError("")
      } catch (error) {
        console.error("Failed to load demand forecast:", error)
        setForecastError("Unable to load demand forecast.")
      } finally {
        setForecastLoading(false)
      }
    }

    loadDemandForecast()
  }, [isAuthenticated])
  useEffect(() => {
    if (!isAuthenticated) return

    async function loadDecisionRecommendations() {
      try {
        setDecisionLoading(true)
        const data = await getDecisionRecommendations()
        setDecisionData(data)
        setDecisionError("")
      } catch (error) {
        console.error("Failed to load decision recommendations:", error)
        setDecisionError("Unable to load decision recommendations.")
      } finally {
        setDecisionLoading(false)
      }
    }

    loadDecisionRecommendations()
  }, [isAuthenticated])

  useEffect(() => {
    if (!isAuthenticated) return

    async function loadSupplierMetrics() {
      try {
        setSupplierLoading(true)
        const data = await getSupplierMetricsSummary()
        setSupplierMetrics(data)
        setSupplierError("")
      } catch (error) {
        console.error("Failed to load supplier metrics:", error)
        setSupplierError("Unable to load supplier metrics.")
      } finally {
        setSupplierLoading(false)
      }
    }

    loadSupplierMetrics()
  }, [isAuthenticated])

  const decisionTotal = decisionData?.total_recommendations ?? 0
  const decisionHigh = decisionData?.high_count ?? 0
  const decisionMedium = decisionData?.medium_count ?? 0
  const decisionCritical = decisionData?.critical_count ?? 0
  const decisionHighWidth = decisionTotal > 0 ? (decisionHigh / decisionTotal) * 100 : 0
  const decisionMediumWidth = decisionTotal > 0 ? (decisionMedium / decisionTotal) * 100 : 0
  const decisionCriticalWidth = decisionTotal > 0 ? (decisionCritical / decisionTotal) * 100 : 0
  const handleLogout = () => {
    logout()
    setCurrentUser(null)
    setIsAuthenticated(false)
    setActivePage('Executive Overview')
  }

  if (!isAuthenticated) {
    return <Login onLoginSuccess={(user) => { setCurrentUser(user); setIsAuthenticated(true) }} />
  }

  return (
    <div className="min-h-screen bg-[#080d19] text-slate-100">
      {sidebarOpen && (
        <button
          aria-label="Close sidebar"
          onClick={() => setSidebarOpen(false)}
          className="fixed inset-0 z-40 bg-black/60 lg:hidden"
        />
      )}

      <aside className={`fixed inset-y-0 left-0 z-50 flex w-64 flex-col border-r border-white/[0.07] bg-[#0c1424] transition-transform duration-300 lg:translate-x-0 ${sidebarOpen ? 'translate-x-0' : '-translate-x-full'}`}>
        <div className="flex h-20 items-center gap-3 border-b border-white/[0.07] px-6">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-cyan-400/10 text-cyan-400">
            <BrainCircuit size={23} />
          </div>
          <div>
            <h1 className="text-sm font-bold tracking-wide text-white">SUPPLYCHAIN</h1>
            <p className="text-[10px] font-medium tracking-[0.2em] text-cyan-400">INTELLIGENCE</p>
          </div>
        </div>

        <div className="px-5 pb-3 pt-8">
          <p className="text-[10px] font-semibold uppercase tracking-[0.18em] text-slate-500">Workspace</p>
        </div>

        <nav className="flex-1 space-y-1 px-3">
          {[...navigation, ...(currentUser?.role === 'admin' ? adminNavigation : [])].map((item) => {
            const Icon = item.icon
            const active = activePage === item.name

            return (
              <button
                key={item.name}
                onClick={() => {
                  setActivePage(item.name)
                  setSidebarOpen(false)
                }}
                className={`flex w-full items-center gap-3 rounded-lg px-3 py-3 text-left text-[13px] font-medium transition ${
                  active
                    ? 'bg-cyan-400/10 text-cyan-300'
                    : 'text-slate-400 hover:bg-white/[0.04] hover:text-white'
                }`}
              >
                <Icon size={18} />
                {item.name}
                {active && <span className="ml-auto h-1.5 w-1.5 rounded-full bg-cyan-400" />}
              </button>
            )
          })}
        </nav>

        <div className="border-t border-white/[0.07] p-4">
          <div className="flex items-center gap-3 rounded-xl bg-white/[0.035] p-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-full bg-cyan-400/15 text-xs font-bold text-cyan-300">{(currentUser?.email?.[0] ?? "U").toUpperCase()}</div>
            <div className="min-w-0">
              <p className="text-xs font-semibold text-white">{currentUser?.email ?? "Signed-in User"}</p>
              <p className="text-[10px] text-slate-500">{currentUser?.role === "admin" ? "Administrator" : currentUser?.role === "analyst" ? "Analyst" : "User"}</p>
            </div>
            <span className="ml-auto h-2 w-2 rounded-full bg-emerald-400" />
          </div>
        </div>
      </aside>

      <main className="min-h-screen lg:ml-64">
        <header className="sticky top-0 z-30 flex h-20 items-center justify-between border-b border-white/[0.07] bg-[#080d19]/90 px-5 backdrop-blur-xl sm:px-8">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setSidebarOpen(!sidebarOpen)}
              className="rounded-lg p-2 text-slate-400 hover:bg-white/5 lg:hidden"
              aria-label="Toggle sidebar"
            >
              {sidebarOpen ? <X size={21} /> : <Menu size={21} />}
            </button>
            <div>
              <p className="text-[10px] font-medium uppercase tracking-[0.16em] text-slate-500">SupplyChain Intelligence / Workspace</p>
              <h2 className="mt-1 text-sm font-semibold text-white sm:text-base">{activePage}</h2>
            </div>
          </div>

          <div className="flex items-center gap-3 sm:gap-5">
            <div className="hidden items-center gap-2 rounded-lg border border-white/10 bg-white/[0.03] px-3 py-2 md:flex">
              <Search size={15} className="text-slate-500" />
              <input placeholder="Search..." className="w-28 bg-transparent text-xs text-white outline-none placeholder:text-slate-500" />
              <span className="rounded border border-white/10 px-1.5 py-0.5 text-[9px] text-slate-500">? K</span>
            </div>
            <button aria-label="Notifications" className="relative rounded-lg p-2 text-slate-400 hover:bg-white/5 hover:text-white">
              <Bell size={19} />
              <span className="absolute right-1.5 top-1.5 h-1.5 w-1.5 rounded-full bg-cyan-400" />
            </button>
            <div className="hidden h-8 w-px bg-white/10 sm:block" />
            <span className="hidden text-xs text-slate-400 sm:block">System status <span className="ml-1 text-emerald-400">? Operational</span></span>
            <button
              onClick={handleLogout}
              className="flex items-center gap-2 rounded-lg border border-white/10 px-3 py-2 text-xs font-medium text-slate-300 transition hover:border-red-400/30 hover:bg-red-400/10 hover:text-red-300"
            >
              <LogOut size={15} />
              <span>Sign out</span>
            </button>
          </div>
        </header>

        <div className="mx-auto max-w-[1500px] p-5 sm:p-8">
          {activePage === "User Management" && currentUser?.role === "admin" ? (
            <UserManagement currentUserId={currentUser.id} isSuperAdmin={currentUser.is_super_admin} />
          ) : activePage === "Supplier Intelligence" ? (
            <SupplierIntelligence />
          ) : activePage === "Demand Forecasting" ? (
            <DemandForecasting />
          ) : activePage === "Inventory Optimization" ? (
            <InventoryOptimization />
          ) : activePage === "Decision Intelligence" ? (
            <DecisionIntelligence />
          ) : (
          <>
          <div className="mb-8 flex flex-wrap items-end justify-between gap-4">
            <div>
              <p className="text-xs font-medium text-cyan-400">BUSINESS OVERVIEW</p>
              <h1 className="mt-2 text-2xl font-bold tracking-tight text-white sm:text-3xl">Executive Dashboard</h1>
              <p className="mt-2 text-sm text-slate-400">Monitor your supply chain performance and operational health.</p>
            </div>
          </div>

          <div className="mb-6 grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
            {metrics.map((metric) => {
              const Icon = metric.icon
              return (
                <div key={metric.label} className="rounded-xl border border-white/[0.07] bg-[#101a2b] p-5 transition hover:border-cyan-400/30">
                  <div className="flex items-center justify-between">
                    <p className="text-xs font-medium text-slate-400">{metric.label}</p>
                    <div className="rounded-lg bg-cyan-400/10 p-2 text-cyan-400"><Icon size={17} /></div>
                  </div>
                  <div className="mt-5 flex items-end justify-between gap-2">
                    <h3 className="text-2xl font-bold tracking-tight text-white">
                      {metric.label === 'Total Suppliers'
                        ? (supplierLoading ? '...' : supplierError ? 'N/A' : supplierMetrics?.total_suppliers?.toLocaleString() ?? 'N/A')
                        : metric.label === 'On-Time Delivery'
                          ? (supplierLoading ? '...' : supplierError ? 'N/A' : supplierMetrics?.on_time_delivery_rate == null ? 'N/A' : `${supplierMetrics.on_time_delivery_rate.toFixed(2)}%`)
                          : metric.label === 'Inventory Risk'
                            ? (inventoryLoading ? '...' : inventoryError ? 'N/A' : inventorySummary?.products_with_stockouts?.toLocaleString() ?? 'N/A')
                            : (forecastLoading ? '...' : forecastError ? 'N/A' : demandForecast?.forecast.reduce(
                                (total, day) => total + day.predicted_demand_rounded,
                                0,
                              ).toLocaleString() ?? 'N/A')}
                    </h3>

                  </div>
                  <p className="mt-2 text-[11px] text-slate-500">{metric.description}</p>
                </div>
              )
            })}
          </div>

          <div className="grid grid-cols-1 gap-5 xl:grid-cols-3">
            <section className="rounded-xl border border-white/[0.07] bg-[#101a2b] p-6 xl:col-span-2">
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="text-sm font-semibold text-white">Supply Chain Performance</h3>
                  <p className="mt-1 text-xs text-slate-500">Operational intelligence overview</p>
                </div>
                <span className="rounded-md border border-white/10 px-3 py-1.5 text-[10px] text-slate-400">Overview</span>
              </div>
              <div className="mt-8 grid grid-cols-1 gap-4 sm:grid-cols-2">
                <div className="rounded-lg bg-[#0b1423] p-5">
                  <p className="text-xs text-slate-400">Supplier on-time delivery rate</p>
                  <p className="mt-3 text-3xl font-bold text-white">
                    {supplierLoading ? "..." : supplierError ? "N/A" : supplierMetrics?.on_time_delivery_rate == null ? "N/A" : supplierMetrics.on_time_delivery_rate.toFixed(2)}
                    {supplierMetrics?.on_time_delivery_rate != null && !supplierLoading && !supplierError && <span className="text-lg text-slate-400">%</span>}
                  </p>
                  <div className="mt-4 h-2 overflow-hidden rounded-full bg-white/5">
                    <div
                      className="h-full rounded-full bg-cyan-400"
                      style={{ width: `${Math.min(Math.max(Number(supplierMetrics?.on_time_delivery_rate ?? 0), 0), 100)}%` }}
                    />
                  </div>
                  <p className="mt-2 text-[10px] text-slate-500">
                    {supplierLoading ? "Loading delivery records" : supplierError ? "Delivery data unavailable" : supplierMetrics?.completed_deliveries ? `Based on ${supplierMetrics.completed_deliveries} completed deliveries` : "No completed delivery records yet"}
                  </p>
                </div>
                <div className="rounded-lg bg-[#0b1423] p-5">
                  <p className="text-xs text-slate-400">Inventory service level</p>
                  <p className="mt-3 text-3xl font-bold text-white">{inventoryLoading ? "..." : inventoryError ? "N/A" : inventorySummary?.service_level_percentage?.toFixed(2) ?? "N/A"}<span className="text-lg text-slate-400">%</span></p>
                  <div className="mt-4 h-2 overflow-hidden rounded-full bg-white/5">
                    <div
                      className="h-full rounded-full bg-violet-400"
                      style={{ width: `${Math.min(Math.max(Number(inventorySummary?.service_level_percentage ?? 0), 0), 100)}%` }}
                    />
                  </div>
                  <p className="mt-2 text-[10px] text-slate-500">Historical simulation result</p>
                </div>
              </div>
              <div className="mt-5 rounded-lg border border-white/[0.07] bg-[#0b1423] p-5">
                <div className="flex items-center justify-between gap-3">
                  <p className="text-sm font-semibold text-white">Demand Forecast Analysis</p>
                  <span className="rounded-full bg-amber-400/10 px-3 py-1 text-[10px] font-medium text-amber-300">Historical demonstration</span>
                </div>
                {forecastLoading ? (
                  <p className="mt-4 text-sm text-slate-400">Loading forecast...</p>
                ) : forecastError ? (
                  <p className="mt-4 text-sm text-rose-400">{forecastError}</p>
                ) : demandForecast ? (
                  <>
                    <p className="mt-3 text-xs text-slate-400">
                      Forecast period: {new Date(demandForecast.forecast[0].date + "T00:00:00").toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" })} – {new Date(demandForecast.forecast[demandForecast.forecast.length - 1].date + "T00:00:00").toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" })}
                    </p>
                    <p className="mt-3 text-xs leading-6 text-slate-400">{demandForecast.prediction_note}</p>
                    <p className="mt-3 text-[10px] text-slate-500">Model: {demandForecast.model_name} · Horizon: {demandForecast.horizon_days} days</p>
                  </>
                ) : null}
              </div>
            </section>

            <section className="rounded-xl border border-white/[0.07] bg-[#101a2b] p-6">
              <h3 className="text-sm font-semibold text-white">Decision Intelligence</h3>
              <p className="mt-1 text-xs text-slate-500">API-generated recommendations</p>

              {decisionLoading ? (
                <p className="mt-6 text-sm text-slate-400">Loading recommendations...</p>
              ) : decisionError ? (
                <p className="mt-6 text-sm text-rose-400">{decisionError}</p>
              ) : decisionData ? (
                <>
                  <div className="mt-6">
                    <p className="text-3xl font-bold text-white">{decisionTotal.toLocaleString("en-IN")}</p>
                    <p className="mt-1 text-xs text-slate-400">Total recommendations</p>
                  </div>

                  <div className="mt-6 space-y-5">
                    <div>
                      <div className="mb-2 flex justify-between text-xs">
                        <span className="text-slate-400">High priority</span>
                        <span className="font-semibold text-rose-400">{decisionHigh}</span>
                      </div>
                      <div className="h-2 overflow-hidden rounded-full bg-white/5">
                        <div className="h-full rounded-full bg-rose-400" style={{ width: `${decisionHighWidth}%` }} />
                      </div>
                    </div>

                    <div>
                      <div className="mb-2 flex justify-between text-xs">
                        <span className="text-slate-400">Medium priority</span>
                        <span className="font-semibold text-amber-400">{decisionMedium}</span>
                      </div>
                      <div className="h-2 overflow-hidden rounded-full bg-white/5">
                        <div className="h-full rounded-full bg-amber-400" style={{ width: `${decisionMediumWidth}%` }} />
                      </div>
                    </div>

                    <div>
                      <div className="mb-2 flex justify-between text-xs">
                        <span className="text-slate-400">Critical priority</span>
                        <span className="font-semibold text-emerald-400">{decisionCritical}</span>
                      </div>
                      <div className="h-2 overflow-hidden rounded-full bg-white/5">
                        <div className="h-full rounded-full bg-emerald-400" style={{ width: `${decisionCriticalWidth}%` }} />
                      </div>
                    </div>
                  </div>

                  <p className="mt-7 rounded-lg bg-amber-400/[0.07] p-3 text-[11px] leading-relaxed text-amber-200/80">
                    {decisionData.data_note || "Recommendations generated by the SupplyChain Intelligence Decision Engine."}
                  </p>
                </>
              ) : null}
            </section>
          </div>

          <footer className="mt-8 border-t border-white/[0.07] pt-5 text-center text-[10px] text-slate-600">
            SupplyChain Intelligence · ML-powered operational decision support
          </footer>
          </>
          )}
        </div>
      </main>
    </div>
  )
}

export default App

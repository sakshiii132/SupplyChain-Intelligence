import { useEffect, useState } from "react";
import {
  Activity,
  AlertTriangle,
  Building2,
  CheckCircle2,
  Clock,
  RefreshCw,
  Search,
  ShieldAlert,
  Truck,
  X,
} from "lucide-react";
import {
  getSuppliers,
  getSupplierCount,
  getSupplierMetricsSummary,
  getFilteredSupplierCount,
  getActiveSupplierCount,
  getSupplierPerformance,
  getSupplierRisk,
} from "../services/dashboard";

interface Supplier {
  id: number;
  code: string;
  name: string;
  country: string | null;
  lead_time_days: number | null;
  reliability_score: number | null;
  is_active: boolean;
}

interface Performance {
  total_orders: number;
  completed_orders: number;
  pending_orders: number;
  partially_received_orders: number;
  cancelled_orders: number;
  on_time_deliveries: number;
  late_deliveries: number;
  on_time_delivery_rate: number | null;
  average_delay_days: number | null;
  total_ordered_quantity: number;
  total_received_quantity: number;
  quantity_fulfilment_rate: number | null;
}

interface Risk {
  risk_score: number | null;
  risk_level: string;
  confidence: string;
  completed_deliveries: number;
  message: string;
  risk_factors: {
    late_delivery_penalty: number | null;
    fulfilment_shortfall_penalty: number | null;
    delay_severity_penalty: number | null;
    outstanding_orders_penalty: number | null;
  };
}

const riskStyle: Record<string, string> = {
  low: "bg-emerald-400/10 text-emerald-400 border-emerald-400/20",
  medium: "bg-amber-400/10 text-amber-300 border-amber-400/20",
  high: "bg-rose-400/10 text-rose-400 border-rose-400/20",
};

function MetricCard({
  label,
  value,
  description,
  icon: Icon,
}: {
  label: string;
  value: string;
  description: string;
  icon: typeof Truck;
}) {
  return (
    <div className="rounded-xl border border-white/[0.07] bg-[#101a2b] p-5">
      <div className="flex items-center justify-between">
        <p className="text-xs font-medium text-slate-400">{label}</p>
        <div className="rounded-lg bg-cyan-400/10 p-2 text-cyan-400">
          <Icon size={18} />
        </div>
      </div>
      <p className="mt-5 text-2xl font-bold text-white">{value}</p>
      <p className="mt-2 text-[11px] text-slate-500">{description}</p>
    </div>
  );
}

export default function SupplierIntelligence() {
  const pageSize = 50;
  const [currentPage, setCurrentPage] = useState(1);
  const [suppliers, setSuppliers] = useState<Supplier[]>([]);
  const [totalSuppliers, setTotalSuppliers] = useState(0);
  const [filteredSupplierCount, setFilteredSupplierCount] = useState(0);
  const [activeSuppliers, setActiveSuppliers] = useState(0);
  const [supplierMetrics, setSupplierMetrics] = useState<{
    average_reliability: number | null;
    reliability_supplier_count: number;
    average_lead_time_days: number | null;
    lead_time_supplier_count: number;
  } | null>(null);
  const [selected, setSelected] = useState<Supplier | null>(null);
  const [performance, setPerformance] = useState<Performance | null>(null);
  const [risk, setRisk] = useState<Risk | null>(null);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("all");
  const [loading, setLoading] = useState(true);
  const [detailLoading, setDetailLoading] = useState(false);
  const [error, setError] = useState("");
  const [detailError, setDetailError] = useState("");

  async function loadSuppliers() {
    try {
      setLoading(true);
      setError("");

      const activeFilter =
        statusFilter === "all" ? undefined : statusFilter === "active";

      const [data, total, active, filteredTotal, metrics] = await Promise.all([
        getSuppliers((currentPage - 1) * pageSize, pageSize, search, activeFilter),
        getSupplierCount(),
        getActiveSupplierCount(),
        getFilteredSupplierCount(search, activeFilter),
        getSupplierMetricsSummary(),
      ]);

      setSuppliers(data);
      setTotalSuppliers(total);
      setActiveSuppliers(active);
      setFilteredSupplierCount(filteredTotal);
      setSupplierMetrics(metrics);
    } catch (err) {
      console.error("Failed to load suppliers:", err);
      setError("Unable to load suppliers. Please check your API connection.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    let active = true;

    const activeFilter =
      statusFilter === "all" ? undefined : statusFilter === "active";

    Promise.all([
      getSuppliers((currentPage - 1) * pageSize, pageSize, search, activeFilter),
      getSupplierCount(),
      getActiveSupplierCount(),
      getFilteredSupplierCount(search, activeFilter),
      getSupplierMetricsSummary(),
    ])
      .then(([data, total, activeCount, filteredTotal, metrics]) => {
        if (active) {
          setSuppliers(data);
          setTotalSuppliers(total);
          setActiveSuppliers(activeCount);
          setFilteredSupplierCount(filteredTotal);
          setSupplierMetrics(metrics);
        }
      })
      .catch((err) => {
        if (active) {
          console.error("Failed to load suppliers:", err);
          setError("Unable to load suppliers. Please check your API connection.");
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [currentPage, search, statusFilter]);

  async function openSupplier(supplier: Supplier) {
    setSelected(supplier);
    setPerformance(null);
    setRisk(null);
    setDetailError("");

    try {
      setDetailLoading(true);
      const [performanceData, riskData] = await Promise.all([
        getSupplierPerformance(supplier.id),
        getSupplierRisk(supplier.id),
      ]);
      setPerformance(performanceData);
      setRisk(riskData);
    } catch (err) {
      console.error("Failed to load supplier details:", err);
      setDetailError("Unable to load this supplier's performance and risk details.");
    } finally {
      setDetailLoading(false);
    }
  }

  const filteredSuppliers = suppliers;

  const activeCount = activeSuppliers;
  const totalPages = Math.max(1, Math.ceil(filteredSupplierCount / pageSize));
  const firstSupplierNumber =
    filteredSupplierCount === 0 ? 0 : (currentPage - 1) * pageSize + 1;
  const lastSupplierNumber = Math.min(currentPage * pageSize, filteredSupplierCount);
  const averageReliability = supplierMetrics?.average_reliability ?? null;
  const reliabilitySupplierCount = supplierMetrics?.reliability_supplier_count ?? 0;
  const averageLeadTime = supplierMetrics?.average_lead_time_days ?? null;
  const leadTimeSupplierCount = supplierMetrics?.lead_time_supplier_count ?? 0;


  return (
    <div className="space-y-7">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-xs font-medium text-cyan-400">SUPPLY NETWORK</p>
          <h1 className="mt-2 text-2xl font-bold text-white sm:text-3xl">
            Supplier Intelligence
          </h1>
          <p className="mt-2 text-sm text-slate-400">
            Monitor supplier reliability, delivery performance and operational risk.
          </p>
        </div>
        <button
          onClick={() => void loadSuppliers()}
          disabled={loading}
          className="flex items-center gap-2 rounded-lg border border-white/10 px-4 py-2.5 text-xs font-medium text-slate-300 hover:bg-white/5 disabled:opacity-50"
        >
          <RefreshCw size={14} className={loading ? "animate-spin" : ""} />
          Refresh
        </button>
      </div>

      {error && (
        <div className="rounded-lg border border-rose-400/20 bg-rose-400/5 p-4 text-sm text-rose-300">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <MetricCard
          label="Total Suppliers"
          value={loading ? "..." : totalSuppliers.toLocaleString()}
          description="Total suppliers registered in the database"
          icon={Building2}
        />
        <MetricCard
          label="Active Suppliers"
          value={loading ? "..." : activeCount.toLocaleString()}
          description="Currently active supplier records"
          icon={CheckCircle2}
        />
        <MetricCard
          label="Average Reliability"
          value={loading ? "..." : averageReliability === null ? "N/A" : `${averageReliability.toFixed(2)}%`}
          description={`${reliabilitySupplierCount} suppliers with a reliability score`}
          icon={Activity}
        />
        <MetricCard
          label="Average Lead Time"
          value={loading ? "..." : averageLeadTime === null ? "N/A" : `${averageLeadTime.toFixed(2)} days`}
          description={`${leadTimeSupplierCount} suppliers with lead-time data`}
          icon={Clock}
        />
      </div>

      <section className="overflow-hidden rounded-xl border border-white/[0.07] bg-[#101a2b]">
        <div className="flex flex-wrap items-center justify-between gap-4 border-b border-white/[0.07] p-5">
          <div>
            <h2 className="text-sm font-semibold text-white">Supplier Directory</h2>
            <p className="mt-1 text-xs text-slate-500">
              Select a supplier to inspect its performance and risk assessment.
            </p>
          </div>
          <span className="text-xs text-slate-400">
            {filteredSupplierCount.toLocaleString()} matching records
          </span>
        </div>

        <div className="flex flex-wrap gap-3 p-5">
          <div className="relative min-w-[220px] flex-1">
            <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500" />
            <input
              value={search}
              onChange={(event) => {
                setSearch(event.target.value);
                setCurrentPage(1);
              }}
              placeholder="Search supplier, code or country..."
              className="w-full rounded-lg border border-white/10 bg-[#0b1423] py-2.5 pl-9 pr-3 text-xs text-white outline-none placeholder:text-slate-600 focus:border-cyan-400/40"
            />
          </div>
          <select
            value={statusFilter}
            onChange={(event) => {
              setStatusFilter(event.target.value);
              setCurrentPage(1);
            }}
            className="rounded-lg border border-white/10 bg-[#0b1423] px-3 py-2.5 text-xs text-slate-300 outline-none"
          >
            <option value="all">All suppliers</option>
            <option value="active">Active</option>
            <option value="inactive">Inactive</option>
          </select>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full min-w-[700px] text-left text-xs">
            <thead className="border-y border-white/[0.06] bg-white/[0.02] text-slate-500">
              <tr>
                <th className="px-5 py-3 font-medium">Supplier</th>
                <th className="px-5 py-3 font-medium">Country</th>
                <th className="px-5 py-3 font-medium">Reliability</th>
                <th className="px-5 py-3 font-medium">Lead Time</th>
                <th className="px-5 py-3 font-medium">Status</th>
                <th className="px-5 py-3 font-medium">Details</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/[0.05]">
              {loading ? (
                <tr><td colSpan={6} className="px-5 py-10 text-center text-slate-400">Loading suppliers...</td></tr>
              ) : filteredSuppliers.length === 0 ? (
                <tr><td colSpan={6} className="px-5 py-10 text-center text-slate-400">No matching suppliers found.</td></tr>
              ) : (
                filteredSuppliers.map((supplier) => (
                  <tr key={supplier.id} className="transition hover:bg-white/[0.025]">
                    <td className="px-5 py-4">
                      <p className="font-semibold text-white">{supplier.name}</p>
                      <p className="mt-1 text-[10px] text-slate-500">{supplier.code} � ID {supplier.id}</p>
                    </td>
                    <td className="px-5 py-4 text-slate-400">{supplier.country ?? "�"}</td>
                    <td className="px-5 py-4 text-slate-300">
                      {supplier.reliability_score === null ? "N/A" : `${Number(supplier.reliability_score).toFixed(1)}%`}
                    </td>
                    <td className="px-5 py-4 text-slate-300">
                      {supplier.lead_time_days === null ? "�" : `${supplier.lead_time_days} days`}
                    </td>
                    <td className="px-5 py-4">
                      <span className={`rounded-full border px-2.5 py-1 text-[10px] ${supplier.is_active ? "border-emerald-400/20 bg-emerald-400/10 text-emerald-400" : "border-slate-500/20 bg-slate-500/10 text-slate-400"}`}>
                        {supplier.is_active ? "Active" : "Inactive"}
                      </span>
                    </td>
                    <td className="px-5 py-4">
                      <button
                        onClick={() => void openSupplier(supplier)}
                        className="rounded-md border border-cyan-400/20 px-3 py-1.5 text-[10px] font-medium text-cyan-300 hover:bg-cyan-400/10"
                      >
                        Inspect
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
        <div className="flex flex-wrap items-center justify-between gap-4 border-t border-white/[0.06] px-5 py-4">
          <div className="text-xs text-slate-400">
            Showing <span className="font-semibold text-white">{firstSupplierNumber}-{lastSupplierNumber}</span>
            {" "}of <span className="font-semibold text-white">{filteredSupplierCount.toLocaleString()}</span> matching suppliers
            <span className="ml-2 text-slate-500">� Page {currentPage} of {totalPages}</span>
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={() => setCurrentPage((page) => Math.max(1, page - 1))}
              disabled={currentPage === 1 || loading}
              className="rounded-lg border border-white/10 px-3 py-2 text-xs text-slate-300 hover:bg-white/5 disabled:cursor-not-allowed disabled:opacity-40"
            >
              Previous
            </button>
            <button
              onClick={() => setCurrentPage((page) => Math.min(totalPages, page + 1))}
              disabled={currentPage >= totalPages || loading}
              className="rounded-lg border border-cyan-400/20 px-3 py-2 text-xs text-cyan-300 hover:bg-cyan-400/10 disabled:cursor-not-allowed disabled:opacity-40"
            >
              Next
            </button>
          </div>
        </div>
      </section>

      {selected && (
        <div className="rounded-xl border border-cyan-400/20 bg-[#101a2b]">
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-white/[0.07] p-5">
            <div>
              <p className="text-[10px] font-medium text-cyan-400">SUPPLIER DETAILS</p>
              <h2 className="mt-1 text-lg font-bold text-white">{selected.name}</h2>
              <p className="mt-1 text-xs text-slate-500">{selected.code} � {selected.country ?? "Country unavailable"}</p>
            </div>
            <button
              onClick={() => {
                setSelected(null);
                setPerformance(null);
                setRisk(null);
                setDetailError("");
              }}
              aria-label="Close supplier details"
              className="rounded-lg border border-white/10 p-2 text-slate-400 hover:bg-white/5"
            >
              <X size={16} />
            </button>
          </div>

          {detailLoading ? (
            <p className="p-8 text-center text-sm text-slate-400">Loading supplier assessment...</p>
          ) : detailError ? (
            <p className="p-5 text-sm text-rose-300">{detailError}</p>
          ) : (
            <div className="grid grid-cols-1 gap-5 p-5 xl:grid-cols-2">
              <div className="space-y-4">
                <div className="flex items-center gap-2">
                  <ShieldAlert size={16} className="text-cyan-400" />
                  <h3 className="text-sm font-semibold text-white">Risk Assessment</h3>
                </div>
                {risk ? (
                  <>
                    <div className="rounded-lg border border-white/[0.07] bg-[#0b1423] p-4">
                      <div className="flex items-center justify-between gap-3">
                        <span className="text-xs text-slate-400">Risk level</span>
                        <span className={`rounded-full border px-3 py-1 text-xs font-semibold capitalize ${riskStyle[risk.risk_level.toLowerCase()] ?? "border-slate-500/20 bg-slate-500/10 text-slate-300"}`}>
                          {risk.risk_level}
                        </span>
                      </div>
                      <p className="mt-4 text-3xl font-bold text-white">
                        {risk.risk_score === null ? "N/A" : risk.risk_score.toFixed(1)}
                      </p>
                      <p className="mt-1 text-[10px] text-slate-500">Risk score � {risk.confidence} confidence</p>
                      <p className="mt-3 text-xs leading-5 text-slate-400">{risk.message}</p>
                    </div>
                    <div className="rounded-lg bg-[#0b1423] p-4">
                      <p className="text-xs font-semibold text-white">Risk factors</p>
                      {Object.entries(risk.risk_factors).map(([key, value]) => (
                        <div key={key} className="mt-3 flex justify-between gap-3 text-xs">
                          <span className="text-slate-400">{key.replaceAll("_", " ")}</span>
                          <span className="text-slate-200">{value === null ? "N/A" : value.toFixed(3)}</span>
                        </div>
                      ))}
                    </div>
                  </>
                ) : (
                  <div className="rounded-lg bg-[#0b1423] p-4 text-xs text-slate-400">
                    <AlertTriangle size={16} className="mb-2 text-amber-400" />
                    No risk assessment is available.
                  </div>
                )}
              </div>

              <div className="space-y-4">
                <div className="flex items-center gap-2">
                  <Truck size={16} className="text-cyan-400" />
                  <h3 className="text-sm font-semibold text-white">Delivery Performance</h3>
                </div>
                {performance ? (
                  <div className="grid grid-cols-2 gap-3">
                    {[
                      ["Total orders", performance.total_orders],
                      ["Completed", performance.completed_orders],
                      ["Pending", performance.pending_orders],
                      ["Late deliveries", performance.late_deliveries],
                      ["On-time rate", performance.on_time_delivery_rate === null ? "N/A" : `${performance.on_time_delivery_rate.toFixed(1)}%`],
                      ["Average delay", performance.average_delay_days === null ? "N/A" : `${performance.average_delay_days.toFixed(1)} days`],
                      ["Quantity fulfilled", performance.quantity_fulfilment_rate === null ? "N/A" : `${performance.quantity_fulfilment_rate.toFixed(1)}%`],
                      ["Completed deliveries", risk?.completed_deliveries ?? "N/A"],
                    ].map(([label, value]) => (
                      <div key={label} className="rounded-lg border border-white/[0.06] bg-[#0b1423] p-4">
                        <p className="text-[10px] text-slate-500">{label}</p>
                        <p className="mt-2 text-lg font-bold text-white">{value}</p>
                      </div>
                    ))}
                    <div className="col-span-2 rounded-lg bg-[#0b1423] p-4">
                      <div className="flex items-center justify-between text-xs">
                        <span className="text-slate-400">Received quantity</span>
                        <span className="text-white">{performance.total_received_quantity.toLocaleString()} / {performance.total_ordered_quantity.toLocaleString()}</span>
                      </div>
                      <div className="mt-3 h-2 overflow-hidden rounded-full bg-white/5">
                        <div
                          className="h-full rounded-full bg-cyan-400"
                          style={{ width: `${Math.min(100, Math.max(0, performance.quantity_fulfilment_rate ?? 0))}%` }}
                        />
                      </div>
                    </div>
                  </div>
                ) : (
                  <div className="rounded-lg bg-[#0b1423] p-4 text-xs text-slate-400">
                    Delivery performance is unavailable.
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

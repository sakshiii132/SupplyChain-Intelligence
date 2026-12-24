import { useEffect, useMemo, useState } from "react";
import {
  AlertTriangle,
  BrainCircuit,
  CheckCircle2,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  Database,
  Filter,
  RefreshCw,
  Search,
  ShieldAlert,
  TrendingUp,
  XCircle,
} from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { getDecisionRecommendations } from "../services/dashboard";

interface DecisionEvidence {
  metric: string;
  observed_value: number | string | null;
  threshold: number | string | null;
  explanation: string;
}

interface DecisionRecommendation {
  decision_id: string;
  category: "supplier_risk" | "inventory_risk" | "demand_risk" | "replenishment";
  priority: "critical" | "high" | "medium" | "low";
  title: string;
  explanation: string;
  recommended_action: string;
  evidence: DecisionEvidence[];
  entity_type: string;
  entity_id: number | string;
  data_source: string;
  limitations: string[];
}

interface DecisionResponse {
  total_recommendations: number;
  critical_count: number;
  high_count: number;
  medium_count: number;
  low_count: number;
  recommendations: DecisionRecommendation[];
  generated_by: string;
  data_note: string;
}

const priorityStyles: Record<string, string> = {
  critical: "border-rose-400/30 bg-rose-400/10 text-rose-300",
  high: "border-orange-400/30 bg-orange-400/10 text-orange-300",
  medium: "border-amber-400/30 bg-amber-400/10 text-amber-300",
  low: "border-emerald-400/30 bg-emerald-400/10 text-emerald-300",
};

const priorityColors: Record<string, string> = {
  critical: "#f43f5e",
  high: "#fb923c",
  medium: "#fbbf24",
  low: "#34d399",
};

const categoryLabels: Record<string, string> = {
  supplier_risk: "Supplier risk",
  inventory_risk: "Inventory risk",
  demand_risk: "Demand risk",
  replenishment: "Replenishment",
};

function formatNumber(value: number) {
  return new Intl.NumberFormat("en-US", {
    maximumFractionDigits: 2,
  }).format(value);
}

function displayValue(value: number | string | null) {
  if (value === null || value === undefined || value === "") {
    return "—";
  }

  return typeof value === "number" ? formatNumber(value) : value;
}

function isHistorical(item: DecisionRecommendation) {
  return item.data_source.toLowerCase().includes("historical");
}

function KpiCard({
  label,
  value,
  detail,
  icon: Icon,
  accent,
}: {
  label: string;
  value: number;
  detail: string;
  icon: typeof BrainCircuit;
  accent: string;
}) {
  return (
    <div className="rounded-xl border border-white/10 bg-[#111b2d] p-5">
      <div className="flex items-center justify-between">
        <p className="text-sm text-slate-400">{label}</p>
        <Icon className={`h-5 w-5 ${accent}`} />
      </div>
      <p className="mt-4 text-2xl font-bold text-white">
        {formatNumber(value)}
      </p>
      <p className="mt-1 text-xs text-slate-500">{detail}</p>
    </div>
  );
}

export default function DecisionIntelligence() {
  const [data, setData] = useState<DecisionResponse | null>(null);
  const [search, setSearch] = useState("");
  const [priority, setPriority] = useState("all");
  const [category, setCategory] = useState("all");
  const [page, setPage] = useState(1);
  const [selected, setSelected] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const pageSize = 10;

  async function loadData() {
    setLoading(true);
    setError("");

    try {
      const response = await getDecisionRecommendations();
      setData(response as DecisionResponse);
    } catch (err) {
      console.error("Failed to load decision recommendations:", err);
      setError(
        "Unable to load decision recommendations. Check your login and backend connection, then try again.",
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    let active = true;

    getDecisionRecommendations()
      .then((response) => {
        if (active) setData(response as DecisionResponse);
      })
      .catch((err) => {
        if (active) {
          console.error("Failed to load decision recommendations:", err);
          setError(
            "Unable to load decision recommendations. Check your login and backend connection, then try again.",
          );
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, []);

  const recommendations = useMemo(() => data?.recommendations ?? [], [data]);

  const filteredRecommendations = useMemo(() => {
    const query = search.trim().toLowerCase();

    console.log("Decision Intelligence filter diagnostic:", {
      search,
      priority,
      category,
      recommendationCount: recommendations.length,
      firstRecommendation: recommendations[0],
      firstPriorityMatch:
        recommendations[0]?.priority === priority || priority === "all",
      firstCategoryMatch:
        recommendations[0]?.category === category || category === "all",
    });

    return recommendations.filter((item) => {
      const matchesPriority =
        priority === "all" || item.priority === priority;

      const matchesCategory =
        category === "all" || item.category === category;

      const searchableText = [
        item.title,
        item.explanation,
        item.recommended_action,
        item.entity_id,
        item.data_source,
        item.category,
      ]
        .join(" ")
        .toLowerCase();

      return (
        matchesPriority &&
        matchesCategory &&
        (query === "" || searchableText.includes(query))
      );
    });
  }, [recommendations, search, priority, category]);

  const totalPages = Math.max(
    1,
    Math.ceil(filteredRecommendations.length / pageSize),
  );

  const visibleRecommendations = filteredRecommendations.slice(
    (page - 1) * pageSize,
    page * pageSize,
  );

  const categoryData = useMemo(() => {
    const counts = ["supplier_risk", "inventory_risk", "demand_risk", "replenishment"].map(
      (key) => ({
        name: categoryLabels[key],
        count: recommendations.filter((item) => item.category === key).length,
      }),
    );

    return counts;
  }, [recommendations]);

  const priorityData = useMemo(
    () =>
      [
        { name: "Critical", value: data?.critical_count ?? 0 },
        { name: "High", value: data?.high_count ?? 0 },
        { name: "Medium", value: data?.medium_count ?? 0 },
        { name: "Low", value: data?.low_count ?? 0 },
      ].filter((item) => item.value > 0),
    [data],
  );




  if (loading && !data) {
    return (
      <div className="flex min-h-96 items-center justify-center">
        <div className="flex items-center gap-3 text-sm text-slate-400">
          <RefreshCw className="h-5 w-5 animate-spin text-cyan-400" />
          Loading decision intelligence...
        </div>
      </div>
    );
  }

  if (error && !data) {
    return (
      <div className="rounded-xl border border-rose-400/20 bg-rose-400/5 p-8 text-center">
        <XCircle className="mx-auto h-10 w-10 text-rose-400" />
        <h2 className="mt-4 text-lg font-semibold text-white">
          Decision Intelligence unavailable
        </h2>
        <p className="mx-auto mt-2 max-w-xl text-sm text-slate-400">
          {error}
        </p>
        <button
          onClick={() => void loadData()}
          className="mt-5 inline-flex items-center gap-2 rounded-lg bg-cyan-400 px-4 py-2 text-sm font-semibold text-slate-950 hover:bg-cyan-300"
        >
          <RefreshCw size={15} />
          Retry
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <section className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-xs font-semibold tracking-wide text-cyan-400">
            OPERATIONAL DECISION SUPPORT
          </p>
          <h1 className="mt-2 text-2xl font-bold tracking-tight text-white sm:text-3xl">
            Decision Intelligence
          </h1>
          <p className="mt-2 max-w-2xl text-sm text-slate-400">
            Prioritized supply chain recommendations, supporting evidence and
            suggested actions in one place.
          </p>
        </div>

        <button
          onClick={() => void loadData()}
          disabled={loading}
          className="inline-flex items-center gap-2 rounded-lg border border-white/10 bg-white/[0.04] px-4 py-2.5 text-xs font-semibold text-slate-200 transition hover:border-cyan-400/40 hover:text-cyan-300 disabled:opacity-50"
        >
          <RefreshCw size={15} className={loading ? "animate-spin" : ""} />
          Refresh recommendations
        </button>
      </section>

      {error && (
        <div className="rounded-lg border border-rose-400/20 bg-rose-400/5 p-3 text-sm text-rose-300">
          {error}
        </div>
      )}

      <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-5">
        <KpiCard
          label="Total recommendations"
          value={data?.total_recommendations ?? 0}
          detail="Returned by decision engine"
          icon={BrainCircuit}
          accent="text-cyan-400"
        />
        <KpiCard
          label="Critical priority"
          value={data?.critical_count ?? 0}
          detail="Immediate attention"
          icon={ShieldAlert}
          accent="text-rose-400"
        />
        <KpiCard
          label="High priority"
          value={data?.high_count ?? 0}
          detail="Requires review"
          icon={AlertTriangle}
          accent="text-orange-400"
        />
        <KpiCard
          label="Medium priority"
          value={data?.medium_count ?? 0}
          detail="Monitor and plan"
          icon={TrendingUp}
          accent="text-amber-400"
        />
        <KpiCard
          label="Low priority"
          value={data?.low_count ?? 0}
          detail="Routine monitoring"
          icon={CheckCircle2}
          accent="text-emerald-400"
        />
      </section>

      <section className="grid grid-cols-1 gap-5 xl:grid-cols-2">
        <div className="rounded-xl border border-white/10 bg-[#111b2d] p-5">
          <div className="mb-4">
            <h2 className="text-sm font-semibold text-white">
              Priority distribution
            </h2>
            <p className="mt-1 text-xs text-slate-500">
              Recommendation counts by urgency
            </p>
          </div>

          {priorityData.length === 0 ? (
            <p className="py-16 text-center text-sm text-slate-500">
              No priority data available.
            </p>
          ) : (
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={priorityData}
                    dataKey="value"
                    nameKey="name"
                    cx="50%"
                    cy="50%"
                    innerRadius={58}
                    outerRadius={90}
                    paddingAngle={3}
                  >
                    {priorityData.map((entry) => (
                      <Cell
                        key={entry.name}
                        fill={priorityColors[entry.name.toLowerCase()]}
                      />
                    ))}
                  </Pie>
                  <Tooltip
                    contentStyle={{
                      background: "#101a2b",
                      border: "1px solid #334155",
                      borderRadius: 8,
                      color: "#fff",
                    }}
                  />
                </PieChart>
              </ResponsiveContainer>
            </div>
          )}

          <div className="mt-2 flex flex-wrap justify-center gap-4">
            {priorityData.map((item) => (
              <span
                key={item.name}
                className="flex items-center gap-2 text-xs text-slate-400"
              >
                <span
                  className="h-2.5 w-2.5 rounded-full"
                  style={{
                    backgroundColor: priorityColors[item.name.toLowerCase()],
                  }}
                />
                {item.name}: {formatNumber(item.value)}
              </span>
            ))}
          </div>
        </div>

        <div className="rounded-xl border border-white/10 bg-[#111b2d] p-5">
          <div className="mb-4">
            <h2 className="text-sm font-semibold text-white">
              Recommendation categories
            </h2>
            <p className="mt-1 text-xs text-slate-500">
              Distribution across decision areas
            </p>
          </div>

          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={categoryData} layout="vertical" margin={{ left: 8, right: 18 }}>
                <CartesianGrid stroke="#253247" strokeDasharray="3 3" horizontal={false} />
                <XAxis type="number" stroke="#64748b" fontSize={11} allowDecimals={false} />
                <YAxis
                  type="category"
                  dataKey="name"
                  width={115}
                  stroke="#94a3b8"
                  fontSize={11}
                />
                <Tooltip
                  contentStyle={{
                    background: "#101a2b",
                    border: "1px solid #334155",
                    borderRadius: 8,
                    color: "#fff",
                  }}
                />
                <Bar dataKey="count" fill="#22d3ee" radius={[0, 5, 5, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </section>

      <section className="rounded-xl border border-amber-400/20 bg-amber-400/[0.045] p-4">
        <div className="flex items-start gap-3">
          <Database className="mt-0.5 h-5 w-5 shrink-0 text-amber-300" />
          <div>
            <h3 className="text-sm font-semibold text-amber-200">
              Data provenance and limitations
            </h3>
            <p className="mt-1 text-xs leading-6 text-slate-300">
              {data?.data_note}
            </p>
            <p className="mt-2 text-[10px] text-slate-500">
              Generated by: {data?.generated_by}
            </p>
          </div>
        </div>
      </section>

      <section className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-lg font-semibold text-white">
              Recommendations
            </h2>
            <p className="mt-1 text-xs text-slate-500">
              {formatNumber(filteredRecommendations.length)} matching records
              out of {formatNumber(recommendations.length)}
            </p>
          </div>
          <span className="flex items-center gap-2 rounded-full border border-emerald-400/20 bg-emerald-400/5 px-3 py-1.5 text-[10px] font-medium text-emerald-300">
            <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
            API connected
          </span>
        </div>

        <div className="grid grid-cols-1 gap-3 lg:grid-cols-[1fr_190px_190px]">
          <div className="flex items-center gap-2 rounded-lg border border-white/10 bg-[#111b2d] px-3">
            <Search size={16} className="shrink-0 text-slate-500" />
            <input
              value={search}
              onChange={(event) => { setPage(1); setSearch(event.target.value); }}
              placeholder="Search title, product ID, action or source..."
              className="w-full bg-transparent py-3 text-sm text-white outline-none placeholder:text-slate-500"
            />
            {search && (
              <button
                onClick={() => { setPage(1); setSearch(""); }}
                aria-label="Clear search"
                className="text-slate-500 hover:text-white"
              >
                <XCircle size={15} />
              </button>
            )}
          </div>

          <select
            value={priority}
            onChange={(event) => { setPage(1); setPriority(event.target.value); }}
            className="rounded-lg border border-white/10 bg-[#111b2d] px-3 py-3 text-sm text-slate-200 outline-none focus:border-cyan-400/50"
          >
            <option value="all">All priorities</option>
            <option value="critical">Critical</option>
            <option value="high">High</option>
            <option value="medium">Medium</option>
            <option value="low">Low</option>
          </select>

          <select
            value={category}
            onChange={(event) => { setPage(1); setCategory(event.target.value); }}
            className="rounded-lg border border-white/10 bg-[#111b2d] px-3 py-3 text-sm text-slate-200 outline-none focus:border-cyan-400/50"
          >
            <option value="all">All categories</option>
            {Object.entries(categoryLabels).map(([key, label]) => (
              <option key={key} value={key}>
                {label}
              </option>
            ))}
          </select>
        </div>

        {visibleRecommendations.length === 0 ? (
          <div className="rounded-xl border border-white/10 bg-[#111b2d] p-12 text-center">
            <Filter className="mx-auto h-8 w-8 text-slate-500" />
            <p className="mt-3 text-sm font-medium text-white">
              No matching recommendations
            </p>
            <p className="mt-1 text-xs text-slate-500">
              Change your search or filters to see more records.
            </p>
          </div>
        ) : (
          <div className="space-y-3">
            {visibleRecommendations.map((item) => {
              const expanded = selected === item.decision_id;
              const historical = isHistorical(item);

              return (
                <article
                  key={item.decision_id}
                  className="overflow-hidden rounded-xl border border-white/10 bg-[#111b2d] transition hover:border-cyan-400/25"
                >
                  <button
                    onClick={() =>
                      setSelected(expanded ? null : item.decision_id)
                    }
                    aria-expanded={expanded}
                    className="w-full p-4 text-left sm:p-5"
                  >
                    <div className="flex flex-wrap items-center justify-between gap-3">
                      <div className="flex flex-wrap items-center gap-2">
                        <span
                          className={`rounded-full border px-2.5 py-1 text-[10px] font-semibold uppercase ${priorityStyles[item.priority]}`}
                        >
                          {item.priority}
                        </span>
                        <span className="rounded-full bg-cyan-400/10 px-2.5 py-1 text-[10px] font-medium text-cyan-300">
                          {categoryLabels[item.category] ?? item.category}
                        </span>
                        <span
                          className={`rounded-full px-2.5 py-1 text-[10px] font-medium ${
                            historical
                              ? "bg-amber-400/10 text-amber-300"
                              : "bg-emerald-400/10 text-emerald-300"
                          }`}
                        >
                          {historical ? "Historical data" : "Operational data"}
                        </span>
                      </div>
                      <ChevronDown
                        size={17}
                        className={`text-slate-500 transition-transform ${expanded ? "rotate-180" : ""}`}
                      />
                    </div>

                    <h3 className="mt-3 text-sm font-semibold leading-6 text-white">
                      {item.title}
                    </h3>
                    <p className="mt-1 text-xs leading-6 text-slate-400">
                      {item.explanation}
                    </p>
                    <p className="mt-3 text-[10px] text-slate-500">
                      Entity: {item.entity_type} · ID: {item.entity_id}
                    </p>
                  </button>

                  {expanded && (
                    <div className="space-y-5 border-t border-white/[0.07] bg-[#0b1423] p-4 sm:p-5">
                      <div>
                        <h4 className="text-xs font-semibold uppercase tracking-wide text-cyan-300">
                          Recommended action
                        </h4>
                        <p className="mt-2 rounded-lg border border-cyan-400/15 bg-cyan-400/[0.05] p-4 text-sm leading-6 text-slate-200">
                          {item.recommended_action}
                        </p>
                      </div>

                      <div>
                        <h4 className="text-xs font-semibold uppercase tracking-wide text-slate-300">
                          Supporting evidence
                        </h4>
                        {item.evidence.length === 0 ? (
                          <p className="mt-2 text-xs text-slate-500">
                            No evidence records supplied.
                          </p>
                        ) : (
                          <div className="mt-3 grid grid-cols-1 gap-3 md:grid-cols-2">
                            {item.evidence.map((evidence, index) => (
                              <div
                                key={`${evidence.metric}-${index}`}
                                className="rounded-lg border border-white/[0.07] bg-[#111b2d] p-4"
                              >
                                <p className="text-xs text-slate-400">
                                  {evidence.metric}
                                </p>
                                <p className="mt-2 text-lg font-semibold text-white">
                                  {displayValue(evidence.observed_value)}
                                </p>
                                <p className="mt-1 text-[10px] text-slate-500">
                                  Threshold: {displayValue(evidence.threshold)}
                                </p>
                                <p className="mt-2 text-xs leading-5 text-slate-400">
                                  {evidence.explanation}
                                </p>
                              </div>
                            ))}
                          </div>
                        )}
                      </div>

                      <div>
                        <h4 className="text-xs font-semibold uppercase tracking-wide text-slate-300">
                          Data source
                        </h4>
                        <p className="mt-2 text-xs text-slate-400">
                          {item.data_source}
                        </p>
                      </div>

                      {item.limitations.length > 0 && (
                        <div>
                          <h4 className="text-xs font-semibold uppercase tracking-wide text-amber-300">
                            Limitations and cautions
                          </h4>
                          <ul className="mt-2 space-y-2">
                            {item.limitations.map((limitation, index) => (
                              <li
                                key={index}
                                className="flex items-start gap-2 text-xs leading-5 text-slate-400"
                              >
                                <AlertTriangle className="mt-0.5 h-3.5 w-3.5 shrink-0 text-amber-400" />
                                {limitation}
                              </li>
                            ))}
                          </ul>
                        </div>
                      )}

                      <p className="break-all text-[10px] text-slate-600">
                        Decision ID: {item.decision_id}
                      </p>
                    </div>
                  )}
                </article>
              );
            })}
          </div>
        )}

        {filteredRecommendations.length > pageSize && (
          <div className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-white/[0.07] bg-[#111b2d] px-4 py-3">
            <p className="text-xs text-slate-400">
              Page {page} of {totalPages}
            </p>
            <div className="flex items-center gap-2">
              <button
                onClick={() => setPage((current) => Math.max(1, current - 1))}
                disabled={page === 1}
                className="rounded-lg border border-white/10 p-2 text-slate-300 hover:bg-white/5 disabled:opacity-30"
                aria-label="Previous page"
              >
                <ChevronLeft size={16} />
              </button>
              <button
                onClick={() =>
                  setPage((current) => Math.min(totalPages, current + 1))
                }
                disabled={page === totalPages}
                className="rounded-lg border border-white/10 p-2 text-slate-300 hover:bg-white/5 disabled:opacity-30"
                aria-label="Next page"
              >
                <ChevronRight size={16} />
              </button>
            </div>
          </div>
        )}
      </section>

      <footer className="border-t border-white/[0.07] pt-5 text-center text-[10px] text-slate-600">
        SupplyChain Intelligence · Decision support, not autonomous execution
      </footer>
    </div>
  );
}

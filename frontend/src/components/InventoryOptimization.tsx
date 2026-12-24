import { useEffect, useMemo, useState } from "react";
import {
  AlertTriangle,
  Boxes,
  Package,
  RefreshCw,
  Search,
  ShoppingCart,
  TrendingUp,
} from "lucide-react";
import {
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import {
  getInventoryRecommendations,
  getInventorySensitivity,
  getInventorySummary,
} from "../services/dashboard";

interface InventorySummary {
  products_simulated: number;
  total_demand: number;
  fulfilled_demand: number;
  lost_sales: number;
  service_level_percentage: number;
  products_with_stockouts: number;
  total_stockout_days: number;
  total_replenishment_orders: number;
}

interface InventoryRecommendation {
  product_id: string;
  abc_category: string;
  avg_daily_demand: number;
  safety_stock: number;
  recommended_reorder_point: number;
  initial_inventory: number;
  service_level: number;
  lost_sales: number;
  stockout_days: number;
  replenishment_orders: number;
  inventory_action: string;
}

interface SensitivityScenario {
  lead_time_days: number;
  average_safety_stock: number;
  average_reorder_point: number;
  products_with_reorder_point_above_5: number;
}

const categoryColors: Record<string, string> = {
  A: "#8b5cf6",
  B: "#3b82f6",
  C: "#14b8a6",
};

function number(value: number) {
  return new Intl.NumberFormat("en-US", {
    maximumFractionDigits: 2,
  }).format(value);
}

function percentage(value: number) {
  const normalized = value <= 1 ? value * 100 : value;
  return `${normalized.toFixed(2)}%`;
}

function KpiCard({
  label,
  value,
  detail,
  icon: Icon,
}: {
  label: string;
  value: string;
  detail: string;
  icon: typeof Package;
}) {
  return (
    <div className="rounded-xl border border-white/10 bg-[#111b2d] p-5">
      <div className="flex items-center justify-between">
        <p className="text-sm text-slate-400">{label}</p>
        <Icon className="h-5 w-5 text-sky-400" />
      </div>
      <p className="mt-4 text-2xl font-bold text-white">{value}</p>
      <p className="mt-1 text-xs text-slate-500">{detail}</p>
    </div>
  );
}

export default function InventoryOptimization() {
  const [summary, setSummary] = useState<InventorySummary | null>(null);
  const [recommendations, setRecommendations] = useState<
    InventoryRecommendation[]
  >([]);
  const [sensitivity, setSensitivity] = useState<SensitivityScenario[]>([]);
  const [category, setCategory] = useState("All");
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const pageSize = 10;

  async function loadData() {
    setLoading(true);
    setError("");

    try {
      const [summaryData, recommendationData, sensitivityData] =
        await Promise.all([
          getInventorySummary(),
          getInventoryRecommendations(undefined, 500, 0),
          getInventorySensitivity(),
        ]);

      setSummary(summaryData);
      setRecommendations(recommendationData.recommendations ?? []);
      setSensitivity(sensitivityData.scenarios ?? []);
    } catch (err) {
      console.error("Failed to load inventory optimization data:", err);
      setError(
        "Unable to load inventory optimization data. Check that the backend is running and try again.",
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    let active = true;

    Promise.all([
      getInventorySummary(),
      getInventoryRecommendations(undefined, 500, 0),
      getInventorySensitivity(),
    ])
      .then(([summaryData, recommendationData, sensitivityData]) => {
        if (active) {
          setSummary(summaryData);
          setRecommendations(recommendationData.recommendations ?? []);
          setSensitivity(sensitivityData.scenarios ?? []);
        }
      })
      .catch((err) => {
        if (active) {
          console.error("Failed to load inventory optimization data:", err);
          setError(
            "Unable to load inventory optimization data. Check that the backend is running and try again.",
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

  const filteredRecommendations = useMemo(() => {
    const query = search.trim().toLowerCase();
    const selectedCategory = String(category ?? "").trim().toUpperCase();

    return recommendations.filter((item) => {
      const itemCategory = String(item.abc_category ?? "").trim().toUpperCase();
      const productId = String(item.product_id ?? "").toLowerCase();
      const action = String(item.inventory_action ?? "").toLowerCase();

      const matchesCategory =
        selectedCategory === "ALL" ||
        selectedCategory === "" ||
        itemCategory === selectedCategory;

      const matchesSearch =
        query === "" ||
        productId.includes(query) ||
        action.includes(query);

      return matchesCategory && matchesSearch;
    });
  }, [recommendations, category, search]);

  const totalPages = Math.max(
    1,
    Math.ceil(filteredRecommendations.length / pageSize),
  );

  const visibleRecommendations = filteredRecommendations.slice(
    (page - 1) * pageSize,
    page * pageSize,
  );

  const categoryData = useMemo(
    () =>
      ["A", "B", "C"].map((key) => ({
        name: `Category ${key}`,
        category: key,
        products: recommendations.filter(
          (item) => item.abc_category === key,
        ).length,
      })),
    [recommendations],
  );

  if (loading) {
    return (
      <div className="flex min-h-[360px] items-center justify-center gap-3 text-slate-400">
        <RefreshCw className="h-5 w-5 animate-spin" />
        Loading inventory optimization data...
      </div>
    );
  }

  if (error || !summary) {
    return (
      <div className="rounded-xl border border-red-500/20 bg-red-500/5 p-6">
        <p className="text-sm text-red-300">
          {error || "Inventory summary is unavailable."}
        </p>
        <button
          onClick={() => void loadData()}
          className="mt-4 rounded-lg bg-sky-500 px-4 py-2 text-sm font-medium text-white hover:bg-sky-400"
        >
          Retry
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
        <div>
          <h2 className="text-2xl font-bold text-white">
            Inventory Optimization
          </h2>
          <p className="mt-1 text-sm text-slate-400">
            Stock performance, replenishment recommendations, and lead-time
            sensitivity.
          </p>
        </div>
        <button
          onClick={() => void loadData()}
          className="inline-flex items-center justify-center gap-2 rounded-lg border border-white/10 bg-[#111b2d] px-4 py-2 text-sm text-slate-300 hover:bg-white/10"
        >
          <RefreshCw className="h-4 w-4" />
          Refresh data
        </button>
      </div>

      <div className="flex gap-3 rounded-xl border border-amber-400/20 bg-amber-400/5 p-4">
        <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-amber-400" />
        <div>
          <p className="text-sm font-medium text-amber-200">
            Historical simulation data
          </p>
          <p className="mt-1 text-xs leading-5 text-slate-400">
            These results are based on historical Olist data and inventory
            simulation assumptions. They are not live warehouse measurements
            or guaranteed operational outcomes.
          </p>
        </div>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <KpiCard
          label="Products simulated"
          value={number(summary.products_simulated)}
          detail="Products included in the simulation"
          icon={Boxes}
        />
        <KpiCard
          label="Total demand"
          value={number(summary.total_demand)}
          detail="Units of simulated demand"
          icon={TrendingUp}
        />
        <KpiCard
          label="Service level"
          value={percentage(summary.service_level_percentage)}
          detail={`${number(summary.fulfilled_demand)} units fulfilled`}
          icon={Package}
        />
        <KpiCard
          label="Products with stockouts"
          value={number(summary.products_with_stockouts)}
          detail={`${number(summary.total_stockout_days)} stockout days`}
          icon={AlertTriangle}
        />
      </div>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <KpiCard
          label="Lost sales"
          value={number(summary.lost_sales)}
          detail="Unfulfilled demand units"
          icon={ShoppingCart}
        />
        <KpiCard
          label="Fulfilled demand"
          value={number(summary.fulfilled_demand)}
          detail="Demand successfully served"
          icon={Package}
        />
        <KpiCard
          label="Replenishment orders"
          value={number(summary.total_replenishment_orders)}
          detail="Orders generated in simulation"
          icon={Boxes}
        />
        <KpiCard
          label="Stockout days"
          value={number(summary.total_stockout_days)}
          detail="Accumulated across products"
          icon={AlertTriangle}
        />
      </div>

      <div className="grid gap-4 xl:grid-cols-2">
        <section className="rounded-xl border border-white/10 bg-[#111b2d] p-5">
          <div>
            <h3 className="font-semibold text-white">ABC classification</h3>
            <p className="mt-1 text-xs text-slate-400">
              Number of products in each inventory category
            </p>
          </div>
          <div className="mt-4 h-72">
            {recommendations.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={categoryData}
                    dataKey="products"
                    nameKey="name"
                    cx="50%"
                    cy="50%"
                    outerRadius={95}
                    label={({ name, value }) => `${name}: ${value}`}
                  >
                    {categoryData.map((item) => (
                      <Cell
                        key={item.category}
                        fill={categoryColors[item.category]}
                      />
                    ))}
                  </Pie>
                  <Tooltip
                    contentStyle={{
                      background: "#0f172a",
                      border: "1px solid #334155",
                      borderRadius: 8,
                      color: "#fff",
                    }}
                  />
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex h-full items-center justify-center text-sm text-slate-500">
                No recommendation data available.
              </div>
            )}
          </div>
        </section>

        <section className="rounded-xl border border-white/10 bg-[#111b2d] p-5">
          <div>
            <h3 className="font-semibold text-white">
              Lead-time sensitivity
            </h3>
            <p className="mt-1 text-xs text-slate-400">
              Average safety stock and reorder point by lead time
            </p>
          </div>
          <div className="mt-4 h-72">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={sensitivity}>
                <CartesianGrid stroke="#334155" strokeDasharray="3 3" />
                <XAxis
                  dataKey="lead_time_days"
                  stroke="#94a3b8"
                  tick={{ fontSize: 11 }}
                  label={{
                    value: "Lead time (days)",
                    position: "insideBottom",
                    offset: -5,
                    fill: "#94a3b8",
                  }}
                />
                <YAxis stroke="#94a3b8" tick={{ fontSize: 11 }} />
                <Tooltip
                  contentStyle={{
                    background: "#0f172a",
                    border: "1px solid #334155",
                    borderRadius: 8,
                    color: "#fff",
                  }}
                />
                <Legend />
                <Line
                  type="monotone"
                  dataKey="average_safety_stock"
                  name="Average safety stock"
                  stroke="#8b5cf6"
                  strokeWidth={2}
                  dot
                />
                <Line
                  type="monotone"
                  dataKey="average_reorder_point"
                  name="Average reorder point"
                  stroke="#38bdf8"
                  strokeWidth={2}
                  dot
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
          <p className="mt-2 text-xs text-slate-500">
            The sensitivity scenarios show how inventory buffers change as
            replenishment lead time increases.
          </p>
        </section>
      </div>

      <section className="rounded-xl border border-white/10 bg-[#111b2d] p-5">
        <div className="flex flex-col justify-between gap-3 lg:flex-row lg:items-center">
          <div>
            <h3 className="font-semibold text-white">
              Replenishment recommendations
            </h3>
            <p className="mt-1 text-xs text-slate-400">
              {filteredRecommendations.length} matching products from{" "}
              {recommendations.length} loaded recommendations
            </p>
          </div>
          <div className="flex flex-col gap-2 sm:flex-row">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
              <input
                value={search}
                onChange={(event) => { setPage(1); setSearch(event.target.value); }}
                placeholder="Search product or action..."
                className="w-full rounded-lg border border-white/10 bg-[#0b1220] py-2 pl-9 pr-3 text-sm text-white outline-none placeholder:text-slate-500 focus:border-sky-500 sm:w-64"
              />
            </div>
            <select
              value={category}
              onChange={(event) => { setPage(1); setCategory(event.target.value); }}
              className="rounded-lg border border-white/10 bg-[#0b1220] px-3 py-2 text-sm text-slate-300 outline-none focus:border-sky-500"
            >
              <option value="All">All categories</option>
              <option value="A">Category A</option>
              <option value="B">Category B</option>
              <option value="C">Category C</option>
            </select>
          </div>
        </div>

        <div className="mt-5 overflow-x-auto">
          <table className="w-full min-w-[1050px] text-left text-sm">
            <thead>
              <tr className="border-b border-white/10 text-xs uppercase text-slate-500">
                <th className="px-3 py-3">Product ID</th>
                <th className="px-3 py-3">ABC</th>
                <th className="px-3 py-3 text-right">Daily demand</th>
                <th className="px-3 py-3 text-right">Safety stock</th>
                <th className="px-3 py-3 text-right">Reorder point</th>
                <th className="px-3 py-3 text-right">Initial stock</th>
                <th className="px-3 py-3 text-right">Service level</th>
                <th className="px-3 py-3 text-right">Lost sales</th>
                <th className="px-3 py-3">Action</th>
              </tr>
            </thead>
            <tbody>
              {visibleRecommendations.map((item) => (
                <tr
                  key={item.product_id}
                  className="border-b border-white/5 text-slate-300 hover:bg-white/[0.03]"
                >
                  <td className="px-3 py-3 font-mono text-xs">
                    {item.product_id}
                  </td>
                  <td className="px-3 py-3">
                    <span
                      className="rounded-md px-2 py-1 text-xs font-semibold"
                      style={{
                        color: categoryColors[item.abc_category] ?? "#94a3b8",
                        backgroundColor: `${categoryColors[item.abc_category] ?? "#64748b"}20`,
                      }}
                    >
                      {item.abc_category}
                    </span>
                  </td>
                  <td className="px-3 py-3 text-right">
                    {number(item.avg_daily_demand)}
                  </td>
                  <td className="px-3 py-3 text-right">
                    {number(item.safety_stock)}
                  </td>
                  <td className="px-3 py-3 text-right">
                    {number(item.recommended_reorder_point)}
                  </td>
                  <td className="px-3 py-3 text-right">
                    {number(item.initial_inventory)}
                  </td>
                  <td className="px-3 py-3 text-right">
                    {percentage(item.service_level)}
                  </td>
                  <td className="px-3 py-3 text-right">
                    {number(item.lost_sales)}
                  </td>
                  <td className="px-3 py-3 text-xs">
                    {item.inventory_action.replaceAll("_", " ")}
                  </td>
                </tr>
              ))}
              {visibleRecommendations.length === 0 && (
                <tr>
                  <td
                    colSpan={9}
                    className="px-3 py-10 text-center text-slate-500"
                  >
                    No matching recommendations found.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        <div className="mt-4 flex flex-col justify-between gap-3 border-t border-white/10 pt-4 sm:flex-row sm:items-center">
          <p className="text-xs text-slate-500">
            Page {page} of {totalPages}
          </p>
          <div className="flex gap-2">
            <button
              onClick={() => setPage((current) => Math.max(1, current - 1))}
              disabled={page === 1}
              className="rounded-lg border border-white/10 px-3 py-2 text-xs text-slate-300 hover:bg-white/10 disabled:cursor-not-allowed disabled:opacity-40"
            >
              Previous
            </button>
            <button
              onClick={() =>
                setPage((current) => Math.min(totalPages, current + 1))
              }
              disabled={page === totalPages}
              className="rounded-lg border border-white/10 px-3 py-2 text-xs text-slate-300 hover:bg-white/10 disabled:cursor-not-allowed disabled:opacity-40"
            >
              Next
            </button>
          </div>
        </div>
      </section>
    </div>
  );
}

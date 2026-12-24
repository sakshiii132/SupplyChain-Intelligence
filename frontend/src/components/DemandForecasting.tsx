

import { useEffect, useMemo, useState } from 'react'
import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import {
  Activity,
  AlertTriangle,
  CalendarDays,
  ChartNoAxesCombined,
  Clock,
  Target,
} from 'lucide-react'
import { getDemandForecast } from '../services/dashboard'

interface ForecastDay {
  date: string
  horizon_day: number
  predicted_demand: number
  predicted_demand_rounded: number
}

interface ForecastResponse {
  model_name: string
  model_task: string
  horizon_days: number
  history_start_date: string
  history_end_date: string
  forecast: ForecastDay[]
  prediction_note: string
}

const modelMetrics = [
  { label: 'Mean Absolute Error', value: '32.46', unit: 'orders', description: 'Average absolute prediction error' },
  { label: 'Root Mean Squared Error', value: '41.22', unit: 'orders', description: 'Penalizes larger prediction errors' },
  { label: 'R² Score', value: '0.4108', unit: '', description: 'Explained variance on validation data' },
]

function DemandForecasting() {
  const [horizon, setHorizon] = useState(14)
  const [data, setData] = useState<ForecastResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true

    async function loadForecast() {
      setLoading(true)
      setError('')

      try {
        const result = await getDemandForecast(horizon) as ForecastResponse

        if (active) {
          setData(result)
        }
      } catch {
        if (active) {
          setError('Unable to load the demand forecast. Check that the backend is running and you are logged in.')
        }
      } finally {
        if (active) {
          setLoading(false)
        }
      }
    }

    loadForecast()

    return () => {
      active = false
    }
  }, [horizon])

  const totalDemand = useMemo(
    () => data?.forecast.reduce((total, day) => total + day.predicted_demand, 0) ?? 0,
    [data],
  )

  const averageDemand = data?.forecast.length
    ? totalDemand / data.forecast.length
    : 0

  const chartData = data?.forecast.map((day) => ({
    ...day,
    dateLabel: new Date(`${day.date}T00:00:00`).toLocaleDateString('en-IN', {
      day: '2-digit',
      month: 'short',
    }),
  })) ?? []

  const formatNumber = (value: number) =>
    new Intl.NumberFormat('en-IN', { maximumFractionDigits: 0 }).format(value)

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-xs font-semibold tracking-wider text-cyan-400">
            PREDICTIVE ANALYTICS
          </p>
          <h1 className="mt-2 text-2xl font-bold text-white sm:text-3xl">
            Demand Forecasting
          </h1>
          <p className="mt-2 text-sm text-slate-400">
            Explore predicted daily demand using the trained forecasting model.
          </p>
        </div>

        <div className="flex items-center gap-2 rounded-xl border border-slate-700 bg-slate-900 p-1">
          {[7, 14, 30].map((days) => (
            <button
              key={days}
              onClick={() => setHorizon(days)}
              className={`rounded-lg px-4 py-2 text-sm font-medium transition ${
                horizon === days
                  ? 'bg-cyan-500 text-slate-950'
                  : 'text-slate-400 hover:bg-slate-800 hover:text-white'
              }`}
            >
              {days} days
            </button>
          ))}
        </div>
      </div>

      <div className="flex gap-3 rounded-xl border border-amber-500/30 bg-amber-500/10 p-4">
        <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-amber-400" />
        <div>
          <p className="text-sm font-semibold text-amber-300">
            Historical demonstration — not live demand data
          </p>
          <p className="mt-1 text-xs leading-5 text-amber-100/70">
            This model uses historical Olist Brazilian e-commerce data ending
            on 24 August 2018. Forecast dates are generated from that historical
            endpoint and should not be interpreted as current business demand.
          </p>
        </div>
      </div>

      {error && (
        <div className="rounded-xl border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-300">
          {error}
        </div>
      )}

      {loading ? (
        <div className="rounded-2xl border border-slate-800 bg-slate-900 p-12 text-center text-sm text-slate-400">
          Generating {horizon}-day demand forecast...
        </div>
      ) : data ? (
        <>
          <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
            <div className="rounded-2xl border border-slate-800 bg-slate-900 p-5">
              <div className="flex items-center justify-between">
                <p className="text-sm text-slate-400">Total Forecast Demand</p>
                <ChartNoAxesCombined className="h-5 w-5 text-cyan-400" />
              </div>
              <p className="mt-4 text-3xl font-bold text-white">
                {formatNumber(totalDemand)}
              </p>
              <p className="mt-2 text-xs text-slate-500">
                Predicted orders over {horizon} days
              </p>
            </div>

            <div className="rounded-2xl border border-slate-800 bg-slate-900 p-5">
              <div className="flex items-center justify-between">
                <p className="text-sm text-slate-400">Daily Average</p>
                <Activity className="h-5 w-5 text-emerald-400" />
              </div>
              <p className="mt-4 text-3xl font-bold text-white">
                {formatNumber(averageDemand)}
              </p>
              <p className="mt-2 text-xs text-slate-500">
                Average predicted orders per day
              </p>
            </div>

            <div className="rounded-2xl border border-slate-800 bg-slate-900 p-5">
              <div className="flex items-center justify-between">
                <p className="text-sm text-slate-400">Forecast Horizon</p>
                <CalendarDays className="h-5 w-5 text-violet-400" />
              </div>
              <p className="mt-4 text-3xl font-bold text-white">{horizon}</p>
              <p className="mt-2 text-xs text-slate-500">
                Future calendar days in this simulation
              </p>
            </div>

            <div className="rounded-2xl border border-slate-800 bg-slate-900 p-5">
              <div className="flex items-center justify-between">
                <p className="text-sm text-slate-400">Forecast Model</p>
                <Target className="h-5 w-5 text-amber-400" />
              </div>
              <p className="mt-4 text-xl font-bold text-white">
                {data.model_name}
              </p>
              <p className="mt-2 text-xs text-slate-500">
                Daily aggregate demand
              </p>
            </div>
          </div>

          <div className="rounded-2xl border border-slate-800 bg-slate-900 p-5 sm:p-6">
            <div className="mb-6">
              <h2 className="text-lg font-semibold text-white">
                Daily Demand Forecast
              </h2>
              <p className="mt-1 text-sm text-slate-400">
                Predicted order volume across the selected horizon
              </p>
            </div>

            <div className="h-80 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={chartData} margin={{ top: 10, right: 12, left: 0, bottom: 5 }}>
                  <CartesianGrid stroke="#263449" strokeDasharray="3 3" />
                  <XAxis
                    dataKey="dateLabel"
                    stroke="#94a3b8"
                    tick={{ fill: '#94a3b8', fontSize: 11 }}
                    minTickGap={20}
                  />
                  <YAxis
                    stroke="#94a3b8"
                    tick={{ fill: '#94a3b8', fontSize: 11 }}
                    width={55}
                  />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: '#0f172a',
                      border: '1px solid #334155',
                      borderRadius: '10px',
                      color: '#fff',
                    }}
                    formatter={(value) => [
                      `${formatNumber(Number(value))} orders`,
                      'Predicted demand',
                    ]}
                    labelStyle={{ color: '#cbd5e1' }}
                  />
                  <Line
                    type="monotone"
                    dataKey="predicted_demand"
                    name="Predicted demand"
                    stroke="#22d3ee"
                    strokeWidth={2.5}
                    dot={{ r: 3, fill: '#22d3ee' }}
                    activeDot={{ r: 6 }}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="grid gap-6 xl:grid-cols-2">
            <div className="rounded-2xl border border-slate-800 bg-slate-900 p-5">
              <h2 className="text-lg font-semibold text-white">Model Evaluation</h2>
              <p className="mt-1 text-sm text-slate-400">
                Linear Regression validation metrics
              </p>

              <div className="mt-5 space-y-4">
                {modelMetrics.map((metric) => (
                  <div
                    key={metric.label}
                    className="flex items-center justify-between gap-4 border-b border-slate-800 pb-4 last:border-0 last:pb-0"
                  >
                    <div>
                      <p className="text-sm font-medium text-slate-200">
                        {metric.label}
                      </p>
                      <p className="mt-1 text-xs text-slate-500">
                        {metric.description}
                      </p>
                    </div>
                    <div className="shrink-0 text-right">
                      <p className="text-xl font-bold text-white">
                        {metric.value}
                      </p>
                      {metric.unit && (
                        <p className="text-xs text-slate-500">{metric.unit}</p>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="rounded-2xl border border-slate-800 bg-slate-900 p-5">
              <h2 className="text-lg font-semibold text-white">Forecast Details</h2>
              <div className="mt-5 space-y-4 text-sm">
                <div className="flex items-center justify-between gap-3">
                  <span className="text-slate-400">Historical data starts</span>
                  <span className="text-slate-200">{data.history_start_date}</span>
                </div>
                <div className="flex items-center justify-between gap-3">
                  <span className="text-slate-400">Historical data ends</span>
                  <span className="text-slate-200">{data.history_end_date}</span>
                </div>
                <div className="flex items-center justify-between gap-3">
                  <span className="text-slate-400">Forecast starts</span>
                  <span className="text-slate-200">{data.forecast[0]?.date ?? '—'}</span>
                </div>
                <div className="flex items-center justify-between gap-3">
                  <span className="text-slate-400">Forecast ends</span>
                  <span className="text-slate-200">
                    {data.forecast[data.forecast.length - 1]?.date ?? '—'}
                  </span>
                </div>
                <div className="flex items-center gap-2 border-t border-slate-800 pt-4 text-xs leading-5 text-slate-400">
                  <Clock className="h-4 w-4 shrink-0" />
                  {data.prediction_note}
                </div>
              </div>
            </div>
          </div>

          <div className="overflow-hidden rounded-2xl border border-slate-800 bg-slate-900">
            <div className="border-b border-slate-800 p-5">
              <h2 className="text-lg font-semibold text-white">Daily Forecast Records</h2>
              <p className="mt-1 text-sm text-slate-400">
                Individual predicted demand values returned by the API
              </p>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="bg-slate-800/60 text-xs uppercase text-slate-400">
                  <tr>
                    <th className="px-5 py-3">Day</th>
                    <th className="px-5 py-3">Date</th>
                    <th className="px-5 py-3 text-right">Predicted demand</th>
                    <th className="px-5 py-3 text-right">Rounded orders</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800">
                  {data.forecast.map((day) => (
                    <tr key={day.date} className="hover:bg-slate-800/30">
                      <td className="px-5 py-3 text-slate-400">
                        Day {day.horizon_day}
                      </td>
                      <td className="px-5 py-3 text-slate-200">{day.date}</td>
                      <td className="px-5 py-3 text-right text-cyan-300">
                        {day.predicted_demand.toFixed(2)}
                      </td>
                      <td className="px-5 py-3 text-right font-medium text-white">
                        {formatNumber(day.predicted_demand_rounded)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      ) : null}
    </div>
  )
}

export default DemandForecasting

import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { AlertTriangle, Banknote, Gauge, Layers, Receipt, TrendingUp, Zap } from 'lucide-react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import Card from '../components/Card'
import DataRow from '../components/DataRow'
import PageHeader from '../components/PageHeader'
import StatCard from '../components/StatCard'
import { getAnalytics, getBills } from '../lib/api'
import { periodLabel, uniqueQuarters } from '../lib/bills'
import { formatDA, formatDate, formatNumber, signed } from '../lib/format'

const AMBER = '#f59e0b'
const TICK = { fontSize: 12, fill: '#64748b' }

export default function Dashboard() {
  const [bills, setBills] = useState([])
  const [analytics, setAnalytics] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    async function load() {
      try {
        const data = uniqueQuarters(await getBills())
        setBills(data)
        if (data.length > 0) {
          setAnalytics(await getAnalytics(data[data.length - 1].id))
        }
      } catch (e) {
        setError(e.message)
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  if (loading) return <p className="text-slate-500">Loading your bills...</p>

  if (error) {
    return (
      <div className="rounded-r-xl border-l-4 border-red-500 bg-red-500/10 p-5 text-red-800">
        <p className="font-semibold">Could not load your data</p>
        <p className="mt-1 text-sm">{error}</p>
      </div>
    )
  }

  if (bills.length === 0) {
    return (
      <>
        <PageHeader title="Dashboard" subtitle="Your electricity usage at a glance." />
        <div className="rounded-2xl border border-dashed border-slate-300 p-10 text-center">
          <p className="text-slate-500">No bills yet.</p>
          <Link
            to="/upload"
            className="mt-4 inline-block rounded-lg bg-amber-500 px-4 py-2 text-sm font-medium text-white hover:bg-amber-600"
          >
            Upload your first bill
          </Link>
        </div>
      </>
    )
  }

  const latest = bills[bills.length - 1]
  const change = analytics.comparisons[0]

  const consumptionData = bills.map((b) => ({
    id: b.id,
    period: `${b.year} Q${b.quarter}`,
    kwh: b.kwh,
  }))
  const trancheData = analytics.tranches.map((t) => ({
    name: `Tranche ${t.tranche_number}`,
    cost: t.cost,
  }))

  return (
    <>
      <PageHeader title="Dashboard" subtitle={`Latest bill: ${periodLabel(latest)}`} />

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard
          icon={Banknote}
          label="Total to pay"
          value={formatDA(latest.total_payable)}
          hint={latest.due_date ? `Due ${formatDate(latest.due_date)}` : null}
        />
        <StatCard
          icon={Zap}
          label="Consumption"
          value={`${formatNumber(latest.kwh)} kWh`}
          hint={change ? `${signed(change.kwh_change_pct)}% vs ${change.label}` : null}
          hintTone={change && change.kwh_change_pct > 0 ? 'bad' : 'good'}
        />
        <StatCard
          icon={Gauge}
          label="Average price"
          value={`${formatNumber(analytics.average_price_per_kwh, 2)} DZD/kWh`}
        />
        <StatCard
          icon={TrendingUp}
          label="Next kWh costs"
          value={`${formatNumber(analytics.marginal_price_per_kwh ?? 0, 2)} DZD`}
          hint="price in your highest tranche"
        />
      </div>

      {analytics.flags.length > 0 && (
        <div className="mt-6 space-y-2">
          {analytics.flags.map((flag) => (
            <div
              key={flag}
              className="flex items-start gap-3 rounded-r-xl border-l-4 border-amber-500 bg-amber-500/10 p-4 text-sm text-amber-900"
            >
              <AlertTriangle size={18} className="mt-0.5 shrink-0 text-amber-600" />
              {flag}
            </div>
          ))}
        </div>
      )}

      <div className="mt-6 grid gap-6 xl:grid-cols-[minmax(0,2fr)_minmax(0,1fr)]">
        <Card title="Consumption per quarter" icon={Zap} bodyClassName="relative min-h-[22rem]">
          <div className="absolute inset-0 p-3">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={consumptionData} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
                <XAxis
                  dataKey="period"
                  tick={TICK}
                  tickLine={false}
                  axisLine={false}
                  tickMargin={8}
                  interval={consumptionData.length <= 8 ? 0 : 'preserveStartEnd'}
                />
                <YAxis tick={TICK} tickLine={false} axisLine={false} width={44} />
                <Tooltip
                  cursor={{ fill: 'rgba(245, 158, 11, 0.08)' }}
                  formatter={(value) => [`${formatNumber(value)} kWh`, 'Consumption']}
                />
                <Bar dataKey="kwh" fill={AMBER} radius={[6, 6, 0, 0]} maxBarSize={72} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Card>

        <div className="space-y-6">
          <Card title="Cost by tranche (before tax)" icon={Layers}>
            <div className="h-44">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={trancheData} layout="vertical" margin={{ left: 0, right: 12 }}>
                  <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#e2e8f0" />
                  <XAxis type="number" hide />
                  <YAxis
                    type="category"
                    dataKey="name"
                    width={76}
                    tick={TICK}
                    tickLine={false}
                    axisLine={false}
                  />
                  <Tooltip
                    cursor={{ fill: 'rgba(245, 158, 11, 0.08)' }}
                    formatter={(value) => [formatDA(value), 'Cost']}
                  />
                  <Bar dataKey="cost" fill={AMBER} radius={[0, 6, 6, 0]} maxBarSize={28} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </Card>

          <Card title="Bill quick summary" icon={Receipt}>
            <dl className="divide-y divide-slate-100">
              <DataRow label="Quarter" value={periodLabel(latest)} />
              <DataRow label="Invoice date" value={formatDate(latest.invoice_date)} />
              <DataRow label="Due date" value={formatDate(latest.due_date)} />
              <DataRow
                label="Meter reading"
                value={`${formatNumber(latest.old_index)} → ${formatNumber(latest.new_index)}`}
              />
              <DataRow label="Electricity (before tax)" value={formatDA(latest.energy_amount_ht)} />
              <DataRow label="Total to pay" value={formatDA(latest.total_payable)} strong />
            </dl>
            <Link
              to={`/insights?bill=${latest.id}`}
              className="mt-4 flex w-full items-center justify-center rounded-lg border border-slate-200 px-3 py-2 text-sm font-medium text-slate-700 transition hover:border-amber-400 hover:text-amber-700"
            >
              Explain this bill
            </Link>
          </Card>
        </div>
      </div>
    </>
  )
}
import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { Lightbulb, ListChecks, Loader2, PiggyBank, Plug, Snowflake, Sparkles, Layers } from 'lucide-react'
import Card from '../components/Card'
import PageHeader from '../components/PageHeader'
import { getAnalytics, getBills, getInsight } from '../lib/api'
import { periodLabel, uniqueQuarters } from '../lib/bills'
import { CURRENCY, formatDA, formatNumber, signed } from '../lib/format'

const LANGUAGES = [
  { code: 'en', label: 'English' },
  { code: 'fr', label: 'Français' },
  { code: 'ar', label: 'العربية' },
]

const REDUCE_OPTIONS = [50, 100, 200, 300]
const TIER_COLORS = ['bg-amber-300', 'bg-amber-400', 'bg-amber-500', 'bg-amber-600']

const TIPS = [
  {
    icon: Snowflake,
    title: 'Cool smarter',
    text: 'Set the air conditioning a few degrees higher and keep doors and windows closed while it runs.',
  },
  {
    icon: Plug,
    title: 'Cut standby power',
    text: 'Switch off TVs, decoders and chargers at the power strip when you are not using them.',
  },
  {
    icon: Lightbulb,
    title: 'Switch to LED',
    text: 'LED bulbs give the same light with a fraction of the electricity.',
  },
]

function buildTakeaways(bill, analytics) {
  const items = [
    {
      text: `You used ${formatNumber(bill.kwh)} kWh. Electricity cost ${formatDA(bill.energy_amount_ht)} before tax.`,
    },
    {
      text: `On average you pay ${formatNumber(analytics.average_price_per_kwh, 2)} ${CURRENCY} per kWh, but the next kWh costs ${formatNumber(analytics.marginal_price_per_kwh ?? 0, 2)} ${CURRENCY}.`,
    },
  ]
  analytics.flags.forEach((flag) => items.push({ text: flag, warn: true }))

  const change = analytics.comparisons[0]
  if (analytics.flags.length === 0 && change) {
    items.push({
      text: `Consumption changed by ${signed(change.kwh_change_pct)}% compared with ${change.label}.`,
    })
  }
  return items
}

export default function Insights() {
  const [searchParams] = useSearchParams()
  const [bills, setBills] = useState([])
  const [billId, setBillId] = useState(searchParams.get('bill') ?? '')
  const [language, setLanguage] = useState('en')
  const [reduceKwh, setReduceKwh] = useState(100)
  const [analytics, setAnalytics] = useState(null)
  const [insight, setInsight] = useState(null)
  const [writing, setWriting] = useState(false)
  const [error, setError] = useState(null)

  useEffect(() => {
    getBills()
      .then((data) => {
        const list = uniqueQuarters(data)
        setBills(list)
        setBillId((current) =>
          list.some((b) => String(b.id) === current)
            ? current
            : list.length > 0
              ? String(list[list.length - 1].id)
              : '',
        )
      })
      .catch((e) => setError(e.message))
  }, [])

  useEffect(() => {
    if (!billId) return
    let cancelled = false
    getAnalytics(billId, reduceKwh)
      .then((data) => {
        if (!cancelled) {
          setAnalytics(data)
          setError(null)
        }
      })
      .catch((e) => {
        if (!cancelled) setError(e.message)
      })
    return () => {
      cancelled = true
    }
  }, [billId, reduceKwh])

  const bill = bills.find((b) => String(b.id) === billId)
  const ready = bill && analytics && analytics.bill_id === bill.id

  function selectBill(id) {
    setBillId(id)
    setInsight(null)
  }

  async function handleExplain() {
    setWriting(true)
    setError(null)
    try {
      setInsight(await getInsight(billId, language))
    } catch (e) {
      setError(e.message)
    } finally {
      setWriting(false)
    }
  }

  const savings = ready ? analytics.savings : null
  const afterPct =
    ready && bill.energy_amount_ht > 0
      ? Math.max(0, (savings.new_cost_ht / bill.energy_amount_ht) * 100)
      : 0

  return (
    <>
      <PageHeader title="Insights" subtitle="What your bill means, in natural language." />

      <div className="space-y-6">
        <Card>
          <div className="flex flex-wrap items-end gap-4">
            <label className="text-sm">
              <span className="font-medium text-slate-700">Bill</span>
              <select
                value={billId}
                onChange={(e) => selectBill(e.target.value)}
                className="mt-1 block rounded-lg border border-slate-300 bg-white px-3 py-2"
              >
                {bills.map((b) => (
                  <option key={b.id} value={b.id}>
                    {periodLabel(b)}
                  </option>
                ))}
              </select>
            </label>

            <div className="flex gap-1">
              {LANGUAGES.map(({ code, label }) => (
                <button
                  key={code}
                  onClick={() => setLanguage(code)}
                  className={`rounded-lg px-3 py-2 text-sm font-medium transition ${
                    language === code
                      ? 'bg-amber-500 text-white'
                      : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                  }`}
                >
                  {label}
                </button>
              ))}
            </div>

            <button
              onClick={handleExplain}
              disabled={writing || !billId}
              className="flex items-center gap-2 rounded-lg bg-slate-900 px-4 py-2 text-sm font-medium text-white transition hover:bg-slate-700 disabled:opacity-50"
            >
              {writing ? (
                <>
                  <Loader2 className="animate-spin" size={16} /> Writing...
                </>
              ) : (
                <>
                  <Sparkles size={16} /> Explain in words
                </>
              )}
            </button>
          </div>
        </Card>

        {bills.length === 0 && !error && (
          <p className="text-slate-500">Save a bill first, then come back here.</p>
        )}

        {error && (
          <div className="rounded-r-xl border-l-4 border-red-500 bg-red-500/10 p-4 text-sm text-red-800">
            {error}
          </div>
        )}

        {insight && (
          <Card title="In plain words" icon={Sparkles}>
            <p
              dir={insight.language === 'ar' ? 'rtl' : 'ltr'}
              className="whitespace-pre-line leading-relaxed text-slate-700"
            >
              {insight.explanation}
            </p>
          </Card>
        )}

        {ready && (
          <div className="grid gap-6 xl:grid-cols-2">
            <Card title="Key takeaways" icon={ListChecks}>
              <ul className="space-y-3">
                {buildTakeaways(bill, analytics).map((item) => (
                  <li key={item.text} className="flex gap-3 text-sm text-slate-700">
                    <span
                      className={`mt-1.5 h-2 w-2 shrink-0 rounded-full ${
                        item.warn ? 'bg-amber-500' : 'bg-slate-300'
                      }`}
                    />
                    {item.text}
                  </li>
                ))}
              </ul>
            </Card>

            <Card title="Cost breakdown" icon={Layers}>
              <div className="space-y-4">
                {analytics.tranches.map((t) => (
                  <div key={t.tranche_number}>
                    <div className="flex items-baseline justify-between text-sm">
                      <span className="font-medium text-slate-700">
                        Tranche {t.tranche_number}
                      </span>
                      <span className="text-slate-500">
                        {formatNumber(t.kwh)} kWh × {formatNumber(t.unit_price, 2)}
                      </span>
                    </div>
                    <div className="mt-1.5 h-2.5 overflow-hidden rounded-full bg-slate-100">
                      <div
                        className={`h-full rounded-full ${TIER_COLORS[Math.min(t.tranche_number - 1, 3)]}`}
                        style={{ width: `${t.share_of_cost}%` }}
                      />
                    </div>
                    <div className="mt-1 flex justify-between text-xs text-slate-500">
                      <span>{t.share_of_cost}% of the cost</span>
                      <span>{formatDA(t.cost)}</span>
                    </div>
                  </div>
                ))}
              </div>
            </Card>

            <Card title="Actionable savings" icon={PiggyBank} className="xl:col-span-2">
              <div className="grid gap-8 md:grid-cols-2">
                <div>
                  <p className="text-sm text-slate-500">
                    The kWh you avoid are the most expensive ones. How much less would you use per
                    quarter?
                  </p>
                  <div className="mt-3 flex flex-wrap gap-2">
                    {REDUCE_OPTIONS.map((amount) => (
                      <button
                        key={amount}
                        onClick={() => setReduceKwh(amount)}
                        className={`rounded-lg border px-3 py-1.5 text-sm font-medium transition ${
                          reduceKwh === amount
                            ? 'border-amber-500 bg-amber-500/10 text-amber-700'
                            : 'border-slate-200 text-slate-600 hover:border-amber-400'
                        }`}
                      >
                        {amount} kWh
                      </button>
                    ))}
                  </div>

                  <div className="mt-5 rounded-r-xl border-l-4 border-emerald-500 bg-emerald-500/10 p-4">
                    <p className="text-sm text-emerald-800">You could save about</p>
                    <p className="text-3xl font-bold text-emerald-700">
                      {formatDA(savings.saving_ht)}
                    </p>
                    <p className="text-xs text-emerald-800/80">
                      before tax, by using {formatNumber(savings.reduce_kwh)} kWh less per quarter
                    </p>
                  </div>

                  <div className="mt-5 space-y-2 text-xs text-slate-500">
                    <div>
                      <div className="flex justify-between">
                        <span>Electricity now</span>
                        <span>{formatDA(bill.energy_amount_ht)}</span>
                      </div>
                      <div className="mt-1 h-2 rounded-full bg-slate-300" />
                    </div>
                    <div>
                      <div className="flex justify-between">
                        <span>After saving</span>
                        <span>{formatDA(savings.new_cost_ht)}</span>
                      </div>
                      <div className="mt-1 h-2 rounded-full bg-slate-100">
                        <div
                          className="h-full rounded-full bg-emerald-500"
                          style={{ width: `${afterPct}%` }}
                        />
                      </div>
                    </div>
                  </div>
                </div>

                <ul className="space-y-4">
                  {TIPS.map(({ icon: Icon, title, text }) => (
                    <li key={title} className="flex gap-3">
                      <span className="h-fit rounded-lg bg-amber-500/10 p-2 text-amber-600">
                        <Icon size={18} />
                      </span>
                      <div>
                        <p className="text-sm font-semibold text-slate-800">{title}</p>
                        <p className="text-sm text-slate-500">{text}</p>
                      </div>
                    </li>
                  ))}
                </ul>
              </div>
            </Card>
          </div>
        )}
      </div>
    </>
  )
}
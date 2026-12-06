import { useEffect, useRef, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { Bot, FileText, Loader2, Send, ShieldCheck, Trash2 } from 'lucide-react'
import Card, { cardClass } from '../components/Card'
import DataRow from '../components/DataRow'
import PageHeader from '../components/PageHeader'
import { clearChatHistory, getBills, getChatHistory, sendChat } from '../lib/api'
import { periodLabel, uniqueQuarters } from '../lib/bills'
import { formatDA, formatNumber } from '../lib/format'

const SUGGESTIONS = [
  'Why is the last kWh the most expensive?',
  'How can I reduce my consumption in summer?',
  'What is the stamp duty on my bill?',
]

const LANGUAGES = [
  { code: 'en', label: 'English' },
  { code: 'fr', label: 'Français' },
  { code: 'ar', label: 'العربية' },
]

function Message({ message }) {
  const mine = message.role === 'user'
  return (
    <div className={`flex ${mine ? 'justify-end' : 'justify-start'}`}>
      <div
        className={`max-w-[85%] rounded-2xl px-4 py-3 text-sm ${
          mine
            ? 'bg-amber-500 text-white'
            : message.isError
              ? 'border-l-4 border-red-500 bg-red-500/10 text-red-800'
              : 'bg-slate-100 text-slate-800'
        }`}
      >
        <p className="whitespace-pre-line">{message.text}</p>
        {message.sources?.length > 0 && (
          <div className="mt-3 space-y-1 border-t border-slate-200 pt-2 text-xs text-slate-500">
            {message.sources.map((s, i) => (
              <details key={i}>
                <summary className="cursor-pointer">Source: {s.source}</summary>
                <p className="mt-1">{s.excerpt}</p>
              </details>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

export default function Assistant() {
  const [searchParams] = useSearchParams()
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [language, setLanguage] = useState('en')
  const [bills, setBills] = useState([])
  const [billsLoaded, setBillsLoaded] = useState(false)
  const [billId, setBillId] = useState(searchParams.get('bill') ?? '') // '' = no bill
  const [loadingHistory, setLoadingHistory] = useState(false)
  const [sending, setSending] = useState(false)
  const listRef = useRef(null)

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
      .catch(() => {})
      .finally(() => setBillsLoaded(true))
  }, [])

  const selectedBill = bills.find((b) => String(b.id) === billId) ?? null
  const selectedBillId = selectedBill ? selectedBill.id : null

  // Load the saved conversation whenever the selected bill changes
  useEffect(() => {
    if (!billsLoaded) return
    let cancelled = false
    setLoadingHistory(true)
    getChatHistory(selectedBillId)
      .then((data) => {
        if (!cancelled) setMessages(data)
      })
      .catch(() => {
        if (!cancelled) setMessages([])
      })
      .finally(() => {
        if (!cancelled) setLoadingHistory(false)
      })
    return () => {
      cancelled = true
    }
  }, [billsLoaded, selectedBillId])

  useEffect(() => {
    const list = listRef.current
    if (list) list.scrollTo({ top: list.scrollHeight, behavior: 'smooth' })
  }, [messages, sending])

  async function send(text) {
    const question = text.trim()
    if (question.length < 3 || sending) return

    setMessages((m) => [...m, { role: 'user', text: question }])
    setInput('')
    setSending(true)
    try {
      const reply = await sendChat({ question, language, bill_id: selectedBillId })
      setMessages((m) => [...m, { role: 'assistant', text: reply.answer, sources: reply.sources }])
    } catch (e) {
      setMessages((m) => [...m, { role: 'assistant', text: e.message, isError: true }])
    } finally {
      setSending(false)
    }
  }

  async function handleClear() {
    if (!window.confirm('Delete this conversation?')) return
    try {
      await clearChatHistory(selectedBillId)
      setMessages([])
    } catch (e) {
      setMessages((m) => [...m, { role: 'assistant', text: e.message, isError: true }])
    }
  }

  return (
    <>
      <PageHeader
        title="Assistant"
        subtitle="Ask questions about your bill and your tariff."
      />

      <div className="grid gap-6 xl:grid-cols-[320px_minmax(0,1fr)]">
        <aside className="space-y-6">
          <Card title="Active bill context" icon={FileText}>
            <label className="block text-sm">
              <span className="font-medium text-slate-700">Bill used by the assistant</span>
              <select
                value={billId}
                onChange={(e) => setBillId(e.target.value)}
                disabled={sending}
                className="mt-1 block w-full rounded-lg border border-slate-300 bg-white px-3 py-2 disabled:opacity-60"
              >
                <option value="">No bill (general questions)</option>
                {bills.map((b) => (
                  <option key={b.id} value={b.id}>
                    {periodLabel(b)}
                  </option>
                ))}
              </select>
            </label>

            {selectedBill ? (
              <dl className="mt-3 divide-y divide-slate-100">
                <DataRow label="Quarter" value={periodLabel(selectedBill)} />
                <DataRow
                  label="Meter reading"
                  value={`${formatNumber(selectedBill.old_index)} → ${formatNumber(selectedBill.new_index)}`}
                />
                <DataRow label="Consumption" value={`${formatNumber(selectedBill.kwh)} kWh`} />
                <DataRow label="Total amount" value={formatDA(selectedBill.total_payable)} strong />
              </dl>
            ) : (
              <p className="mt-4 text-sm text-slate-500">
                No bill selected. The assistant will answer general questions about tariffs and
                saving energy.
              </p>
            )}

            <p className="mt-4 flex gap-2 rounded-lg bg-slate-50 p-3 text-xs text-slate-500">
              <ShieldCheck size={16} className="shrink-0 text-amber-500" />
              In the chat, the AI receives only the figures of this bill (consumption, tranche
              prices, costs and comparisons), never the document itself. Each bill keeps its own
              saved conversation.
            </p>
          </Card>

          <Card title="Answer language">
            <div className="flex gap-1">
              {LANGUAGES.map(({ code, label }) => (
                <button
                  key={code}
                  onClick={() => setLanguage(code)}
                  className={`flex-1 rounded-lg px-2 py-2 text-sm font-medium transition ${
                    language === code
                      ? 'bg-amber-500 text-white'
                      : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                  }`}
                >
                  {label}
                </button>
              ))}
            </div>
          </Card>
        </aside>

        <section
          className={`flex h-[70vh] min-h-[480px] flex-col overflow-hidden xl:h-[calc(100vh-13rem)] ${cardClass}`}
        >
          <header className="flex shrink-0 items-center gap-3 border-b border-slate-200/80 px-5 py-3">
            <span className="rounded-lg bg-amber-500/10 p-2 text-amber-600">
              <Bot size={18} />
            </span>
            <div>
              <p className="text-sm font-semibold text-slate-800">Bill assistant</p>
              <p className="text-xs text-slate-500">
                {selectedBill ? `Using your ${periodLabel(selectedBill)} bill` : 'General questions'}
              </p>
            </div>
            {messages.length > 0 && (
              <button
                onClick={handleClear}
                disabled={sending}
                className="ml-auto flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-xs font-medium text-slate-500 transition hover:bg-red-50 hover:text-red-600 disabled:opacity-50"
              >
                <Trash2 size={14} /> Clear
              </button>
            )}
          </header>

          <div ref={listRef} className="flex-1 space-y-4 overflow-y-auto scroll-smooth p-5">
            {loadingHistory && (
              <p className="flex items-center gap-2 text-sm text-slate-500">
                <Loader2 className="animate-spin" size={16} /> Loading conversation...
              </p>
            )}

            {!loadingHistory && messages.length === 0 && (
              <div className="flex h-full flex-col items-center justify-center gap-4 text-center">
                <p className="text-sm text-slate-500">Try one of these, or type your own question.</p>
                <div className="flex flex-wrap justify-center gap-2">
                  {SUGGESTIONS.map((s) => (
                    <button
                      key={s}
                      onClick={() => send(s)}
                      className="rounded-full border border-slate-200 px-3 py-1.5 text-sm text-slate-600 transition hover:border-amber-400 hover:text-amber-700"
                    >
                      {s}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {messages.map((m, i) => (
              <Message key={i} message={m} />
            ))}

            {sending && (
              <p className="flex items-center gap-2 text-sm text-slate-500">
                <Loader2 className="animate-spin" size={16} /> Thinking...
              </p>
            )}
          </div>

          <form
            onSubmit={(e) => {
              e.preventDefault()
              send(input)
            }}
            className="flex shrink-0 gap-2 border-t border-slate-200/80 bg-white p-3"
          >
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              maxLength={500}
              placeholder="Ask about your bill or your tariff..."
              className="flex-1 rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none transition focus:ring-2 focus:ring-amber-400"
            />
            <button
              type="submit"
              disabled={sending}
              className="rounded-lg bg-amber-500 px-4 text-white transition hover:bg-amber-600 disabled:opacity-50"
            >
              <Send size={18} />
            </button>
          </form>
        </section>
      </div>
    </>
  )
}
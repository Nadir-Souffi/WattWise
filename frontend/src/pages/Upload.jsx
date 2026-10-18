import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { AlertTriangle, Eye, FileText, FileUp, History, Loader2 } from 'lucide-react'
import Card from '../components/Card'
import PageHeader from '../components/PageHeader'
import { createBill, extractBill, getBills } from '../lib/api'
import { periodLabel } from '../lib/bills'
import { formatDate } from '../lib/format'

const ACCEPTED = ['image/png', 'image/jpeg', 'application/pdf']
const MAX_BYTES = 10 * 1024 * 1024

const FIELDS = [
  { name: 'invoice_number', label: 'Invoice number', type: 'text' },
  { name: 'year', label: 'Year', type: 'number' },
  { name: 'quarter', label: 'Quarter (1-4)', type: 'number' },
  { name: 'invoice_date', label: 'Invoice date', type: 'date' },
  { name: 'due_date', label: 'Due date', type: 'date' },
  { name: 'old_index', label: 'Old meter index', type: 'number' },
  { name: 'new_index', label: 'New meter index', type: 'number' },
  { name: 'kwh', label: 'Consumption (kWh)', type: 'number' },
  { name: 'energy_amount_ht', label: 'Electricity before tax (DZD)', type: 'number' },
  { name: 'total_payable', label: 'Total to pay (DZD)', type: 'number' },
]

const primaryButton =
  'flex w-full items-center justify-center gap-2 rounded-lg bg-amber-500 px-4 py-2.5 text-sm font-medium text-white transition hover:bg-amber-600 disabled:cursor-not-allowed disabled:opacity-50'

const asText = (v) => (v === null || v === undefined ? '' : String(v))
const toNumber = (v) => (v === '' ? null : Number(v))

function validateFile(file) {
  if (!ACCEPTED.includes(file.type)) return 'Only PDF, PNG or JPG files are accepted.'
  if (file.size > MAX_BYTES) return 'This file is larger than 10 MB.'
  return null
}

const formatSize = (bytes) =>
  bytes < 1024 * 1024 ? `${Math.round(bytes / 1024)} KB` : `${(bytes / 1024 / 1024).toFixed(1)} MB`

// API draft (nulls, numbers)  ->  form values (all strings)
function toForm(bill) {
  const form = {
    tranches: bill.tranches.map((t) => ({
      tranche_number: t.tranche_number,
      kwh: asText(t.kwh),
      unit_price: asText(t.unit_price),
    })),
  }
  FIELDS.forEach(({ name }) => {
    form[name] = asText(bill[name])
  })
  return form
}

// form values (strings)  ->  API payload (numbers, nulls)
function toPayload(form) {
  const payload = {
    tranches: form.tranches.map((t) => ({
      tranche_number: t.tranche_number,
      kwh: toNumber(t.kwh),
      unit_price: toNumber(t.unit_price),
    })),
  }
  FIELDS.forEach(({ name, type }) => {
    const value = form[name]
    payload[name] = value === '' ? null : type === 'number' ? Number(value) : value
  })
  return payload
}

function Field({ label, flagged, ...props }) {
  return (
    <label className="block text-sm">
      <span className="font-medium text-slate-700">{label}</span>
      <input
        {...props}
        className={`mt-1 w-full rounded-lg border px-3 py-2 outline-none transition focus:ring-2 focus:ring-amber-400 ${
          flagged ? 'border-amber-400 bg-amber-50' : 'border-slate-300 bg-white'
        }`}
      />
    </label>
  )
}

function Dropzone({ file, compact, disabled, onFile }) {
  const [dragging, setDragging] = useState(false)

  function handleDrop(event) {
    event.preventDefault()
    setDragging(false)
    if (disabled) return
    const dropped = event.dataTransfer.files[0]
    if (dropped) onFile(dropped)
  }

  return (
    <label
      onDragOver={(e) => {
        e.preventDefault()
        if (!disabled) setDragging(true)
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={handleDrop}
      className={`flex cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed p-8 text-center transition duration-200 ${
        compact ? 'min-h-[150px]' : 'min-h-[340px]'
      } ${
        dragging
          ? 'border-amber-500 bg-amber-500/10'
          : 'border-slate-300 bg-white hover:border-amber-400 hover:bg-amber-500/5'
      } ${disabled ? 'pointer-events-none opacity-60' : ''}`}
    >
      <span className="rounded-full bg-amber-500/10 p-4 text-amber-600">
        <FileUp size={compact ? 22 : 32} />
      </span>

      {file ? (
        <>
          <p className="mt-4 max-w-full truncate font-semibold text-slate-800">{file.name}</p>
          <p className="mt-1 text-sm text-slate-500">
            {formatSize(file.size)} · click or drop to replace
          </p>
        </>
      ) : (
        <>
          <p className="mt-4 text-lg font-semibold text-slate-800">Drag and drop your bill here</p>
          <p className="mt-1 text-sm text-slate-500">or click to browse your files</p>
        </>
      )}

      <div className="mt-5 flex flex-wrap justify-center gap-2 text-xs font-medium text-slate-500">
        {['PDF', 'PNG', 'JPG', 'Up to 10 MB'].map((spec) => (
          <span key={spec} className="rounded-full border border-slate-200 bg-slate-50 px-2.5 py-1">
            {spec}
          </span>
        ))}
      </div>

      <input
        type="file"
        accept=".pdf,.png,.jpg,.jpeg,application/pdf,image/png,image/jpeg"
        className="hidden"
        disabled={disabled}
        onChange={(e) => {
          const chosen = e.target.files[0]
          if (chosen) onFile(chosen)
          e.target.value = '' // allows choosing the same file again
        }}
      />
    </label>
  )
}

function PreviewPane({ file, url, reading }) {
  return (
    <Card title="Document preview" icon={Eye} bodyClassName="relative">
      {file.type === 'application/pdf' ? (
        <iframe
          title="Bill preview"
          src={url}
          className="h-[560px] w-full rounded-lg border border-slate-200"
        />
      ) : (
        <img
          src={url}
          alt="Your bill"
          className="max-h-[560px] w-full rounded-lg border border-slate-200 object-contain"
        />
      )}
      {reading && (
        <div className="absolute inset-0 flex flex-col items-center justify-center gap-3 rounded-b-2xl bg-white/80 backdrop-blur-sm">
          <Loader2 className="animate-spin text-amber-500" size={32} />
          <p className="text-sm font-medium text-slate-700">Reading your bill...</p>
          <p className="text-xs text-slate-500">This can take up to a minute.</p>
        </div>
      )}
    </Card>
  )
}

function RecentUploads({ bills }) {
  const rows = [...bills].reverse().slice(0, 6) // newest period first

  return (
    <Card title="Recent uploads" icon={History}>
      {rows.length === 0 ? (
        <p className="py-10 text-center text-sm text-slate-500">
          No bills yet. The bills you save will appear here.
        </p>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="text-xs uppercase tracking-wide text-slate-400">
                <th className="pb-3 pr-4 font-medium">Date</th>
                <th className="pb-3 pr-4 font-medium">Bill</th>
                <th className="pb-3 pr-4 font-medium">Status</th>
                <th className="pb-3 text-right font-medium">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {rows.map((b) => (
                <tr key={b.id} className="transition hover:bg-slate-50">
                  <td className="whitespace-nowrap py-3 pr-4 text-slate-600">
                    {b.invoice_date ? formatDate(b.invoice_date) : periodLabel(b)}
                  </td>
                  <td className="py-3 pr-4">
                    <span className="flex items-center gap-2 font-medium text-slate-800">
                      <FileText size={16} className="shrink-0 text-slate-400" />
                      {b.invoice_number ? `Invoice ${b.invoice_number}` : `Bill ${periodLabel(b)}`}
                    </span>
                  </td>
                  <td className="py-3 pr-4">
                    <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-500/10 px-2.5 py-1 text-xs font-medium text-emerald-700">
                      <span className="h-1.5 w-1.5 rounded-full bg-emerald-500" />
                      Saved
                    </span>
                  </td>
                  <td className="whitespace-nowrap py-3 text-right">
                    <Link
                      to={`/insights?bill=${b.id}`}
                      className="font-medium text-amber-600 hover:text-amber-700"
                    >
                      Explain
                    </Link>
                    <span className="px-2 text-slate-300">|</span>
                    <Link
                      to={`/assistant?bill=${b.id}`}
                      className="font-medium text-amber-600 hover:text-amber-700"
                    >
                      Ask
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </Card>
  )
}

export default function Upload() {
  const [file, setFile] = useState(null)
  const [previewUrl, setPreviewUrl] = useState(null)
  const [status, setStatus] = useState('idle') // idle | reading | review | saving
  const [form, setForm] = useState(null)
  const [warnings, setWarnings] = useState([])
  const [error, setError] = useState(null)
  const [bills, setBills] = useState([])
  const navigate = useNavigate()

  const busy = status === 'reading' || status === 'saving'
  const showReview = status === 'review' || status === 'saving'

  useEffect(() => {
    getBills().then(setBills).catch(() => {})
  }, [])

  useEffect(() => {
    if (!file) {
      setPreviewUrl(null)
      return
    }
    const url = URL.createObjectURL(file)
    setPreviewUrl(url)
    return () => URL.revokeObjectURL(url)
  }, [file])

  const flagged = new Set(
    warnings
      .filter((w) => w.startsWith('Missing value: '))
      .map((w) => w.replace('Missing value: ', '')),
  )

  function handleFile(chosen) {
    const problem = validateFile(chosen)
    if (problem) {
      setError(problem)
      return
    }
    setFile(chosen)
    setStatus('idle')
    setForm(null)
    setWarnings([])
    setError(null)
  }

  async function handleRead() {
    setStatus('reading')
    setError(null)
    try {
      const result = await extractBill(file)
      setForm(toForm(result.bill))
      setWarnings(result.warnings)
      setStatus('review')
    } catch (e) {
      setError(e.message)
      setStatus('idle')
    }
  }

  async function handleSave() {
    setStatus('saving')
    setError(null)
    try {
      await createBill(toPayload(form))
      navigate('/')
    } catch (e) {
      setError(e.message)
      setStatus('review')
    }
  }

  const setField = (name, value) => setForm((prev) => ({ ...prev, [name]: value }))

  const setTranche = (index, name, value) =>
    setForm((prev) => ({
      ...prev,
      tranches: prev.tranches.map((t, i) => (i === index ? { ...t, [name]: value } : t)),
    }))

  return (
    <>
      <PageHeader
        title="Upload a bill"
        subtitle="Take a photo or choose a file, and we'll read it for you."
      />

      {error && (
        <div className="mb-6 rounded-r-xl border-l-4 border-red-500 bg-red-500/10 p-4 text-sm text-red-800">
          {error}
        </div>
      )}

      <div className="grid items-start gap-6 xl:grid-cols-2">
        <div className="space-y-4">
          <Dropzone file={file} compact={showReview} disabled={busy} onFile={handleFile} />

          {file && !showReview && (
            <button onClick={handleRead} disabled={busy} className={primaryButton}>
              {status === 'reading' ? (
                <>
                  <Loader2 className="animate-spin" size={18} /> Reading your bill...
                </>
              ) : (
                'Read my bill'
              )}
            </button>
          )}

          {file && showReview && previewUrl && (
            <PreviewPane file={file} url={previewUrl} reading={false} />
          )}
        </div>

        <div>
          {showReview ? (
            <Card title="Check what we read" icon={FileText}>
              <p className="-mt-1 text-sm text-slate-500">
                Compare with your bill and correct anything that is wrong.
              </p>

              {warnings.length > 0 && (
                <div className="mt-4 space-y-2">
                  {warnings.map((w) => (
                    <div
                      key={w}
                      className="flex items-start gap-3 rounded-r-xl border-l-4 border-amber-500 bg-amber-500/10 p-3 text-sm text-amber-900"
                    >
                      <AlertTriangle size={16} className="mt-0.5 shrink-0 text-amber-600" />
                      {w}
                    </div>
                  ))}
                </div>
              )}

              <div className="mt-5 grid gap-4 sm:grid-cols-2">
                {FIELDS.map(({ name, label, type }) => (
                  <Field
                    key={name}
                    label={label}
                    type={type}
                    step={type === 'number' ? 'any' : undefined}
                    value={form[name]}
                    flagged={flagged.has(name)}
                    onChange={(e) => setField(name, e.target.value)}
                  />
                ))}
              </div>

              {form.tranches.length > 0 && (
                <>
                  <h3 className="mt-6 text-sm font-semibold text-slate-800">Tranches</h3>
                  <div className="mt-2 space-y-3">
                    {form.tranches.map((t, i) => (
                      <div key={i} className="grid grid-cols-[auto_1fr_1fr] items-end gap-3">
                        <span className="pb-2 text-sm text-slate-500">T{t.tranche_number}</span>
                        <Field
                          label="kWh"
                          type="number"
                          step="any"
                          value={t.kwh}
                          onChange={(e) => setTranche(i, 'kwh', e.target.value)}
                        />
                        <Field
                          label="Unit price (DZD)"
                          type="number"
                          step="any"
                          value={t.unit_price}
                          onChange={(e) => setTranche(i, 'unit_price', e.target.value)}
                        />
                      </div>
                    ))}
                  </div>
                </>
              )}

              <button onClick={handleSave} disabled={busy} className={`${primaryButton} mt-6`}>
                {status === 'saving' ? 'Saving...' : 'Confirm and save'}
              </button>
            </Card>
          ) : file && previewUrl ? (
            <PreviewPane file={file} url={previewUrl} reading={status === 'reading'} />
          ) : (
            <RecentUploads bills={bills} />
          )}
        </div>
      </div>
    </>
  )
}
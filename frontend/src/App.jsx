import { useState } from 'react';
import { motion } from 'framer-motion';
import { BrainCircuit, Search, FileText, ClipboardCheck, ArrowRight, Download } from 'lucide-react';
import axios from 'axios';
import { jsPDF } from 'jspdf';

const starterQueries = [
  'Analyze how generative AI is changing software engineering jobs in India.',
  'Evaluate the risks and opportunities of autonomous AI research agents in education.',
  'Compare the productivity impact of AI assistants across startup and enterprise teams.'
];

function App() {
  const [query, setQuery] = useState(starterQueries[0]);
  const [result, setResult] = useState(null);
  const [plan, setPlan] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (event) => {
    event.preventDefault();
    if (!query.trim()) {
      setError('Please enter a research question.');
      return;
    }

    setLoading(true);
    setError('');
    setResult(null);
    setPlan(null);

    try {
      const response = await axios.post('/api/research/plan', { query });
      setPlan(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'The research workflow could not be completed.');
    } finally {
      setLoading(false);
    }
  };

  const handleApprovePlan = async () => {
    setLoading(true);
    setError('');

    try {
      const response = await axios.post('/api/research', { query, approved: true });
      setPlan(null);
      setResult(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'The research workflow could not be completed.');
    } finally {
      setLoading(false);
    }
  };

  const handleRejectPlan = () => {
    setPlan(null);
    setError('Research plan rejected. Adjust the topic and try again.');
  };

  const handleDownloadPdf = () => {
    if (!result?.final_report) {
      return;
    }

    const doc = new jsPDF({ unit: 'pt', format: 'a4' });
    const pageWidth = doc.internal.pageSize.getWidth();
    const margin = 40;
    const maxTextWidth = pageWidth - margin * 2;
    const title = `ResearchAI Report: ${result.query || 'Research Summary'}`;
    const lines = doc.splitTextToSize(result.final_report, maxTextWidth);

    doc.setFontSize(18);
    doc.setTextColor(15, 23, 42);
    doc.text(title, margin, 50);

    let y = 90;
    doc.setFontSize(11);
    doc.setTextColor(30, 41, 59);

    lines.forEach((line) => {
      if (y > doc.internal.pageSize.getHeight() - margin) {
        doc.addPage();
        y = margin;
      }
      doc.text(line, margin, y);
      y += 14;
    });

    const filename = `${(result.query || 'research-report').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '')}.pdf`;
    doc.save(filename);
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <div className="mx-auto max-w-7xl px-6 py-10">
        <header className="mb-8 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="rounded-xl bg-cyan-500/20 p-2 text-cyan-300">
              <BrainCircuit size={28} />
            </div>
            <div>
              <p className="text-xs uppercase tracking-[0.2em] text-cyan-300">Autonomous Research Platform</p>
              <h1 className="text-2xl font-bold">ResearchAI</h1>
            </div>
          </div>
          <span className="rounded-full border border-cyan-500/30 bg-cyan-500/10 px-3 py-1 text-xs text-cyan-200">
            Research Smarter. Discover Deeper.
          </span>
        </header>

        <div className="grid gap-6 lg:grid-cols-[1.1fr_0.9fr]">
          <motion.section
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="rounded-3xl border border-slate-800 bg-slate-900/70 p-6 shadow-2xl shadow-cyan-950/40"
          >
            <div className="mb-4 flex items-center gap-3">
              <Search className="text-cyan-300" />
              <h2 className="text-xl font-semibold">Research brief</h2>
            </div>

            <form onSubmit={handleSubmit} className="space-y-5">
              <textarea
                value={query}
                onChange={(event) => setQuery(event.target.value)}
                rows={6}
                placeholder="Ask a research question..."
                className="w-full rounded-2xl border border-slate-700 bg-slate-950/60 p-4 text-base text-slate-100 outline-none ring-0 transition focus:border-cyan-400"
              />

              <div className="flex flex-wrap gap-2">
                {starterQueries.map((item) => (
                  <button
                    key={item}
                    type="button"
                    onClick={() => setQuery(item)}
                    className="rounded-full border border-slate-700 bg-slate-800 px-3 py-1.5 text-sm text-slate-200 transition hover:border-cyan-400 hover:text-cyan-200"
                  >
                    {item}
                  </button>
                ))}
              </div>

              <button
                type="submit"
                disabled={loading}
                className="inline-flex items-center gap-2 rounded-xl bg-cyan-500 px-5 py-3 font-medium text-slate-950 transition hover:bg-cyan-400 disabled:cursor-not-allowed disabled:opacity-60"
              >
                {loading ? 'Running agent workflow...' : 'Launch research'}
                <ArrowRight size={18} />
              </button>
            </form>

            {plan && (
              <div className="mt-4 rounded-2xl border border-cyan-500/40 bg-cyan-500/10 p-4 text-sm">
                <p className="mb-2 text-xs uppercase tracking-[0.2em] text-cyan-200">Research plan review</p>
                <h3 className="mb-3 text-lg font-semibold text-white">{plan.objective}</h3>
                <ul className="mb-4 list-disc space-y-2 pl-5 text-slate-200">
                  {(plan.sub_questions || []).map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ul>
                <div className="flex gap-3">
                  <button
                    type="button"
                    onClick={handleApprovePlan}
                    className="rounded-xl bg-cyan-500 px-4 py-2 font-medium text-slate-950 transition hover:bg-cyan-400"
                  >
                    Approve and run
                  </button>
                  <button
                    type="button"
                    onClick={handleRejectPlan}
                    className="rounded-xl border border-slate-600 bg-slate-900 px-4 py-2 font-medium text-slate-200 transition hover:border-slate-400"
                  >
                    Reject
                  </button>
                </div>
              </div>
            )}

            {error && (
              <div className="mt-4 rounded-xl border border-rose-500/40 bg-rose-500/10 p-3 text-sm text-rose-200">
                {error}
              </div>
            )}
          </motion.section>

          <motion.aside
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="space-y-4"
          >
            <div className="rounded-3xl border border-slate-800 bg-slate-900/70 p-5">
              <div className="mb-3 flex items-center gap-3 text-cyan-300">
                <ClipboardCheck />
                <h3 className="font-semibold">System workflow</h3>
              </div>
              <ul className="space-y-2 text-sm text-slate-300">
                <li>Planner Agent → decomposes research goals</li>
                <li>Research Agent → mines sources and evidence</li>
                <li>Summarizer Agent → extracts key claims</li>
                <li>Fact Checker Agent → validates claims</li>
                <li>Report Generator → assembles final brief</li>
              </ul>
            </div>

            <div className="rounded-3xl border border-slate-800 bg-slate-900/70 p-5">
              <div className="mb-3 flex items-center gap-3 text-violet-300">
                <FileText />
                <h3 className="font-semibold">Outputs</h3>
              </div>
              <p className="text-sm text-slate-300">
                Structured research objective, source summaries, evidence assessment, and a final markdown-ready report.
              </p>
            </div>
          </motion.aside>
        </div>

        {result && (
          <motion.section
            initial={{ opacity: 0, y: 24 }}
            animate={{ opacity: 1, y: 0 }}
            className="mt-8 rounded-3xl border border-slate-800 bg-slate-900/70 p-6"
          >
            <div className="mb-6 flex items-center justify-between gap-4">
              <div>
                <p className="text-xs uppercase tracking-[0.2em] text-cyan-300">Research output</p>
                <h3 className="mt-2 text-2xl font-semibold">{result.query}</h3>
              </div>
              <div className="flex items-center gap-3">
                <button
                  type="button"
                  onClick={handleDownloadPdf}
                  disabled={!result?.final_report}
                  className="inline-flex items-center gap-2 rounded-xl border border-cyan-500/40 bg-cyan-500/10 px-4 py-2 text-sm font-medium text-cyan-200 transition hover:bg-cyan-500/20 disabled:cursor-not-allowed disabled:opacity-50"
                >
                  <Download size={16} />
                  Download PDF
                </button>
                <span className="rounded-full border border-emerald-400/40 bg-emerald-500/10 px-3 py-1 text-xs text-emerald-200">
                  {result.status}
                </span>
              </div>
            </div>

            <div className="grid gap-6 lg:grid-cols-2">
              <div className="rounded-2xl border border-slate-800 bg-slate-950/60 p-4">
                <h4 className="mb-3 text-lg font-semibold text-cyan-200">Research objective</h4>
                <p className="text-sm leading-7 text-slate-300">{result.objective || 'Objective generated during the workflow.'}</p>
              </div>

              <div className="rounded-2xl border border-slate-800 bg-slate-950/60 p-4">
                <h4 className="mb-3 text-lg font-semibold text-cyan-200">Sub-questions</h4>
                <ul className="space-y-2 text-sm text-slate-300">
                  {(result.sub_questions || []).map((item) => (
                    <li key={item}>• {item}</li>
                  ))}
                </ul>
              </div>
            </div>

            <div className="mt-6 rounded-2xl border border-slate-800 bg-slate-950/60 p-4">
              <h4 className="mb-3 text-lg font-semibold text-cyan-200">Report preview</h4>
              <div className="prose prose-invert max-w-none whitespace-pre-line text-sm leading-7 text-slate-300">
                {result.final_report || 'The final report will appear here once the workflow is complete.'}
              </div>
            </div>
          </motion.section>
        )}
      </div>
    </div>
  );
}

export default App;

import { LeakTracker } from "../components/LeakTracker";
import { OpponentProfiler } from "../components/OpponentProfiler";
import { TableAdvisor } from "../components/TableAdvisor";

export default function Home() {
  return (
    <main className="mx-auto flex min-h-screen max-w-7xl flex-col gap-8 px-4 py-10 md:px-8">
      <section className="panel overflow-hidden">
        <div className="grid gap-8 p-8 lg:grid-cols-[1.1fr_0.9fr] lg:p-10">
          <div>
            <p className="text-sm uppercase tracking-[0.3em] text-brass">Big Data Poker Lab</p>
            <h1 className="mt-4 max-w-3xl font-display text-5xl leading-tight md:text-6xl">
              Turn noisy hand histories into table-ready strategy.
            </h1>
            <p className="mt-6 max-w-2xl text-base leading-7 text-slate-300">
              Parse raw poker logs with Hadoop, query player metrics through Hive, and surface human-readable guidance
              through a FastAPI-powered dashboard.
            </p>
          </div>

          <div className="rounded-[2rem] border border-white/10 bg-black/20 p-6">
            <p className="text-xs uppercase tracking-[0.2em] text-slate-400">Workflow</p>
            <div className="mt-5 space-y-3 text-sm text-slate-200">
              <div className="rounded-2xl border border-white/10 bg-white/5 p-4">1. Ingest `.txt`, `.csv`, or archive exports.</div>
              <div className="rounded-2xl border border-white/10 bg-white/5 p-4">2. Parse events with MapReduce and clean with Pig.</div>
              <div className="rounded-2xl border border-white/10 bg-white/5 p-4">3. Query Hive metrics through FastAPI.</div>
              <div className="rounded-2xl border border-white/10 bg-white/5 p-4">4. Get opponent reads, leaks, and table strategy advice.</div>
            </div>
          </div>
        </div>
      </section>

      <OpponentProfiler />
      <LeakTracker />
      <TableAdvisor />
    </main>
  );
}

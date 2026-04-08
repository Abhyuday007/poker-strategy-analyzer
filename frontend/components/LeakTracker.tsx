"use client";

import { useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { fetchLeaks, fetchPlayers } from "./api";
import type { LeakReport } from "./types";

export function LeakTracker() {
  const [players, setPlayers] = useState<string[]>([]);
  const [selected, setSelected] = useState<string>("");
  const [report, setReport] = useState<LeakReport | null>(null);
  const [error, setError] = useState<string>("");

  useEffect(() => {
    fetchPlayers()
      .then((data) => {
        setError("");
        setPlayers(data.players);
        if (data.players.length > 1) {
          setSelected(data.players[1]);
        } else if (data.players.length === 1) {
          setSelected(data.players[0]);
        }
      })
      .catch(() => {
        setPlayers([]);
        setReport(null);
        setError("Unable to load leak tracker players.");
      });
  }, []);

  useEffect(() => {
    if (!selected) {
      return;
    }
    fetchLeaks(selected)
      .then((nextReport) => {
        setReport(nextReport);
        setError("");
      })
      .catch(() => {
        setReport(null);
        setError("Unable to load leak report.");
      });
  }, [selected]);

  return (
    <section className="panel p-6">
      <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
        <div>
          <p className="text-sm uppercase tracking-[0.25em] text-brass">Personal Leak Tracker</p>
          <h2 className="mt-2 font-display text-3xl">See where your stack leaks by position.</h2>
        </div>
        <select
          className="rounded-2xl border border-white/10 bg-black/20 px-4 py-3 text-sm"
          value={selected}
          disabled={players.length === 0}
          onChange={(event) => setSelected(event.target.value)}
        >
          {players.map((player) => (
            <option key={player} value={player}>
              {player}
            </option>
          ))}
        </select>
      </div>

      {error ? <p className="mt-4 text-sm text-rose-300">{error}</p> : null}

      {report ? (
        <div className="mt-6 grid gap-5 lg:grid-cols-[1.1fr_0.9fr]">
          <div className="rounded-3xl bg-black/20 p-5">
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={report.position_breakdown}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.08)" />
                  <XAxis dataKey="position" stroke="#cbd5e1" />
                  <YAxis stroke="#cbd5e1" />
                  <Tooltip />
                  <Bar dataKey="bb_per_100" fill="#d4a64f" radius={[8, 8, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="space-y-3">
            {report.insights.map((insight) => (
              <div key={insight.title} className="rounded-3xl border border-white/10 bg-white/5 p-5">
                <p className="text-xs uppercase tracking-[0.2em] text-coral">{insight.severity}</p>
                <h3 className="mt-2 text-xl font-semibold">{insight.title}</h3>
                <p className="mt-3 text-sm leading-6 text-slate-300">{insight.description}</p>
              </div>
            ))}
          </div>
        </div>
      ) : null}
    </section>
  );
}

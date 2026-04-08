"use client";

import { useEffect, useState } from "react";
import { fetchPlayers, fetchTableStrategy } from "./api";
import type { TableStrategy } from "./types";

export function TableAdvisor() {
  const [players, setPlayers] = useState<string[]>([]);
  const [selected, setSelected] = useState<string[]>([]);
  const [strategy, setStrategy] = useState<TableStrategy | null>(null);
  const [error, setError] = useState<string>("");

  useEffect(() => {
    fetchPlayers()
      .then((data) => {
        setError("");
        setPlayers(data.players);
        setSelected(data.players.slice(0, 4));
      })
      .catch(() => {
        setPlayers([]);
        setStrategy(null);
        setError("Unable to load table players.");
      });
  }, []);

  useEffect(() => {
    if (selected.length === 0) {
      return;
    }
    fetchTableStrategy(selected)
      .then((nextStrategy) => {
        setStrategy(nextStrategy);
        setError("");
      })
      .catch(() => {
        setStrategy(null);
        setError("Unable to load table strategy.");
      });
  }, [selected]);

  function togglePlayer(player: string) {
    setSelected((current) =>
      current.includes(player) ? current.filter((entry) => entry !== player) : [...current, player].slice(0, 6)
    );
  }

  return (
    <section className="panel p-6">
      <p className="text-sm uppercase tracking-[0.25em] text-brass">Pre-Game Setup</p>
      <h2 className="mt-2 font-display text-3xl">Build a table profile before the session starts.</h2>

      <div className="mt-5 flex flex-wrap gap-3">
        {players.map((player) => {
          const active = selected.includes(player);
          return (
            <button
              key={player}
              type="button"
              onClick={() => togglePlayer(player)}
              className={`rounded-full border px-4 py-2 text-sm transition ${
                active ? "border-brass bg-brass/20 text-brass" : "border-white/10 bg-white/5 text-slate-300"
              }`}
            >
              {player}
            </button>
          );
        })}
      </div>

      {error ? <p className="mt-4 text-sm text-rose-300">{error}</p> : null}

      {strategy ? (
        <div className="mt-6 grid gap-4 lg:grid-cols-[0.8fr_1.2fr]">
          <div className="rounded-3xl bg-gradient-to-br from-coral/15 to-black/20 p-5">
            <p className="text-xs uppercase tracking-[0.2em] text-slate-300">Table Read</p>
            <p className="mt-3 text-3xl font-display text-brass">{strategy.dominant_persona}</p>
            <p className="mt-4 text-sm leading-6 text-slate-200">{strategy.recommendation}</p>
            <div className="mt-6 grid grid-cols-2 gap-3">
              <MiniStat label="Avg VPIP" value={`${strategy.average_vpip}%`} />
              <MiniStat label="Avg PFR" value={`${strategy.average_pfr}%`} />
            </div>
          </div>

          <div className="grid gap-3 md:grid-cols-2">
            {strategy.profile_summaries.map((profile) => (
              <div key={profile.player_name} className="rounded-3xl border border-white/10 bg-black/20 p-4">
                <p className="text-sm text-slate-300">{profile.player_name}</p>
                <div className="mt-2 flex items-center justify-between">
                  <p className="text-2xl font-display">{profile.persona}</p>
                  <p className="text-sm text-brass">{profile.bb_per_100} bb/100</p>
                </div>
                <p className="mt-3 text-sm text-slate-400">
                  VPIP {profile.vpip_pct}% | PFR {profile.pfr_pct}% | AF {profile.aggression_factor}
                </p>
              </div>
            ))}
          </div>
        </div>
      ) : null}
    </section>
  );
}

function MiniStat({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
      <p className="text-xs uppercase tracking-[0.2em] text-slate-400">{label}</p>
      <p className="mt-2 text-xl font-semibold">{value}</p>
    </div>
  );
}

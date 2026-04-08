"use client";

import { useEffect, useState } from "react";
import { fetchPlayers, fetchProfile } from "./api";
import type { OpponentProfile } from "./types";

export function OpponentProfiler() {
  const [players, setPlayers] = useState<string[]>([]);
  const [selected, setSelected] = useState<string>("");
  const [profile, setProfile] = useState<OpponentProfile | null>(null);
  const [error, setError] = useState<string>("");

  useEffect(() => {
    fetchPlayers()
      .then((data) => {
        setError("");
        setPlayers(data.players);
        if (data.players.length > 0) {
          setSelected(data.players[0]);
        }
      })
      .catch(() => setError("Unable to load player list."));
  }, []);

  useEffect(() => {
    if (!selected) {
      return;
    }
    fetchProfile(selected)
      .then((nextProfile) => {
        setProfile(nextProfile);
        setError("");
      })
      .catch(() => {
        setProfile(null);
        setError("Unable to load opponent profile.");
      });
  }, [selected]);

  return (
    <section className="panel p-6">
      <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
        <div>
          <p className="text-sm uppercase tracking-[0.25em] text-brass">Opponent Profiler</p>
          <h2 className="mt-2 font-display text-3xl">Translate raw stats into a persona.</h2>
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

      {profile ? (
        <div className="mt-6 grid gap-4 lg:grid-cols-[1.2fr_0.8fr]">
          <div className="rounded-3xl bg-black/20 p-5">
            <div className="flex items-end justify-between gap-4">
              <div>
                <p className="text-sm text-slate-300">{profile.player_name}</p>
                <p className="text-4xl font-display text-brass">{profile.persona}</p>
              </div>
              <p className="text-right text-sm text-slate-400">{profile.hands_played} hands tracked</p>
            </div>

            <div className="mt-6 grid grid-cols-2 gap-3 md:grid-cols-4">
              <Stat label="VPIP" value={`${profile.vpip_pct}%`} />
              <Stat label="PFR" value={`${profile.pfr_pct}%`} />
              <Stat label="AF" value={profile.aggression_factor.toString()} />
              <Stat label="bb/100" value={profile.bb_per_100.toString()} />
            </div>
          </div>

          <div className="rounded-3xl bg-gradient-to-br from-brass/20 to-coral/10 p-5">
            <p className="text-sm uppercase tracking-[0.25em] text-slate-200">Recommended Counterplay</p>
            <ul className="mt-4 space-y-3 text-sm text-slate-100">
              {profile.advice.map((item) => (
                <li key={item} className="rounded-2xl border border-white/10 bg-black/15 p-3">
                  {item}
                </li>
              ))}
            </ul>
          </div>
        </div>
      ) : null}
    </section>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
      <p className="text-xs uppercase tracking-[0.2em] text-slate-400">{label}</p>
      <p className="mt-2 text-2xl font-semibold">{value}</p>
    </div>
  );
}

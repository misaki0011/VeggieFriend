"use client";

import { useState } from "react";
import { api, type FriendshipInfo, type XPResponse } from "@/lib/api";

interface Props {
  veggieName: string;
  childName: string;
  friendship: FriendshipInfo;
  onXPGiven: (result: XPResponse) => void;
  onReset: () => Promise<void>;
  onDelete: () => void;
}

const XP_OPTIONS = [5, 10, 20, 30];

export default function VeggieCard({
  veggieName,
  childName,
  friendship,
  onXPGiven,
  onReset,
  onDelete,
}: Props) {
  const [selected, setSelected] = useState<number | null>(null);
  const [loading, setLoading] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleGive() {
    if (!selected) return;
    setLoading(true);
    setError(null);
    try {
      const result = await api.giveXP(selected, veggieName);
      onXPGiven(result);
      setSelected(null);
    } catch {
      setError("Could not give XP. Is the backend running?");
    } finally {
      setLoading(false);
    }
  }

  async function handleReset() {
    if (!confirm("Reset ALL XP to 0 and start over from level Stranger? This cannot be undone."))
      return;
    await onReset();
  }

  async function handleDelete() {
    if (!confirm(`Permanently delete all records of "${veggieName}"?`)) return;
    setDeleting(true);
    try {
      await api.removeVeggie(veggieName);
      onDelete();
    } catch {
      setError("Could not delete. Is the backend running?");
      setDeleting(false);
    }
  }

  return (
    <div className="bg-white rounded-3xl shadow-md p-5 flex flex-col gap-4 border border-green-100 w-full">
      <div className="flex items-center justify-between gap-2">
        <h3 className="font-bold text-green-800 text-lg capitalize">🌿 {veggieName}</h3>
        <div className="flex gap-2 shrink-0">
          <button
            onClick={handleReset}
            className="text-xs px-2.5 py-1 rounded-lg bg-amber-100 hover:bg-amber-200 text-amber-700 font-medium transition-colors"
          >
            Reset
          </button>
          <button
            onClick={handleDelete}
            disabled={deleting}
            className="text-xs px-2.5 py-1 rounded-lg bg-red-100 hover:bg-red-200 text-red-700 font-medium transition-colors disabled:opacity-50"
          >
            {deleting ? "…" : "Delete"}
          </button>
        </div>
      </div>

      <p className="text-sm text-gray-500">
        <span className="font-medium text-green-700">{friendship.name}</span>
        {" · "}Next goal:{" "}
        <span className="font-semibold text-amber-700">{friendship.exposure_task}</span>
      </p>

      <div className="flex flex-col gap-1">
        <label className="text-xs text-amber-600 font-medium">
          How brave was {childName}?
        </label>
        <div className="grid grid-cols-4 gap-2">
          {XP_OPTIONS.map((xp) => (
            <button
              key={xp}
              onClick={() => setSelected(xp)}
              className={`py-2 rounded-xl text-sm font-bold border-2 transition-all ${
                selected === xp
                  ? "bg-amber-400 border-amber-500 text-white scale-105"
                  : "bg-amber-50 border-amber-200 text-amber-700 hover:bg-amber-100"
              }`}
            >
              +{xp}
            </button>
          ))}
        </div>
      </div>

      {error && <p className="text-xs text-red-500">{error}</p>}

      <button
        onClick={handleGive}
        disabled={!selected || loading}
        className="w-full py-3 bg-green-400 hover:bg-green-500 disabled:bg-gray-200 disabled:text-gray-400 text-white font-bold rounded-2xl transition-all active:scale-95 text-sm"
      >
        {loading ? "Giving XP…" : `Give ${selected ? `+${selected}` : ""} XP!`}
      </button>
    </div>
  );
}

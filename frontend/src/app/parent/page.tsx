"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { api, type StateResponse, type XPResponse } from "@/lib/api";
import VeggieCard from "@/components/VeggieCard";
import FriendshipBar from "@/components/FriendshipBar";

const XP_OPTIONS = [5, 10, 20, 30];

export default function ParentView() {
  const [state, setState] = useState<StateResponse | null>(null);
  const [veggieList, setVeggieList] = useState<string[]>([]);
  const [levelUp, setLevelUp] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Maitake card XP state
  const [selected, setSelected] = useState<number | null>(null);
  const [giving, setGiving] = useState(false);
  const [formError, setFormError] = useState<string | null>(null);
  const [regenerating, setRegenerating] = useState(false);
  const [regenMsg, setRegenMsg] = useState<string | null>(null);

  useEffect(() => {
    api
      .getState()
      .then((s) => {
        setState(s);
        setVeggieList(s.vegetables_tried ?? []);
      })
      .catch(() => setError("Backend not reachable"));
  }, []);

  function handleXPGiven(result: XPResponse) {
    setState(result);
    setVeggieList(result.vegetables_tried ?? []);
    if (result.level_up && result.new_task) {
      setLevelUp(`Friendship level up! Next challenge: ${result.new_task}`);
      setTimeout(() => setLevelUp(null), 4000);
    }
  }

  const handleReset = useCallback(async () => {
    await api.reset();
    const s = await api.getState();
    setState(s);
    setVeggieList(s.vegetables_tried ?? []);
  }, []);

  function handleDelete(name: string) {
    setVeggieList((prev) => prev.filter((v) => v !== name));
  }

  async function handleGive() {
    if (!selected) return;
    setGiving(true);
    setFormError(null);
    try {
      const result = await api.giveXP(selected);
      handleXPGiven(result);
      setSelected(null);
    } catch {
      setFormError("Could not give XP. Is the backend running?");
    } finally {
      setGiving(false);
    }
  }

  async function handleMaitakeReset() {
    if (!confirm("Reset ALL XP to 0 and start over from level Stranger? This cannot be undone."))
      return;
    await handleReset();
  }

  async function handleRegenerate() {
    setRegenerating(true);
    setRegenMsg(null);
    try {
      const result = await api.regeneratePool();
      const veggieList = result.vegetables.length > 0
        ? result.vegetables.join(", ")
        : "no vegetables yet";
      setRegenMsg(`Regenerating dialogue for level ${result.queued} (${veggieList})…`);
      setTimeout(() => setRegenMsg(null), 5000);
    } catch {
      setRegenMsg("Could not start regeneration. Is the backend running?");
    } finally {
      setRegenerating(false);
    }
  }

  return (
    <div className="min-h-screen flex flex-col bg-gradient-to-b from-green-50 to-amber-50">
      <header className="flex justify-between items-center px-4 pt-4">
        <span className="text-lg font-bold text-green-700">Parent View</span>
        <Link
          href="/"
          className="text-xs bg-green-100 hover:bg-green-200 text-green-700 px-3 py-1.5 rounded-full font-medium transition-colors"
        >
          ← Kid view
        </Link>
      </header>

      <main className="flex-1 flex flex-col items-center px-4 py-8 gap-6 max-w-md mx-auto w-full">
        {error && (
          <p className="text-sm text-red-500 bg-red-50 px-4 py-2 rounded-xl w-full text-center">
            {error}
          </p>
        )}

        {levelUp && (
          <div className="w-full bg-green-100 border border-green-300 text-green-800 text-sm font-medium px-4 py-3 rounded-2xl text-center animate-fade-in">
            🎉 {levelUp}
          </div>
        )}

        {/* Maitake card — same style as VeggieCard */}
        {state && (
          <div className="bg-white rounded-3xl shadow-md p-5 flex flex-col gap-4 border border-green-100 w-full">
            <div className="flex items-center justify-between gap-2">
              <div>
                <h3 className="font-bold text-green-800 text-lg">
                  🍄 {state.character_name}
                </h3>
                <p className="text-xs text-gray-400 mt-0.5">
                  {state.child_name}&apos;s friendship
                </p>
              </div>
              <div className="flex gap-2 shrink-0">
                <button
                  onClick={handleRegenerate}
                  disabled={regenerating}
                  className="text-xs px-2.5 py-1 rounded-lg bg-green-100 hover:bg-green-200 text-green-700 font-medium transition-colors disabled:opacity-50"
                >
                  {regenerating ? "…" : "Regenerate"}
                </button>
                <button
                  onClick={handleMaitakeReset}
                  className="text-xs px-2.5 py-1 rounded-lg bg-amber-100 hover:bg-amber-200 text-amber-700 font-medium transition-colors"
                >
                  Reset
                </button>
              </div>
            </div>
            {regenMsg && (
              <p className="text-xs text-green-600 bg-green-50 px-3 py-2 rounded-xl animate-fade-in">
                ✓ {regenMsg}
              </p>
            )}

            <p className="text-sm text-gray-500">
              <span className="font-medium text-green-700">{state.friendship.name}</span>
              {" · "}Next goal:{" "}
              <span className="font-semibold text-amber-700">{state.friendship.exposure_task}</span>
            </p>

            <p className="text-xs text-gray-400 -mt-2">
              {state.friendship.total_xp} XP total ·{" "}
              {state.friendship.xp_to_next > 0
                ? `${state.friendship.xp_to_next} XP to next level`
                : "MAX LEVEL!"}
            </p>

            <div className="flex flex-col gap-1">
              <label className="text-xs text-amber-600 font-medium">
                How brave was {state.child_name}?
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

            {formError && <p className="text-xs text-red-500">{formError}</p>}

            <button
              onClick={handleGive}
              disabled={!selected || giving}
              className="w-full py-3 bg-green-400 hover:bg-green-500 disabled:bg-gray-200 disabled:text-gray-400 text-white font-bold rounded-2xl transition-all active:scale-95 text-sm"
            >
              {giving ? "Giving XP…" : `Give ${selected ? `+${selected}` : ""} XP!`}
            </button>
          </div>
        )}

        {/* Tried vegetable cards */}
        {veggieList.length > 0 && (
          <>
            <p className="text-xs text-gray-400 self-start -mb-2">Vegetables tried</p>
            {veggieList.map((name) => (
              <VeggieCard
                key={name}
                veggieName={name}
                childName={state?.child_name ?? "your child"}
                friendship={state?.friendship ?? {
                  level: 0,
                  name: "Stranger",
                  total_xp: 0,
                  xp_to_next: 10,
                  exposure_task: "Look at it",
                  quiz_enabled: false,
                }}
                onXPGiven={handleXPGiven}
                onReset={handleReset}
                onDelete={() => handleDelete(name)}
              />
            ))}
          </>
        )}
      </main>

      {state && (
        <footer>
          <FriendshipBar
            friendship={state.friendship}
            characterName={state.character_name}
          />
        </footer>
      )}
    </div>
  );
}

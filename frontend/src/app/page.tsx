"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { api, type ChatResponse, type StateResponse } from "@/lib/api";
import Character from "@/components/Character";
import DialogueBubble from "@/components/DialogueBubble";
import FriendshipBar from "@/components/FriendshipBar";

export default function KidView() {
  const [state, setState] = useState<StateResponse | null>(null);
  const [dialogue, setDialogue] = useState<ChatResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.getState().then(setState).catch(() => setError("Backend not reachable"));
  }, []);

  const handleTap = useCallback(
    async (selected_choice?: string) => {
      if (loading) return;
      setLoading(true);
      setError(null);
      try {
        const result = await api.chat(selected_choice);
        setDialogue(result);
        const newState = await api.getState();
        setState(newState);
      } catch {
        setError("Maitake is sleeping… try again!");
      } finally {
        setLoading(false);
      }
    },
    [loading]
  );

  const handleChoice = useCallback(
    (choice: string) => {
      setDialogue(null);
      handleTap(choice);
    },
    [handleTap]
  );

  const handleClose = useCallback(() => setDialogue(null), []);

  return (
    <div className="min-h-screen flex flex-col bg-gradient-to-b from-amber-50 to-green-50">
      <header className="relative flex items-center justify-center px-4 pt-4 pb-3 bg-green-500">
        <span className="text-lg font-bold text-white">Veggie Friend</span>
        <Link
          href="/parent"
          className="absolute right-4 text-xs bg-white/20 hover:bg-white/30 text-white px-3 py-1.5 rounded-full font-medium transition-colors"
        >
          Parent view
        </Link>
      </header>

      <main className="flex-1 flex flex-col items-center justify-center px-4 gap-6">
        {error && (
          <p className="text-sm text-red-500 bg-red-50 px-4 py-2 rounded-xl">{error}</p>
        )}

        {dialogue ? (
          <DialogueBubble
            dialogue={dialogue}
            onChoice={handleChoice}
            onClose={handleClose}
          />
        ) : (
          !loading && (
            <p className="text-sm text-amber-500 animate-pulse">
              Tap Maitake to chat!
            </p>
          )
        )}

        {state && (
          <Character
            name={state.character_name}
            level={state.friendship.level}
            onClick={() => dialogue ? handleClose() : handleTap()}
            loading={loading}
          />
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

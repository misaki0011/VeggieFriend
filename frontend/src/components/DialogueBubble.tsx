"use client";

import { useState } from "react";
import type { ChatResponse } from "@/lib/api";

interface Props {
  dialogue: ChatResponse;
  onChoice: (choice: string) => void;
  onClose: () => void;
}

export default function DialogueBubble({ dialogue, onChoice, onClose }: Props) {
  const [selected, setSelected] = useState<string | null>(null);

  const { character_says, choices, is_quiz, correct_answer } = dialogue;

  function handleChoice(choice: string) {
    if (selected) return;
    setSelected(choice);

    if (!is_quiz) {
      setTimeout(() => onChoice(choice), 400);
    }
    // For quiz, child sees feedback then conversation ends naturally
    if (is_quiz) {
      setTimeout(() => onClose(), 1800);
    }
  }

  function choiceStyle(choice: string): string {
    const base =
      "w-full py-3 px-4 rounded-2xl text-sm font-medium transition-all duration-200 border-2 text-left";
    if (!selected) {
      return `${base} bg-white border-amber-200 text-amber-900 hover:bg-amber-50 hover:border-amber-400 active:scale-95`;
    }
    if (choice === selected) {
      if (!is_quiz) return `${base} bg-amber-100 border-amber-400 text-amber-900`;
      const correct = choice === correct_answer;
      return correct
        ? `${base} bg-green-100 border-green-400 text-green-800`
        : `${base} bg-red-100 border-red-400 text-red-800`;
    }
    if (is_quiz && choice === correct_answer && selected !== correct_answer) {
      return `${base} bg-green-50 border-green-300 text-green-700`;
    }
    return `${base} bg-gray-50 border-gray-200 text-gray-400`;
  }

  function choiceLabel(choice: string): string {
    if (!selected || !is_quiz) return choice;
    if (choice === correct_answer) return `✅ ${choice}`;
    if (choice === selected) return `❌ ${choice}`;
    return choice;
  }

  return (
    <div className="w-full max-w-xs flex flex-col gap-3 animate-fade-in">
      {/* Speech bubble */}
      <div className="relative bg-white rounded-3xl shadow-lg px-5 py-4 border border-amber-100">
        <p className="text-sm sm:text-base text-amber-900 font-medium leading-relaxed">
          {character_says}
        </p>
        {/* Bubble tail pointing down */}
        <div className="absolute -bottom-3 left-1/2 -translate-x-1/2 w-0 h-0 border-l-8 border-r-8 border-t-12 border-l-transparent border-r-transparent border-t-white" />
      </div>

      {/* Choice cards */}
      {choices.length > 0 && (
        <div className="flex flex-col gap-2 mt-2">
          {choices.map((c) => (
            <button key={c} onClick={() => handleChoice(c)} className={choiceStyle(c)}>
              {choiceLabel(c)}
            </button>
          ))}
        </div>
      )}

      {/* End of conversation: close button */}
      {choices.length === 0 && (
        <button
          onClick={onClose}
          className="text-xs text-amber-500 underline text-center mt-1"
        >
          Close
        </button>
      )}
    </div>
  );
}

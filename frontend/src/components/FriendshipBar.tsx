"use client";

import type { FriendshipInfo } from "@/lib/api";

interface Props {
  friendship: FriendshipInfo;
  characterName: string;
}

const MAX_XP = 190;

export default function FriendshipBar({ friendship, characterName }: Props) {
  const { level, name, total_xp, xp_to_next, exposure_task } = friendship;
  const isMaxLevel = level >= 7;

  const barMax = isMaxLevel ? MAX_XP : total_xp + xp_to_next;
  const fillPct = Math.min(100, Math.round((total_xp / barMax) * 100));

  return (
    <div className="w-full bg-white/80 backdrop-blur border-t border-amber-200 px-4 py-4 flex flex-col gap-2">
      <p className="text-lg font-bold text-amber-800 text-center">
        Today&apos;s challenge: <span className="text-green-700">{exposure_task}</span>
      </p>
      <div className="flex justify-between items-center text-sm font-medium text-amber-800">
        <span>
          {characterName} &amp; you:{" "}
          <span className="font-bold">{name}</span>
        </span>
        <span className="text-xs text-amber-600">
          {isMaxLevel ? "MAX!" : `+${xp_to_next} XP to next`}
        </span>
      </div>
      <div className="w-full bg-amber-100 rounded-full h-5 overflow-hidden">
        <div
          className="h-5 rounded-full bg-gradient-to-r from-amber-400 to-green-400 transition-all duration-500"
          style={{ width: `${fillPct}%` }}
        />
      </div>
    </div>
  );
}

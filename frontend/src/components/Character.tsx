"use client";

import Image from "next/image";

interface Props {
  name: string;
  level: number;
  onClick: () => void;
  loading: boolean;
}

function getAssets(level: number) {
  if (level <= 1) return { src: "maitake_00.png", anim: "animate-float-slow" };
  if (level <= 3) return { src: "maitake_01.png", anim: "animate-float-medium" };
  return { src: "maitake_02.png", anim: "animate-float-fast" };
}

export default function Character({ name, level, onClick, loading }: Props) {
  const { src, anim } = getAssets(level);

  return (
    <button
      onClick={onClick}
      disabled={loading}
      aria-label={`Tap to talk to ${name}`}
      className="relative flex flex-col items-center gap-2 group focus:outline-none"
    >
      <div
        className={`
          relative w-48 h-48 sm:w-56 sm:h-56 transition-transform duration-200
          ${loading ? "opacity-70" : "group-hover:scale-105 group-active:scale-95"}
          ${anim}
        `}
      >
        <Image
          src={`/${src}`}
          alt={name}
          fill
          className="object-contain object-top drop-shadow-xl"
          priority
        />
        {loading && (
          <div className="absolute inset-0 flex items-center justify-center">
            <div className="w-10 h-10 border-4 border-amber-400 border-t-transparent rounded-full animate-spin" />
          </div>
        )}
        {level === 0 && (
          <div className="absolute bottom-0 left-0 right-0 z-10 pointer-events-none">
            {/* Box opening lip */}
            <div className="mx-1 h-3 bg-amber-500 border-2 border-amber-700 rounded-t-sm" />
            {/* Box body */}
            <div className="h-20 sm:h-24 bg-amber-700 border-x-2 border-b-2 border-amber-900 relative rounded-b-sm">
              {/* Center seam */}
              <div className="absolute inset-y-0 left-1/2 w-px bg-amber-900/50" />
              {/* Tape strip */}
              <div className="absolute top-3 left-3 right-3 h-1 bg-amber-300/40 rounded-full" />
            </div>
          </div>
        )}
      </div>
      {!loading && (
        <span className="text-xs text-amber-700 font-medium opacity-0 group-hover:opacity-100 transition-opacity">
          Tap to chat!
        </span>
      )}
    </button>
  );
}

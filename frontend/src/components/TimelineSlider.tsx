import React, { useEffect, useState } from "react";
import { Play, Pause, SkipBack, SkipForward, Clock } from "lucide-react";

interface TimelineSliderProps {
  activeYear: number;
  onYearChange: (year: number) => void;
  maxYear?: number;
}

export const TimelineSlider: React.FC<TimelineSliderProps> = ({
  activeYear,
  onYearChange,
  maxYear = 10,
}) => {
  const [isPlaying, setIsPlaying] = useState<boolean>(false);

  useEffect(() => {
    let timer: any = null;
    if (isPlaying) {
      timer = setInterval(() => {
        onYearChange(activeYear >= maxYear ? 0 : activeYear + 1);
      }, 1200);
    }
    return () => {
      if (timer) clearInterval(timer);
    };
  }, [isPlaying, activeYear, maxYear, onYearChange]);

  return (
    <div className="flex flex-col gap-2 rounded-2xl border border-slate-800 bg-slate-900/90 p-4 shadow-xl backdrop-blur-md">
      <div className="flex items-center justify-between text-xs">
        <div className="flex items-center gap-2">
          <Clock className="h-4 w-4 text-indigo-400" />
          <span className="font-semibold text-slate-200">Simulation Horizon Scrub:</span>
          <span className="rounded-md bg-indigo-600/20 px-2 py-0.5 font-mono font-bold text-indigo-300 border border-indigo-500/30">
            Year {activeYear} of {maxYear}
          </span>
        </div>

        {/* Playback Controls */}
        <div className="flex items-center gap-1.5">
          <button
            onClick={() => onYearChange(Math.max(0, activeYear - 1))}
            disabled={activeYear <= 0}
            className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-800 hover:text-slate-200 disabled:opacity-40"
            title="Step back 1 year"
          >
            <SkipBack className="h-4 w-4" />
          </button>

          <button
            onClick={() => setIsPlaying(!isPlaying)}
            className="flex items-center gap-1.5 rounded-lg bg-indigo-600 px-3 py-1 font-semibold text-white hover:bg-indigo-500 transition shadow"
          >
            {isPlaying ? (
              <>
                <Pause className="h-3.5 w-3.5 fill-white" />
                <span>Pause</span>
              </>
            ) : (
              <>
                <Play className="h-3.5 w-3.5 fill-white" />
                <span>Play 10-Yr Run</span>
              </>
            )}
          </button>

          <button
            onClick={() => onYearChange(Math.min(maxYear, activeYear + 1))}
            disabled={activeYear >= maxYear}
            className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-800 hover:text-slate-200 disabled:opacity-40"
            title="Step forward 1 year"
          >
            <SkipForward className="h-4 w-4" />
          </button>
        </div>
      </div>

      {/* Slider Bar */}
      <div className="flex items-center gap-3">
        <span className="font-mono text-xs text-slate-400">Y0</span>
        <input
          type="range"
          min={0}
          max={maxYear}
          step={1}
          value={activeYear}
          onChange={(e) => onYearChange(parseInt(e.target.value))}
          className="w-full accent-indigo-500 h-2 bg-slate-800 rounded-lg cursor-pointer"
        />
        <span className="font-mono text-xs text-slate-400">Y10</span>
      </div>

      {/* Years Tick Marks */}
      <div className="flex justify-between px-6 text-[10px] font-mono text-slate-400">
        {[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map((yr) => (
          <span
            key={yr}
            onClick={() => onYearChange(yr)}
            className={`cursor-pointer transition ${
              yr === activeYear ? "font-bold text-indigo-400 scale-125" : "hover:text-slate-200"
            }`}
          >
            {yr}
          </span>
        ))}
      </div>
    </div>
  );
};

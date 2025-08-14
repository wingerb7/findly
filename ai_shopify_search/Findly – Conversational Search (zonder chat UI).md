import React, { useEffect, useMemo, useState } from "react";
import { X, Sparkles, RotateCcw, Filter, Trash2 } from "lucide-react";

/**
 * FindlySearchSketch
 *
 * Goal: show how conversational refinements can live INSIDE the searchbar flow
 * (no chatbot UI), with a hidden base query (Query1) that can be cleared.
 *
 * Situations
 * 1) plain query: "goedkope tafel"
 * 2) same base Query1 + user appends: "120 cm hoog 40 cm breed"
 *
 * UX notes
 * - Query1 is kept as a hidden token/pill (removable)
 * - Refinements appear as inline chips under the bar
 * - A subtle hint shows that results are refined by Query1
 * - "Reset" clears Query1 and refinements in one go
 */

export default function FindlySearchSketch() {
  // DEMO: two presets to flip between Situation 1 & 2
  const [mode, setMode] = useState<"s1" | "s2">("s1");

  // Base query captured by the system after first submit
  const [baseQuery, setBaseQuery] = useState<string>("goedkope tafel"); // Query1
  const [input, setInput] = useState<string>("goedkope tafel");

  // Derived refinements parsed from subsequent input (no chat window!)
  const [refinements, setRefinements] = useState<string[]>([]);

  // Simulate parsing dimensional hints from input
  const parsedChips = useMemo(() => {
    const chips: string[] = [];
    const s = input.toLowerCase();
    const dim = s.match(/(\d+\s*cm)/g);
    if (dim) chips.push(...dim.map((d) => d.replace(/\s+/g, "")));
    if (s.includes("hoog")) chips.push("hoogte");
    if (s.includes("breed")) chips.push("breedte");
    if (s.includes("goedkoop") || s.includes("budget")) chips.push("budget");
    return Array.from(new Set(chips));
  }, [input]);

  useEffect(() => {
    if (mode === "s1") {
      setBaseQuery("goedkope tafel");
      setInput("goedkope tafel");
      setRefinements([]);
    } else {
      setBaseQuery("goedkope tafel");
      setInput("120 cm hoog 40 cm breed");
      setRefinements(["120cm", "40cm", "hoogte", "breedte"]);
    }
  }, [mode]);

  const removeChip = (chip: string) => {
    setRefinements((r) => r.filter((c) => c !== chip));
  };

  const clearBase = () => {
    setBaseQuery("");
    setRefinements([]);
    setInput("");
  };

  const onSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    // In production: call /api/products/search
    // body = { query: baseQuery || input, refinements }
    // If baseQuery exists and user typed more, treat input as refinement-only.
    alert(
      JSON.stringify(
        {
          search_query: baseQuery || input,
          refinement_text: baseQuery ? input : undefined,
          refinements,
        },
        null,
        2
      )
    );
  };

  return (
    <div className="min-h-screen w-full bg-slate-50 p-8 flex flex-col items-center gap-6">
      <div className="max-w-4xl w-full flex items-center justify-between">
        <h1 className="text-2xl font-semibold">Findly – Conversational Search (zonder chat UI)</h1>
        <div className="flex gap-2">
          <button
            onClick={() => setMode("s1")}
            className={`px-3 py-1 rounded-full text-sm border ${mode === "s1" ? "bg-slate-900 text-white" : "bg-white"}`}
          >
            Situatie 1
          </button>
          <button
            onClick={() => setMode("s2")}
            className={`px-3 py-1 rounded-full text-sm border ${mode === "s2" ? "bg-slate-900 text-white" : "bg-white"}`}
          >
            Situatie 2
          </button>
        </div>
      </div>

      <form onSubmit={onSubmit} className="max-w-4xl w-full">
        {/* Searchbar */}
        <div className="relative bg-white rounded-2xl shadow-sm border p-3 flex flex-col gap-2">
          {/* Hidden base query banner (only when exists) */}
          {baseQuery && (
            <div className="flex items-center justify-between text-xs bg-slate-100 rounded-xl px-3 py-2">
              <div className="flex items-center gap-2">
                <Sparkles className="w-4 h-4" />
                <span className="text-slate-700">
                  Doorzoeken op basis van <span className="font-medium">“{baseQuery}”</span>
                </span>
              </div>
              <div className="flex items-center gap-2">
                <button type="button" onClick={clearBase} className="inline-flex items-center gap-1 text-slate-700 hover:text-slate-900">
                  <Trash2 className="w-4 h-4" /> Reset (nieuw begin)
                </button>
              </div>
            </div>
          )}

          <div className="flex items-center gap-2">
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder={baseQuery ? "Voeg details toe (bijv. 120cm hoog)" : "Zoek naar producten"}
              className="flex-1 outline-none text-base px-3 py-2 rounded-xl bg-slate-50 focus:bg-white"
            />
            <button
              type="submit"
              className="px-4 py-2 rounded-xl bg-slate-900 text-white hover:bg-slate-800"
            >
              Zoeken
            </button>
          </div>

          {/* Inline refinement chips (no chat) */}
          {(refinements.length > 0 || parsedChips.length > 0) && (
            <div className="flex flex-wrap items-center gap-2 pt-1">
              {[...new Set([...refinements, ...parsedChips])].map((chip) => (
                <span key={chip} className="inline-flex items-center gap-2 bg-slate-100 rounded-full px-3 py-1 text-xs">
                  <Filter className="w-3 h-3" /> {chip}
                  <button type="button" onClick={() => removeChip(chip)} className="hover:text-red-600">
                    <X className="w-3 h-3" />
                  </button>
                </span>
              ))}
              {refinements.length > 0 && (
                <button
                  type="button"
                  onClick={() => setRefinements([])}
                  className="text-xs text-slate-600 underline ml-1"
                >
                  verwijder alle
                </button>
              )}
            </div>
          )}
        </div>

        {/* Explanation block */}
        <div className="mt-3 text-sm text-slate-600">
          <p className="mb-1">
            <span className="font-medium">Situatie 1:</span> zoekbalk toont enkel <code>"goedkope tafel"</code> (basis). Submit → Query1 wordt opgeslagen
            als verborgen basis, en volgende invoer wordt als verfijning behandeld.
          </p>
          <p className="mb-1">
            <span className="font-medium">Situatie 2:</span> Query1 = <code>"goedkope tafel"</code>, invoer = <code>"120 cm hoog 40 cm breed"</code>. We tonen chips (120cm, 40cm, hoogte, breedte) onder de 
            zoekbalk en zoeken zonder chatvenster. "Reset" verwijdert Query1 en chips.
          </p>
          <p>
            Submit stuurt JSON zoals:
          </p>
          <pre className="bg-slate-900 text-slate-100 p-3 rounded-xl text-xs overflow-auto">{JSON.stringify({
            search_query: baseQuery || input,
            refinement_text: baseQuery ? input : undefined,
            refinements,
          }, null, 2)}</pre>
        </div>
      </form>
    </div>
  );
}

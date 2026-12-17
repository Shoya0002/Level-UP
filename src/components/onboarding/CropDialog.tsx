"use client";

import { useEffect, useRef, useState } from "react";
import { X } from "lucide-react";
import { FieldError } from "./bits";

export type CropShape = "circle" | "square";

const VIEW = 280; // px, the crop viewport
const INSET = 22; // px, ring inset (the actual crop area is VIEW - 2*INSET)
const OUT = 256; // px, output size

/** Crop a photo the player picked: zoom 100-300%, circle or square. Everything stays in the browser. */
export function CropDialog({ src, initialShape, onCancel, onUse }: { src: string; initialShape: CropShape; onCancel: () => void; onUse: (dataUrl: string, shape: CropShape) => void }) {
  const [zoom, setZoom] = useState(140);
  const [shape, setShape] = useState<CropShape>(initialShape);
  const [error, setError] = useState("");
  const img = useRef<HTMLImageElement>(null);
  const box = useRef<HTMLDivElement>(null);

  useEffect(() => {
    box.current?.focus();
    const onKey = (e: KeyboardEvent) => { if (e.key === "Escape") onCancel(); };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onCancel]);

  const use = () => {
    const im = img.current;
    if (!im || !im.naturalWidth) { setError("Could not read this image."); return; }
    const cover = Math.max(VIEW / im.naturalWidth, VIEW / im.naturalHeight);
    const side = (VIEW - INSET * 2) / (cover * (zoom / 100)); // source pixels inside the ring
    const sx = im.naturalWidth / 2 - side / 2;
    const sy = im.naturalHeight / 2 - side / 2;
    const cv = document.createElement("canvas");
    cv.width = cv.height = OUT;
    const g = cv.getContext("2d");
    if (!g) { setError("Could not read this image."); return; }
    if (shape === "circle") { g.beginPath(); g.arc(OUT / 2, OUT / 2, OUT / 2, 0, Math.PI * 2); g.clip(); }
    g.drawImage(im, sx, sy, side, side, 0, 0, OUT, OUT);
    onUse(cv.toDataURL("image/png"), shape);
  };

  return (
    <div className="crop-back">
      <div className="crop" role="dialog" aria-modal="true" aria-label="Crop your photo" ref={box} tabIndex={-1}>
        <div className="crop__top">
          <span>CROP YOUR PHOTO</span>
          <button type="button" className="dm-x" aria-label="Close" onClick={onCancel}><X size={18} aria-hidden /></button>
        </div>
        <div className="crop__view">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img ref={img} src={src} alt="Your photo, being cropped" style={{ transform: `scale(${zoom / 100})` }} draggable={false} onError={() => setError("Could not read this image.")} />
          {shape === "circle" ? (
            <>
              <div className="crop__mask" />
              <div className="crop__ring crop__ring--round" />
            </>
          ) : (
            <div className="crop__ring crop__ring--square" />
          )}
        </div>
        {error && <FieldError>{error}</FieldError>}
        <div className="lu-field">
          <label className="lu-label" htmlFor="zm">Zoom</label>
          <input id="zm" className="lu-range" type="range" min={100} max={300} step={10} value={zoom} style={{ ["--pct" as string]: `${((zoom - 100) / 200) * 100}%`, width: "100%" }} onChange={(e) => setZoom(parseInt(e.target.value, 10))} />
        </div>
        <div className="lu-field">
          <span className="lu-label" id="shp">Shape</span>
          <div className="lu-seg" role="radiogroup" aria-labelledby="shp" style={{ display: "flex", width: "100%" }}>
            {(["circle", "square"] as const).map((s) => (
              <button key={s} type="button" role="radio" aria-checked={shape === s} style={{ flex: 1 }} onClick={() => setShape(s)}>{s === "circle" ? "Circle" : "Square"}</button>
            ))}
          </div>
        </div>
        <div className="crop__row">
          <button type="button" className="lu-btn lu-btn--secondary" onClick={onCancel}>Cancel</button>
          <button type="button" className="lu-btn" onClick={use} disabled={!!error}>Use photo</button>
        </div>
      </div>
    </div>
  );
}

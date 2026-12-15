"use client";

import { useState } from "react";
import { MapPin, ScanEye, SunMoon, View } from "lucide-react";
import { Scene } from "./scene";

const examples = [
  {
    key: "reference",
    label: "Reference",
    title: "No supported object detected",
    detail: "Review required. Check the whole ramp for other obstructions.",
    Icon: View,
  },
  {
    key: "chair",
    label: "Chair",
    title: "Potential obstruction candidate",
    detail: "Review required. Check whether the chair blocks the ramp.",
    Icon: ScanEye,
  },
  {
    key: "dark",
    label: "Low light",
    title: "Insufficient evidence",
    detail: "Capture again. Improve the lighting and match the reference view.",
    Icon: SunMoon,
  },
] as const;

export function Walkthrough() {
  const [example, choose] = useState<typeof examples[number]>(examples[1]);
  return (
    <figure id="walkthrough" className="demo">
      <figcaption>
        <span><MapPin size={18} aria-hidden="true"/> Library ramp</span>
        <span className="micro">Synthetic demo</span>
      </figcaption>
      <Scene state={example.key}/>
      <div className="controls" role="group" aria-label="Choose an illustrated visit">
        {examples.map(item => (
          <button key={item.key} aria-pressed={item.key === example.key} onClick={() => choose(item)}>
            <item.Icon size={18} aria-hidden="true"/> {item.label}
          </button>
        ))}
      </div>
      <div className={"result " + example.key} role="status" aria-atomic="true">
        <strong>{example.title}</strong>
        <p>{example.detail}</p>
      </div>
    </figure>
  );
}

import React, { useRef, type CSSProperties, type ReactNode } from "react";
import "./spotlight-card.css";

type GlowColor = "blue" | "purple" | "green" | "red" | "orange";

interface GlowCardProps {
  children: ReactNode;
  className?: string;
  glowColor?: GlowColor;
  width?: string | number;
  height?: string | number;
  customSize?: boolean;
}

const hues: Record<GlowColor, number> = {
  blue: 215,
  purple: 278,
  green: 135,
  red: 5,
  orange: 32,
};

export function GlowCard({
  children,
  className = "",
  glowColor = "blue",
  width,
  height,
  customSize = false,
}: GlowCardProps) {
  const cardRef = useRef<HTMLDivElement>(null);

  const style: CSSProperties & Record<"--glow-hue" | "--pointer-x" | "--pointer-y", string> = {
    "--glow-hue": String(hues[glowColor]),
    "--pointer-x": "50%",
    "--pointer-y": "50%",
    ...(width !== undefined ? { width: typeof width === "number" ? `${width}px` : width } : {}),
    ...(height !== undefined ? { height: typeof height === "number" ? `${height}px` : height } : {}),
  };

  const handlePointerMove = (event: React.PointerEvent<HTMLDivElement>) => {
    const rect = event.currentTarget.getBoundingClientRect();
    event.currentTarget.style.setProperty("--pointer-x", `${event.clientX - rect.left}px`);
    event.currentTarget.style.setProperty("--pointer-y", `${event.clientY - rect.top}px`);
  };

  return (
    <div
      ref={cardRef}
      className={`spotlight-card ${customSize ? "spotlight-card-custom" : ""} ${className}`}
      style={style}
      onPointerMove={handlePointerMove}
    >
      {children}
    </div>
  );
}

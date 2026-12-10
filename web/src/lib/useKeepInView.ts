"use client";

import { useLayoutEffect, useRef } from "react";

const GAP = 8;

/** The area a popover can show in: the window, narrowed by every ancestor that clips its overflow (a card
 *  with overflow hidden would otherwise cut it off). */
function visibleArea(el: HTMLElement): { left: number; right: number } {
  let left = 0;
  let right = document.documentElement.clientWidth;
  for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) {
    const ox = getComputedStyle(p).overflowX;
    if (ox === "visible") continue;
    const r = p.getBoundingClientRect();
    left = Math.max(left, r.left);
    right = Math.min(right, r.right);
  }
  return { left, right };
}

/**
 * Keeps a dropdown or popover inside the window and inside any card that clips it. Attach the returned ref
 * to the popover; while `open`, it is narrowed if it is wider than the space it has, and nudged sideways
 * (by its left offset, so transforms and animations are untouched) when it would run off either edge.
 * Re-checked when the window resizes.
 */
export function useKeepInView<T extends HTMLElement>(open: boolean) {
  const ref = useRef<T>(null);
  useLayoutEffect(() => {
    const el = ref.current;
    if (!open || !el) return;
    const fit = () => {
      el.style.left = el.style.right = el.style.maxWidth = "";
      const area = visibleArea(el);
      const room = area.right - area.left - 2 * GAP;
      let r = el.getBoundingClientRect();
      if (room > 0 && r.width > room) {
        el.style.maxWidth = `${Math.floor(room)}px`;
        r = el.getBoundingClientRect();
      }
      let dx = 0;
      if (r.right > area.right - GAP) dx = area.right - GAP - r.right;
      if (r.left + dx < area.left + GAP) dx = area.left + GAP - r.left;
      if (!dx) return;
      // The computed left is the used offset in pixels, whichever edge the box is pinned by.
      const left = parseFloat(getComputedStyle(el).left) || 0;
      el.style.right = "auto";
      el.style.left = `${Math.round(left + dx)}px`;
    };
    fit();
    window.addEventListener("resize", fit);
    return () => window.removeEventListener("resize", fit);
  }, [open]);
  return ref;
}

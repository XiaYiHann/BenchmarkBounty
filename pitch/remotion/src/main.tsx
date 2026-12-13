import React from "react";
import { createRoot } from "react-dom/client";
import { InteractiveDeck, PrintDeck } from "./App";

const params = new URLSearchParams(window.location.search);
const isPrintMode = params.has("print");

if (isPrintMode) {
  document.documentElement.classList.add("is-print");
}

const rootEl = document.getElementById("root");
if (!rootEl) {
  throw new Error("Missing #root container");
}

createRoot(rootEl).render(
  <React.StrictMode>
    {isPrintMode ? <PrintDeck /> : <InteractiveDeck />}
  </React.StrictMode>
);

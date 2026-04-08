import { FormEvent, useEffect, useState } from "react";

import { api } from "../api/client";

export function SettingsPage() {
  const [ollamaBaseUrl, setOllamaBaseUrl] = useState("");
  const [ollamaModel, setOllamaModel] = useState("");

  useEffect(() => {
    api.getSettings().then((settings) => {
      setOllamaBaseUrl(settings.ollama_base_url);
      setOllamaModel(settings.ollama_model);
    }).catch(console.error);
  }, []);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    await api.updateSettings({ ollama_base_url: ollamaBaseUrl, ollama_model: ollamaModel });
  }

  return (
    <form onSubmit={handleSubmit} className="max-w-3xl rounded-panel border border-white/70 bg-white/85 p-6 shadow-panel">
      <p className="text-xs uppercase tracking-[0.3em] text-pine/70">Settings</p>
      <h2 className="mt-3 text-2xl font-semibold">Local runtime configuration</h2>
      <label className="mt-6 block text-sm font-medium text-slate">
        Ollama base URL
        <input
          className="mt-2 w-full rounded-2xl border border-slate/10 bg-mist px-4 py-3 outline-none"
          value={ollamaBaseUrl}
          onChange={(event) => setOllamaBaseUrl(event.target.value)}
        />
      </label>
      <label className="mt-5 block text-sm font-medium text-slate">
        Ollama model
        <input
          className="mt-2 w-full rounded-2xl border border-slate/10 bg-mist px-4 py-3 outline-none"
          value={ollamaModel}
          onChange={(event) => setOllamaModel(event.target.value)}
        />
      </label>
      <button className="mt-6 rounded-full bg-ink px-5 py-3 text-sm font-semibold text-white">Save settings</button>
    </form>
  );
}

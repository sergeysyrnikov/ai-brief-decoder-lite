import { useState } from "react";

import { decodeBrief } from "../../api/client";
import type { BriefDecodeResult } from "../../types/brief";
import { BriefForm } from "../../components/BriefForm";
import { ErrorView } from "../../components/ErrorView";
import { LoadingSpinner } from "../../components/LoadingSpinner";
import { ResultView } from "../../components/ResultView";

const SAMPLE_BRIEF =
  "We need a landing page for a B2B SaaS analytics product. The page should explain the product, include pricing teaser, capture emails, and be ready in 2 weeks. Budget is limited. We also need copy suggestions and basic SEO.";

export function App() {
  const [text, setText] = useState(SAMPLE_BRIEF);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<BriefDecodeResult | null>(null);

  const handleDecode = async () => {
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const response = await decodeBrief(text);
      if (!response.result) {
        throw new Error(response.error?.message ?? "Decode completed without a result");
      }
      setResult(response.result);
    } catch (decodeError) {
      const message = decodeError instanceof Error ? decodeError.message : "Unknown decode error";
      setError(message);
    } finally {
      setLoading(false);
    }
  };

  const handleCopy = async () => {
    if (!result) {
      return;
    }
    await navigator.clipboard.writeText(JSON.stringify(result, null, 2));
  };

  return (
    <main className="app">
      <header>
        <h1>AI Brief Decoder Lite</h1>
        <p>Paste a client brief and get a structured decode result.</p>
      </header>

      <BriefForm text={text} loading={loading} onTextChange={setText} onSubmit={handleDecode} />
      {loading ? <LoadingSpinner /> : null}
      {error ? <ErrorView message={error} /> : null}
      {result ? <ResultView result={result} onCopy={handleCopy} /> : null}
    </main>
  );
}

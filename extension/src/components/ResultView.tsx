import type { BriefDecodeResult } from "../types/brief";

interface ResultViewProps {
  result: BriefDecodeResult;
  onCopy: () => void;
}

export function ResultView({ result, onCopy }: ResultViewProps) {
  return (
    <section className="panel result">
      <div className="result-header">
        <h2>Decoded brief</h2>
        <button type="button" onClick={onCopy}>
          Copy result
        </button>
      </div>

      <h3>Summary</h3>
      <p>{result.summary}</p>

      <h3>Goals</h3>
      <ul>{result.goals.map((item) => <li key={item}>{item}</li>)}</ul>

      <h3>Deliverables</h3>
      <ul>{result.deliverables.map((item) => <li key={item}>{item}</li>)}</ul>

      <h3>Constraints</h3>
      <ul>{result.constraints.map((item) => <li key={item}>{item}</li>)}</ul>

      <h3>Risks</h3>
      <ul>
        {result.risks.map((risk) => (
          <li key={`${risk.risk}-${risk.severity}`}>
            <strong>{risk.severity}</strong>: {risk.risk} — {risk.reason}
          </li>
        ))}
      </ul>

      <h3>Clarifying questions</h3>
      <ul>{result.clarifying_questions.map((item) => <li key={item}>{item}</li>)}</ul>

      <h3>Recommended next action</h3>
      <p>{result.recommended_next_action}</p>
    </section>
  );
}

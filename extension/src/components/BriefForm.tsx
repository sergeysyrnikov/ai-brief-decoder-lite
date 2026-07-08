import type { FormEvent } from "react";

interface BriefFormProps {
  text: string;
  loading: boolean;
  onTextChange: (value: string) => void;
  onSubmit: () => void;
}

export function BriefForm({ text, loading, onTextChange, onSubmit }: BriefFormProps) {
  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    onSubmit();
  };

  return (
    <form className="panel" onSubmit={handleSubmit}>
      <label htmlFor="brief-text">Client brief</label>
      <textarea
        id="brief-text"
        value={text}
        onChange={(event) => onTextChange(event.target.value)}
        placeholder="Paste the client brief or task here"
        rows={10}
      />
      <button type="submit" disabled={loading || text.trim().length === 0}>
        {loading ? "Decoding..." : "Run decode"}
      </button>
    </form>
  );
}

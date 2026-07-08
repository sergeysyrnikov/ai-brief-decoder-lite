interface ErrorViewProps {
  message: string;
}

export function ErrorView({ message }: ErrorViewProps) {
  return (
    <section className="panel error">
      <h2>Error</h2>
      <p>{message}</p>
    </section>
  );
}

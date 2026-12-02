// tone: good | warn | bad | neutral | high | medium | low
export default function Badge({ tone = "neutral", title, children }) {
  return (
    <span className={`badge badge-${tone}`} title={title}>
      {children}
    </span>
  );
}

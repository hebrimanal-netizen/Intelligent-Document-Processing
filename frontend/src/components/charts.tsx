import { motion, useReducedMotion } from "framer-motion";

interface Slice {
  label: string;
  value: number;
  color: string;
}

export function DonutChart({ slices }: { slices: Slice[] }) {
  const reduce = useReducedMotion();
  const total = slices.reduce((sum, slice) => sum + slice.value, 0);
  const radius = 68;
  const circumference = 2 * Math.PI * radius;
  let offset = 0;

  if (!total) return <div className="empty">Aucune répartition disponible.</div>;

  return (
    <div className="row" style={{ alignItems: "center" }}>
      <svg className="chart" viewBox="0 0 180 180" style={{ maxWidth: 220 }}>
        <g transform="translate(90 90)">
          {slices.map((slice) => {
            const length = (slice.value / total) * circumference;
            const circle = (
              <motion.circle
                key={slice.label}
                r={radius}
                fill="none"
                stroke={slice.color}
                strokeWidth="18"
                strokeDasharray={`${length} ${circumference - length}`}
                strokeDashoffset={-offset}
                transform="rotate(-90)"
                initial={reduce ? false : { opacity: 0 }}
                animate={{ opacity: 1 }}
              />
            );
            offset += length;
            return circle;
          })}
          <text textAnchor="middle" dy="6" fontSize="22" fontWeight="800" fill="var(--chart-text)">
            {total}
          </text>
        </g>
      </svg>
      <div className="grid">
        {slices.map((slice) => (
          <div key={slice.label} className="row">
            <span style={{ width: 10, height: 10, borderRadius: 99, background: slice.color }} />
            <span>{slice.label}</span>
            <strong>{slice.value}</strong>
          </div>
        ))}
      </div>
    </div>
  );
}

export function BarChart({ items }: { items: Array<{ label: string; value: number }> }) {
  const max = Math.max(...items.map((item) => item.value), 1);
  if (!items.length) return <div className="empty">Aucune série disponible.</div>;
  return (
    <div className="grid">
      {items.map((item) => (
        <div key={item.label}>
          <div className="row">
            <span>{item.label}</span>
            <span className="spacer" />
            <strong>{item.value}</strong>
          </div>
          <div className="progress">
            <span style={{ width: `${(item.value / max) * 100}%` }} />
          </div>
        </div>
      ))}
    </div>
  );
}

export function LineChart({ points }: { points: Array<{ label: string; value: number }> }) {
  if (!points.length) return <div className="empty">Aucun point temporel fourni par le serveur.</div>;
  if (points.length === 1) {
    return (
      <div className="empty">
        Un seul point réel : {points[0].label} · {points[0].value}
      </div>
    );
  }
  const width = 520;
  const height = 180;
  const max = Math.max(...points.map((point) => point.value), 1);
  const coords = points.map((point, index) => {
    const x = (index / (points.length - 1)) * (width - 24) + 12;
    const y = height - 18 - (point.value / max) * (height - 36);
    return `${x},${y}`;
  });
  return (
    <svg className="chart" viewBox={`0 0 ${width} ${height}`}>
      <polyline fill="none" stroke="var(--chart-line)" strokeWidth="3" points={coords.join(" ")} />
      {points.map((point, index) => {
        const [x, y] = coords[index].split(",");
        return <circle key={point.label} cx={x} cy={y} r="4" fill="var(--chart-dot)" />;
      })}
    </svg>
  );
}

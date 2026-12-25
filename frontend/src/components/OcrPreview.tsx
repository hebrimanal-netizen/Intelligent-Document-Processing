import { useMemo, useState } from "react";
import type { OcrPage } from "../types/idp";

function polygonPoints(bbox: number[][] | undefined, width: number, height: number): string | null {
  if (!bbox?.length || width <= 0 || height <= 0) return null;
  return bbox
    .map((point) => {
      const x = Number(point[0]);
      const y = Number(point[1]);
      if (!Number.isFinite(x) || !Number.isFinite(y)) return null;
      return `${(x / width) * 100},${(y / height) * 100}`;
    })
    .filter((item): item is string => Boolean(item))
    .join(" ");
}

export function OcrPreview({
  src,
  alt,
  pages,
  isPdf,
}: {
  src: string;
  alt: string;
  pages?: OcrPage[];
  isPdf: boolean;
}) {
  const [pageIndex, setPageIndex] = useState(0);
  const page = pages?.[pageIndex];
  const width = page?.width || 0;
  const height = page?.height || 0;
  const boxes = useMemo(() => {
    if (!page?.lines?.length || !width || !height) return [];
    return page.lines
      .map((line, index) => ({
        key: `${index}-${line.text || ""}`,
        points: polygonPoints(line.bbox, width, height),
        text: line.text || "",
      }))
      .filter((item) => item.points);
  }, [page, width, height]);

  return (
    <div>
      {pages && pages.length > 1 ? (
        <div className="row" style={{ marginBottom: 10 }}>
          {pages.map((item, index) => (
            <button
              key={item.page_number ?? index}
              className={index === pageIndex ? "primary-btn" : "ghost-btn"}
              onClick={() => setPageIndex(index)}
            >
              Page {item.page_number ?? index + 1}
            </button>
          ))}
        </div>
      ) : null}
      <div className={`preview-box ${boxes.length ? "ocr-overlay-host" : ""}`}>
        {isPdf ? (
          <iframe title={alt} src={src} />
        ) : (
          <>
            <img src={src} alt={alt} />
            {boxes.length ? (
              <svg className="ocr-overlay" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
                {boxes.map((box) => (
                  <polygon key={box.key} points={box.points || ""}>
                    <title>{box.text}</title>
                  </polygon>
                ))}
              </svg>
            ) : null}
          </>
        )}
      </div>
      {boxes.length ? (
        <p className="muted" style={{ marginTop: 8 }}>
          {boxes.length} zone(s) de lecture reconnue(s).
        </p>
      ) : (
        <p className="muted" style={{ marginTop: 8 }}>
          Aucune zone de lecture n'est affichée pour ce document.
        </p>
      )}
    </div>
  );
}

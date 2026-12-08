import "@fontsource/montserrat/500.css";
import "@fontsource/montserrat/700.css";
import "@fontsource/montserrat/800.css";
import { AbsoluteFill } from "remotion";
import { z } from "zod";

// Stil «dunkelgrün & Gold» (4:5) wie der Beitrag «Sparen bringt nichts …»:
// Tannengrün, heller Diagonal-Keil unten links, Gold-Ecke oben rechts, weisse fette Schrift,
// goldene Unterzeile, Linien-Icons in Gold, unten @aufbruchsvision mit Goldlinie.
const SANS = "Montserrat, sans-serif";
const GRUEN = "#0f2a25";
const GRUEN_HELL = "#163a33";
const GOLD = "#d9aa45";
const WEISS = "#ffffff";
const TEXT = "rgba(255,255,255,0.86)";

const folie = z.object({
  art: z.enum(["titel", "inhalt", "schluss"]),
  zahl: z.string().optional(),
  titel: z.string(),
  gold: z.string().optional(), // goldene Zeile unter dem Titel
  zeilen: z.array(z.string()),
  tipp: z.string().optional(), // Kasten mit Goldrand
  icon: z.enum(["frage", "haus", "schwein", "prozent", "rechner", "waage", "herz"]),
  nummer: z.string(),
});
export const dunkelSchema = folie;
export type DunkelProps = z.infer<typeof folie>;

export const EIGENHEIM_DUNKEL: DunkelProps[] = [
  {
    art: "titel",
    titel: "„Ein Eigenheim kann ich mir nie leisten!“",
    gold: "🤔 Stimmt das wirklich?",
    zeilen: [],
    icon: "frage",
    nummer: "1/8",
  },
  {
    art: "inhalt",
    zahl: "1",
    titel: "Die 20 %-Regel",
    gold: "Dein Eigenkapital",
    zeilen: ["Mindestens 20 % vom Kaufpreis bringst du selbst mit.", "Davon mind. die Hälfte nicht aus der Pensionskasse."],
    tipp: "Jeder Franken Eigenkapital senkt deine Hypothek.",
    icon: "schwein",
    nummer: "2/8",
  },
  {
    art: "inhalt",
    zahl: "2",
    titel: "Max. ein Drittel",
    gold: "Die Tragbarkeit",
    zeilen: ["Wohnkosten höchstens ⅓ vom Bruttoeinkommen.", "Die Bank rechnet mit ca. 5 % Zins, nicht mit dem heutigen."],
    tipp: "Rechne es vorher selbst durch, dann gibt’s bei der Bank keine Überraschung.",
    icon: "rechner",
    nummer: "3/8",
  },
  {
    art: "inhalt",
    zahl: "3",
    titel: "Nebenkosten einplanen",
    gold: "Das vergessen viele",
    zeilen: ["Notar, Grundbuch, Steuern: rund 2 bis 5 % vom Kaufpreis.", "Dazu jedes Jahr ca. 1 % für den Unterhalt."],
    tipp: "Leg diese Kosten auf ein eigenes Konto.",
    icon: "haus",
    nummer: "4/8",
  },
  {
    art: "inhalt",
    zahl: "4",
    titel: "Säule 3a nutzen",
    gold: "Indirekt amortisieren",
    zeilen: ["Statt die Schuld direkt abzuzahlen, sparst du in die Säule 3a."],
    tipp: "Du sparst Steuern und baust gleichzeitig Vermögen auf.",
    icon: "schwein",
    nummer: "5/8",
  },
  {
    art: "inhalt",
    zahl: "5",
    titel: "Offerten vergleichen",
    gold: "Bank, Versicherung, Pensionskasse",
    zeilen: ["Hol mindestens drei Angebote ein."],
    tipp: "Schon 0,2 % weniger Zins sparen dir Tausende Franken.",
    icon: "prozent",
    nummer: "6/8",
  },
  {
    art: "inhalt",
    zahl: "6",
    titel: "Hypothek aufteilen",
    gold: "Setz nicht alles auf eine Karte",
    zeilen: ["Ein Mix aus Festhypothek und SARON verteilt dein Zinsrisiko."],
    tipp: "Unterschiedliche Laufzeiten = mehr Spielraum später.",
    icon: "waage",
    nummer: "7/8",
  },
  {
    art: "schluss",
    titel: "Welcher Tipp war neu für dich?",
    gold: "Schreib mir die Nummer in die Kommentare 🤍",
    zeilen: ["Speichere den Beitrag für später."],
    icon: "herz",
    nummer: "8/8",
  },
];

// Linien-Icons in Gold
const Icon: React.FC<{ art: DunkelProps["icon"]; groesse: number; farbe?: string; dicke?: number }> = ({ art, groesse, farbe = GOLD, dicke = 4 }) => {
  const s = { fill: "none", stroke: farbe, strokeWidth: dicke, strokeLinecap: "round" as const, strokeLinejoin: "round" as const };
  return (
    <svg width={groesse} height={groesse} viewBox="0 0 100 100">
      {art === "frage" && (
        <>
          <path d="M50 12 C74 12 90 26 90 44 C90 62 74 76 50 76 C45 76 41 75 37 74 L22 84 L26 69 C16 62 10 53 10 44 C10 26 26 12 50 12 Z" {...s} />
          <path d="M40 34 C40 26 46 22 51 22 C57 22 62 26 62 32 C62 40 51 41 51 50" {...s} />
          <circle cx="51" cy="60" r="2.5" fill={farbe} />
          <circle cx="14" cy="90" r="5" {...s} />
        </>
      )}
      {art === "haus" && (
        <>
          <path d="M14 48 L50 18 L86 48" {...s} />
          <path d="M24 42 V84 H76 V42" {...s} />
          <path d="M43 84 V62 H57 V84" {...s} />
          <path d="M68 30 V20 H76 V37" {...s} />
        </>
      )}
      {art === "schwein" && (
        <>
          <path d="M22 52 C22 36 36 28 52 28 C68 28 80 36 80 52 C80 62 74 68 68 72 V82 H58 V76 H44 V82 H34 V72 C28 68 22 62 22 52 Z" {...s} />
          <path d="M80 48 H88 V58 H80" {...s} />
          <path d="M44 28 C44 20 50 16 56 18" {...s} />
          <path d="M42 40 H58" {...s} />
          <circle cx="64" cy="46" r="2.5" fill={farbe} />
        </>
      )}
      {art === "prozent" && (
        <>
          <circle cx="32" cy="32" r="12" {...s} />
          <circle cx="68" cy="68" r="12" {...s} />
          <path d="M76 20 L24 80" {...s} />
        </>
      )}
      {art === "rechner" && (
        <>
          <rect x="22" y="12" width="56" height="76" rx="8" {...s} />
          <rect x="32" y="22" width="36" height="16" rx="3" {...s} />
          {[0, 1, 2].map((r) => [0, 1, 2].map((c) => <circle key={`${r}${c}`} cx={36 + c * 14} cy={52 + r * 12} r="2.5" fill={farbe} />))}
        </>
      )}
      {art === "waage" && (
        <>
          <path d="M50 16 V84 M34 84 H66 M18 30 H82" {...s} />
          <path d="M18 30 L8 56 H28 Z M82 30 L72 56 H92 Z" {...s} />
        </>
      )}
      {art === "herz" && <path d="M50 84 C20 64 10 48 10 34 C10 22 20 14 31 14 C40 14 46 19 50 26 C54 19 60 14 69 14 C80 14 90 22 90 34 C90 48 80 64 50 84 Z" {...s} />}
    </svg>
  );
};

const Hintergrund: React.FC = () => (
  <AbsoluteFill style={{ background: `linear-gradient(160deg, ${GRUEN} 0%, #0c231f 100%)`, overflow: "hidden" }}>
    {/* heller Keil unten links */}
    <div style={{ position: "absolute", left: 0, bottom: 0, width: 760, height: 620, background: GRUEN_HELL, clipPath: "polygon(0 0, 100% 100%, 0 100%)", opacity: 0.9 }} />
    {/* Gold-Ecke oben rechts mit feiner Linie */}
    <div style={{ position: "absolute", right: 0, top: 0, width: 230, height: 230, background: `linear-gradient(135deg, #e8bd5c, ${GOLD} 60%, #b8862e)`, clipPath: "polygon(0 0, 100% 0, 100% 100%)" }} />
    <svg style={{ position: "absolute", right: 0, top: 0 }} width={330} height={330}>
      <line x1={0} y1={0} x2={330} y2={330} stroke={GOLD} strokeWidth={3} opacity={0.8} />
    </svg>
  </AbsoluteFill>
);

const Fuss: React.FC<{ nummer: string }> = ({ nummer }) => (
  <div style={{ position: "absolute", left: 70, right: 70, bottom: 64, display: "flex", alignItems: "center", gap: 30, fontFamily: SANS, fontWeight: 500, fontSize: 30, color: GOLD }}>
    <span>@aufbruchsvision</span>
    <div style={{ flex: 1, height: 3, background: GOLD, opacity: 0.85 }} />
    <span style={{ fontWeight: 700 }}>{nummer}</span>
  </div>
);

export const DunkelKarussell: React.FC<DunkelProps> = ({ art, zahl, titel, gold, zeilen, tipp, icon, nummer }) => {
  if (art === "titel" || art === "schluss") {
    const titelFolie = art === "titel";
    return (
      <AbsoluteFill>
        <Hintergrund />
        <div style={{ position: "absolute", left: 70, right: 110, top: titelFolie ? 190 : 230 }}>
          <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: titelFolie ? 112 : 100, lineHeight: 1.06, letterSpacing: -2, color: WEISS }}>{titel}</div>
          {gold && <div style={{ marginTop: 44, fontFamily: SANS, fontWeight: 800, fontSize: titelFolie ? 60 : 50, lineHeight: 1.25, color: GOLD }}>{gold}</div>}
          {zeilen.map((z) => (
            <div key={z} style={{ marginTop: 28, fontFamily: SANS, fontWeight: 500, fontSize: 44, lineHeight: 1.35, color: TEXT }}>{z}</div>
          ))}
        </div>
        <div style={{ position: "absolute", right: 80, bottom: 150, opacity: 0.95 }}>
          <Icon art={icon} groesse={titelFolie ? 400 : 300} dicke={3.5} />
        </div>
        {titelFolie && (
          <div style={{ position: "absolute", left: 70, bottom: 170, display: "flex", gap: 24, opacity: 0.4 }}>
            <Icon art="schwein" groesse={190} farbe="#4f8a78" dicke={3} />
            <Icon art="haus" groesse={150} farbe="#4f8a78" dicke={3} />
          </div>
        )}
        <Fuss nummer={nummer} />
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill>
      <Hintergrund />
      <div style={{ position: "absolute", left: 70, right: 70, top: 110, bottom: 150, display: "flex", flexDirection: "column", justifyContent: "center" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 30 }}>
          <div style={{ width: 120, height: 120, borderRadius: "50%", border: `4px solid ${GOLD}`, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: SANS, fontWeight: 800, fontSize: 64, color: GOLD }}>{zahl}</div>
          <Icon art={icon} groesse={110} />
        </div>
        <div style={{ marginTop: 50, fontFamily: SANS, fontWeight: 800, fontSize: 92, lineHeight: 1.06, letterSpacing: -1.5, color: WEISS, maxWidth: 900 }}>{titel}</div>
        {gold && <div style={{ marginTop: 26, fontFamily: SANS, fontWeight: 800, fontSize: 46, lineHeight: 1.25, color: GOLD }}>{gold}</div>}
        <div style={{ marginTop: 40, display: "flex", flexDirection: "column", gap: 20 }}>
          {zeilen.map((z) => (
            <div key={z} style={{ fontFamily: SANS, fontWeight: 500, fontSize: 44, lineHeight: 1.35, color: TEXT }}>{z}</div>
          ))}
        </div>
        {tipp && (
          <div style={{ marginTop: 50, display: "flex", gap: 22, alignItems: "flex-start", border: `3px solid ${GOLD}`, borderRadius: 26, padding: "32px 38px", background: "rgba(217,170,69,0.08)", fontFamily: SANS, fontWeight: 700, fontSize: 40, lineHeight: 1.35, color: WEISS }}>
            <span>💡</span>
            <span>{tipp}</span>
          </div>
        )}
      </div>
      <Fuss nummer={nummer} />
    </AbsoluteFill>
  );
};

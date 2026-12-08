import "@fontsource/montserrat/500.css";
import "@fontsource/montserrat/800.css";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { z } from "zod";

const SANS = "Montserrat, sans-serif";
const BRAUN = "#4a3424";
const SCHATTEN = "0 2px 6px rgba(40,25,15,0.5), 0 4px 28px rgba(40,25,15,0.7)";

// Vorstellungs-Karussell zum Anpinnen (4:5), im Look der Gedanken-Reels.
// balken: Satz im weissen Balken unten, der zum Weiterwischen einlädt.
const folie = z.object({
  foto: z.boolean(),
  titel: z.string(),
  zeilen: z.array(z.string()),
  balken: z.string().optional(),
});
export const vorstellungSchema = folie;
export type VorstellungProps = z.infer<typeof folie>;

export const VORSTELLUNG: VorstellungProps[] = [
  {
    foto: true,
    titel: "Hi, ich bin Yvonne.",
    zeilen: ["Vor 1 Monat habe ich beschlossen, mit Instagram zu starten.", "Mein grosser Traum: eine Weltreise. 🌍"],
    balken: "Das hätte ich aber nicht erwartet 😊👉",
  },
  {
    foto: false,
    titel: "… wie viel Freude mir das macht! 🤍",
    zeilen: ["Ich nehme dich mit auf meinem Weg."],
    balken: "Weiter 👉",
  },
  {
    foto: false,
    titel: "Das erwartet dich hier:",
    zeilen: ["🤍 Ehrliche Gedanken für alle, die mehr wollen als nur funktionieren", "🌿 Mein Weg zum 2. Einkommen – Schritt für Schritt", "💡 Einfache KI-Tipps, die Zeit sparen"],
    balken: "Weiter 👉",
  },
  {
    foto: false,
    titel: "Lust, mitzukommen?",
    zeilen: ["Folge mir und sag Hallo in den Kommentaren.", "Ich freue mich auf dich!"],
    balken: "Folgen ➕ @aufbruchsvision",
  },
];

// Story-Bilder (9:16) im gleichen Look: Hinweis aufs Gratis-PDF, darunter Platz für den Link-Sticker
export const PDF_STORIES: VorstellungProps[] = [
  {
    foto: true,
    titel: "Gratis-Guide 🤍",
    zeilen: ["Strategischer Einstieg ins digitale Einkommen", "Für alle, die neben dem Job starten wollen."],
    balken: "Werbung · Link 👇",
  },
  {
    foto: false,
    titel: "Wo fange ich an?",
    zeilen: ["Das habe ich mich lange gefragt.", "Dieser Gratis-Guide zeigt dir einen klaren ersten Schritt."],
    balken: "Werbung · Link 👇",
  },
];

// Karussell (4:5) „Finanz-Tipps fürs Eigenheim“ (Schweiz), gleicher Look wie die Vorstellung
export const EIGENHEIM: VorstellungProps[] = [
  {
    foto: true,
    titel: "Traum vom Eigenheim?",
    zeilen: ["🏡 6 Finanz-Tipps, die ich gerne früher gekannt hätte."],
    balken: "Speichern & wischen 👉",
  },
  {
    foto: false,
    titel: "1. Die 20\u00a0%-Regel",
    zeilen: ["Mindestens 20\u00a0% Eigenkapital brauchst du.", "Davon mind. die Hälfte nicht aus der Pensionskasse."],
    balken: "Weiter 👉",
  },
  {
    foto: false,
    titel: "2. Max. ein Drittel",
    zeilen: ["Wohnkosten max. ⅓ deines Bruttoeinkommens.", "Die Bank rechnet mit ca. 5\u00a0% Zins – nicht mit dem heutigen."],
    balken: "Weiter 👉",
  },
  {
    foto: false,
    titel: "3. Nebenkosten einplanen",
    zeilen: ["Notar, Grundbuch, Steuern: rund 2\u00a0bis\u00a05\u00a0% vom Kaufpreis.", "Dazu jedes Jahr ca. 1\u00a0% für den Unterhalt."],
    balken: "Weiter 👉",
  },
  {
    foto: false,
    titel: "4. Säule 3a clever nutzen",
    zeilen: ["Indirekt amortisieren:", "Du sparst Steuern und baust gleichzeitig Vermögen auf."],
    balken: "Weiter 👉",
  },
  {
    foto: false,
    titel: "5. Offerten vergleichen",
    zeilen: ["Bank, Versicherung, Pensionskasse.", "Schon 0,2\u00a0% weniger Zins sparen dir Tausende Franken."],
    balken: "Weiter 👉",
  },
  {
    foto: false,
    titel: "6. Hypothek aufteilen",
    zeilen: ["Ein Mix aus Festhypothek und SARON verteilt dein Zinsrisiko."],
    balken: "Weiter 👉",
  },
  {
    foto: false,
    titel: "Welcher Tipp war neu für dich?",
    zeilen: ["Schreib mir die Nummer in die Kommentare 🤍", "Keine Finanzberatung – lass dich vor dem Kauf persönlich beraten."],
    balken: "Folgen ➕ @aufbruchsvision",
  },
];

export const Vorstellung: React.FC<VorstellungProps> = ({ foto, titel, zeilen, balken }) => (
  <AbsoluteFill>
    <Img src={staticFile("wasser-hintergrund.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
    <AbsoluteFill style={{ background: "rgba(60,42,28,0.18)" }} />
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", padding: "0 90px", textAlign: "center", gap: 30 }}>
      {foto && (
        <div style={{ width: 270, height: 270, borderRadius: "50%", overflow: "hidden", border: "8px solid rgba(250,243,234,0.95)", boxShadow: "0 10px 30px rgba(40,25,15,0.35)", marginBottom: 10 }}>
          <Img src={staticFile("foto-hocke.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: "scale(2.6)", transformOrigin: "74% 66%" }} />
        </div>
      )}
      <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 70, lineHeight: 1.15, color: "white", textShadow: SCHATTEN }}>{titel}</div>
      {zeilen.map((z) => (
        <div key={z} style={{ fontFamily: SANS, fontWeight: 500, fontSize: 46, lineHeight: 1.3, color: "white", textShadow: SCHATTEN }}>
          {z}
        </div>
      ))}
      {balken && (
        <div
          style={{
            marginTop: 26,
            fontFamily: SANS,
            fontWeight: 800,
            fontSize: 48,
            color: BRAUN,
            background: "rgba(250,243,234,0.96)",
            padding: "20px 40px",
            borderRadius: 18,
            boxShadow: "0 10px 30px rgba(40,25,15,0.3)",
          }}
        >
          {balken}
        </div>
      )}
    </AbsoluteFill>
    <div style={{ position: "absolute", left: 0, right: 0, bottom: 50, textAlign: "center", fontFamily: "Georgia, serif", fontSize: 24, letterSpacing: 1, color: "rgba(255,255,255,0.75)" }}>
      AufbruchsVision
    </div>
  </AbsoluteFill>
);

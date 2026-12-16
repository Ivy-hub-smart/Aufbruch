import "@fontsource/montserrat/500.css";
import "@fontsource/montserrat/800.css";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { z } from "zod";

const SANS = "Montserrat, sans-serif";
const BRAUN = "#4a3424";
const GOLD = "#f6d27a";
const SCHATTEN = "0 2px 6px rgba(10,20,40,0.55), 0 4px 28px rgba(10,20,40,0.75)";

// Weihnachts-Karussell (4:5) und Stories (9:16) für den Sales Circle.
// Hintergrund: Standbild aus dem Earth-Zoom-Weihnachtsvideo (Hütte, Nordlicht, Schnee).
// szene: Bild scharf (Titelfolie), sonst unscharf und abgedunkelt für gut lesbaren Text.
// kicker: kleine goldene Zeile über dem Titel. platzUnten: Text nach oben, unten frei für Sticker.
const folie = z.object({
  szene: z.boolean(),
  kicker: z.string().optional(),
  titel: z.string(),
  zeilen: z.array(z.string()),
  balken: z.string().optional(),
  werbung: z.boolean().optional(),
  platzUnten: z.boolean().optional(),
});
export const weihnachtSchema = folie;
export type WeihnachtProps = z.infer<typeof folie>;

export const WEIHNACHT: WeihnachtProps[] = [
  {
    szene: true,
    kicker: "🎄 Ehrlich gesagt …",
    titel: "Dieses Jahr habe ich mir selbst ein Geschenk gemacht. 🎁",
    zeilen: ["Es lag nicht unter dem Baum."],
    balken: "Was es war? 👉",
  },
  {
    szene: false,
    kicker: "Letzte Weihnachten",
    titel: "«Nächstes Jahr ändert sich was.»",
    zeilen: ["Dann kam der Januar.", "Gleicher Alltag. Gleiche Zweifel.", "Kennst du das? 🤍"],
    balken: "Weiter 👉",
  },
  {
    szene: false,
    kicker: "Mein Geschenk an mich",
    titel: "Ich habe einfach angefangen.",
    zeilen: ["Mein 2. Einkommen aufzubauen – neben dem Job, Schritt für Schritt.", "Nicht perfekt. Aber echt."],
    balken: "Weiter 👉",
  },
  {
    szene: false,
    kicker: "Bevor du 2027 startest",
    titel: "3 Tipps, die ich gerne früher gewusst hätte:",
    zeilen: [
      "🎄 Warte nicht auf den 1. Januar. 10 Minuten heute zählen mehr.",
      "⭐ Lerne von jemandem, der den Weg schon geht.",
      "🤍 Such dir Menschen, die dich mitziehen statt bremsen.",
    ],
    balken: "Speichern 🔖 & weiter 👉",
  },
  {
    szene: false,
    kicker: "Darum der Sales Circle",
    titel: "Gemeinsam statt allein.",
    zeilen: ["Lernen, umsetzen, dranbleiben – mit Menschen, die das gleiche Ziel haben.", "Genau das hat mir gefehlt."],
    balken: "Weiter 👉",
    werbung: true,
  },
  {
    szene: true,
    kicker: "🎁 Mein Weihnachtsgeschenk an dich",
    titel: "Gratis-Guide: Strategischer Einstieg ins digitale Einkommen",
    zeilen: ["Plus: wie ich im Sales Circle gestartet bin."],
    balken: "Kommentiere GESCHENK 👇",
    werbung: true,
  },
];

// Stories (9:16), unten bleibt Platz für Umfrage-, Fragen- oder Link-Sticker
export const WEIHNACHT_STORIES: WeihnachtProps[] = [
  {
    szene: true,
    kicker: "🎄 Ehrliche Frage zum Jahresende",
    titel: "Was soll 2027 anders sein?",
    zeilen: [],
    platzUnten: true,
  },
  {
    szene: false,
    kicker: "Morgen verrate ich es dir 🎁",
    titel: "Was ich mir dieses Jahr selbst geschenkt habe",
    zeilen: ["Und was du dir wünschst? 👇"],
    platzUnten: true,
  },
  {
    szene: true,
    kicker: "🎁 Mein Weihnachtsgeschenk an dich",
    titel: "Gratis-Guide: Dein Einstieg ins digitale Einkommen",
    zeilen: [],
    balken: "Werbung · Link 👇",
    platzUnten: true,
  },
];

export const Weihnacht: React.FC<WeihnachtProps> = ({ szene, kicker, titel, zeilen, balken, werbung, platzUnten }) => (
  <AbsoluteFill style={{ background: "#10203a" }}>
    <Img
      src={staticFile("weihnacht-hintergrund.jpg")}
      style={{
        width: "100%",
        height: "100%",
        objectFit: "cover",
        objectPosition: "50% 55%",
        filter: szene ? "none" : "blur(18px) saturate(1.1)",
        transform: szene ? "none" : "scale(1.08)",
      }}
    />
    <AbsoluteFill
      style={{
        background: szene
          ? "linear-gradient(180deg, rgba(10,22,45,0.72) 0%, rgba(10,22,45,0.35) 45%, rgba(10,22,45,0.15) 65%, rgba(10,22,45,0.55) 100%)"
          : "rgba(12,26,52,0.5)",
      }}
    />
    <AbsoluteFill
      style={{
        alignItems: "center",
        justifyContent: szene || platzUnten ? "flex-start" : "center",
        paddingTop: platzUnten ? 300 : szene ? 140 : 0,
        paddingLeft: 80,
        paddingRight: 80,
        textAlign: "center",
        gap: 30,
      }}
    >
      {kicker && (
        <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 38, letterSpacing: 1, color: GOLD, textShadow: SCHATTEN }}>{kicker}</div>
      )}
      <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 72, lineHeight: 1.14, color: "white", textShadow: SCHATTEN }}>{titel}</div>
      {zeilen.map((z) => (
        <div key={z} style={{ fontFamily: SANS, fontWeight: 500, fontSize: 44, lineHeight: 1.3, color: "white", textShadow: SCHATTEN }}>
          {z}
        </div>
      ))}
      {balken && !szene && <Balken text={balken} />}
    </AbsoluteFill>
    {/* Auf Bild-Folien sitzt der Balken unten über dem Schnee */}
    {balken && szene && (
      <div style={{ position: "absolute", left: 0, right: 0, bottom: platzUnten ? 560 : 120, display: "flex", justifyContent: "center" }}>
        <Balken text={balken} />
      </div>
    )}
    <div style={{ position: "absolute", left: 0, right: 0, bottom: 44, textAlign: "center", fontFamily: "Georgia, serif", fontSize: 24, letterSpacing: 1, color: "rgba(255,255,255,0.8)" }}>
      AufbruchsVision{werbung ? " · Werbung" : ""}
    </div>
  </AbsoluteFill>
);

const Balken: React.FC<{ text: string }> = ({ text }) => (
  <div
    style={{
      marginTop: 20,
      fontFamily: SANS,
      fontWeight: 800,
      fontSize: 48,
      color: BRAUN,
      background: "rgba(250,243,234,0.97)",
      padding: "20px 40px",
      borderRadius: 18,
      boxShadow: "0 10px 30px rgba(10,20,40,0.4)",
    }}
  >
    {text}
  </div>
);

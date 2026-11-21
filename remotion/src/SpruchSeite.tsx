import "@fontsource/montserrat/500.css";
import "@fontsource/montserrat/600.css";
import "@fontsource/cormorant-garamond/600.css";
import "@fontsource/cormorant-garamond/600-italic.css";
import { AbsoluteFill, Audio, Easing, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { z } from "zod";
import { BRAUN, Hintergrund, SALBEI, SANS, SERIF, TEXT } from "./WeichKarussell";

// Spruch auf einer Seite (1080×1920, 7 s) im weichen Stil: alles steht von Anfang an da,
// nur sanftes Einblenden und ein leichter Zoom. Texte im sicheren Bereich (oben 250, rechts 160 frei).
export const SPRUCH_DAUER = 210;
export const spruchSchema = z.object({ hook: z.string(), zeilen: z.array(z.string()) });
export type SpruchProps = z.infer<typeof spruchSchema>;

// Texte aus dem 30-Tage-Plan; je Tag zwei: Morgen, Abend
export const SPRUECHE: SpruchProps[] = [
  { hook: "Über Geld spricht man nicht?", zeilen: ["Genau deshalb wissen so viele nicht, wie es geht."] },
  { hook: "Sparen ist nicht, was übrig bleibt.", zeilen: ["Sparen ist, was du zuerst zur Seite legst."] },
];

const weich = (f: number, von: number, dauer: number) =>
  interpolate(f, [von, von + dauer], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });

export const SpruchSeite: React.FC<SpruchProps> = ({ hook, zeilen }) => {
  const f = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const zoom = interpolate(f, [0, durationInFrames], [1.05, 1]);
  const textRein = weich(f, 0, 16);
  const unten = weich(f, 10, 20);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ transform: `scale(${zoom})` }}>
        <Hintergrund />
      </AbsoluteFill>
      {/* ruhiges Klavier, am Ende ausgeblendet */}
      <Audio
        src={staticFile("gedanke-klavier.wav")}
        volume={(fr) => 0.7 * interpolate(fr, [durationInFrames - 24, durationInFrames], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })}
      />
      <AbsoluteFill style={{ justifyContent: "center", padding: "0 160px 260px 100px", opacity: textRein, transform: `translateY(${(1 - textRein) * 20}px)` }}>
        <div style={{ fontFamily: SERIF, fontWeight: 600, fontSize: 112, lineHeight: 1.04, color: BRAUN, textWrap: "balance" }}>{hook}</div>
        <div style={{ fontFamily: SERIF, fontSize: 52, color: SALBEI, margin: "40px 0 40px" }}>~ 🌿 ~</div>
        <div style={{ display: "flex", flexDirection: "column", gap: 22 }}>
          {zeilen.map((z) => (
            <div key={z} style={{ fontFamily: SERIF, fontStyle: "italic", fontWeight: 600, fontSize: 70, lineHeight: 1.16, color: TEXT, textWrap: "balance" }}>
              {z}
            </div>
          ))}
        </div>
      </AbsoluteFill>
      {/* kleine Signatur: rundes Foto + Name, über dem Bereich der Bildunterschrift */}
      <div style={{ position: "absolute", left: 100, top: 1370, display: "flex", alignItems: "center", gap: 22, opacity: unten }}>
        <div style={{ width: 104, height: 104, borderRadius: "50%", overflow: "hidden", background: "linear-gradient(180deg, #dfe6d6, #f0ddd0)", border: "5px solid rgba(255,255,255,0.8)" }}>
          <Img src={staticFile("foto-blazer.png")} style={{ width: "140%", marginLeft: "-20%", marginTop: "-4%" }} />
        </div>
        <div>
          <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 32, color: BRAUN }}>@aufbruchsvision</div>
          <div style={{ fontFamily: SANS, fontWeight: 500, fontSize: 26, color: SALBEI, letterSpacing: 1 }}>Finanzen & Eigenheim einfach</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

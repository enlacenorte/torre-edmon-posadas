import React from 'react';
import {
  AbsoluteFill,
  interpolate,
  useCurrentFrame,
  useVideoConfig,
  Img,
  staticFile,
  Audio
} from 'remotion';

// Escenas visuales sin texto ni locución (Pura inmersión arquitectónica y musical)
const scenes = [
  {
    src: "https://edmonposadas.vercel.app/assets/curated_v2/fachada_torre_edmon.webp",
    scaleStart: 1.0,
    scaleEnd: 1.15,
    transXStart: 0,
    transXEnd: -20
  },
  {
    src: "https://edmonposadas.vercel.app/assets/curated_v2/interior_living_rio.webp",
    scaleStart: 1.12,
    scaleEnd: 1.0,
    transXStart: 15,
    transXEnd: 0
  },
  {
    src: "https://edmonposadas.vercel.app/assets/curated_v2/balcon_rio_parana.webp",
    scaleStart: 1.0,
    scaleEnd: 1.18,
    transXStart: 0,
    transXEnd: 15
  },
  {
    src: "https://edmonposadas.vercel.app/assets/curated_v2/master_suite_rio.webp",
    scaleStart: 1.05,
    scaleEnd: 1.15,
    transXStart: -10,
    transXEnd: 0
  },
  {
    src: "https://edmonposadas.vercel.app/assets/curated_v2/rooftop_piscina_parana.webp",
    scaleStart: 1.0,
    scaleEnd: 1.12,
    transXStart: 0,
    transXEnd: -15
  }
];

export const ReelCinematicoEdmon: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames, fps } = useVideoConfig();

  const framesPerScene = Math.floor(durationInFrames / scenes.length);
  const currentSceneIndex = Math.min(
    Math.floor(frame / framesPerScene),
    scenes.length - 1
  );

  const sceneProgress = (frame % framesPerScene) / framesPerScene;
  const currentScene = scenes[currentSceneIndex];

  // Interpolación de cámara fluida (Ken Burns lento)
  const scale = interpolate(
    sceneProgress,
    [0, 1],
    [currentScene.scaleStart, currentScene.scaleEnd]
  );

  const transX = interpolate(
    sceneProgress,
    [0, 1],
    [currentScene.transXStart, currentScene.transXEnd]
  );

  // Transición suave de entrada y salida (Dissolve / Fade)
  const fadeDuration = 12; // frames
  const localFrame = frame % framesPerScene;
  let opacity = 1;

  if (localFrame < fadeDuration) {
    opacity = interpolate(localFrame, [0, fadeDuration], [0, 1]);
  } else if (localFrame > framesPerScene - fadeDuration) {
    opacity = interpolate(
      localFrame,
      [framesPerScene - fadeDuration, framesPerScene],
      [1, 0]
    );
  }

  return (
    <AbsoluteFill style={{ backgroundColor: '#0a0b0d' }}>
      {/* Fondo cinematográfico con desenfoque suave para llenar encuadre vertical 9:16 */}
      <AbsoluteFill style={{ filter: 'blur(35px) brightness(0.4)', transform: 'scale(1.2)' }}>
        <Img
          src={currentScene.src}
          style={{ width: '100%', height: '100%', objectFit: 'cover' }}
        />
      </AbsoluteFill>

      {/* Imagen principal nítida con movimiento de cámara suave */}
      <AbsoluteFill
        style={{
          opacity,
          transform: `scale(${scale}) translateX(${transX}px)`,
          transition: 'opacity 0.1s linear',
          display: 'flex',
          justifyContent: 'center',
          alignItems: 'center',
          overflow: 'hidden'
        }}
      >
        <Img
          src={currentScene.src}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            boxShadow: '0 20px 50px rgba(0,0,0,0.8)'
          }}
        />
      </AbsoluteFill>

      {/* Viñeta sutil para calidez editorial */}
      <AbsoluteFill
        style={{
          background: 'radial-gradient(circle, rgba(0,0,0,0) 65%, rgba(10,11,13,0.7) 100%)',
          pointerEvents: 'none'
        }}
      />
    </AbsoluteFill>
  );
};

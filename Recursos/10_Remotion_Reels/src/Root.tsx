import React from 'react';
import { Composition } from 'remotion';
import { ReelCinematicoEdmon } from './ReelCinematicoEdmon';

export const Root: React.FC = () => {
  return (
    <>
      <Composition
        id="ReelTorreEdmon"
        component={ReelCinematicoEdmon}
        durationInFrames={30 * 15} // 15 segundos a 30 fps
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{
          title: "Torre Edmon",
          duration: 15
        }}
      />
    </>
  );
};

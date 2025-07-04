import { ZapIcon } from 'lucide-react'; 
import React, { useRef } from 'react';


const LightningIcons = ({lightningRefs})  => {


    return <><div className="absolute top-4 left-4">
          <div ref={el => lightningRefs.current[0] = el}>
            <ZapIcon className="h-6 w-6 text-yellow-300 lightning-icon" />
          </div>
        </div>
        <div className="absolute top-4 right-4">
          <div ref={el => lightningRefs.current[1] = el}>
            <ZapIcon className="h-6 w-6 text-yellow-300 lightning-icon" />
          </div>
        </div>
        <div className="absolute bottom-4 left-4">
          <div ref={el => lightningRefs.current[2] = el}>
            <ZapIcon className="h-6 w-6 text-yellow-300 lightning-icon" />
          </div>
        </div>
        <div className="absolute bottom-4 right-4">
          <div ref={el => lightningRefs.current[3] = el}>
            <ZapIcon className="h-6 w-6 text-yellow-300 lightning-icon" />
          </div>
        </div></>

}

export default LightningIcons;
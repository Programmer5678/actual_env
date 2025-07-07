import React, { useState, useRef, useContext } from 'react';
import { CheckCircleIcon, XCircleIcon , ZapIcon } from 'lucide-react';
import {LanguageContext} from '../LanguageStuff'
import LinkToHomePage from '../components/LinkToHomePage';
import { SubmitMessage, SubmitButton  } from '../components/Submit';

async function fetch_request(){

  const response = await fetch('http://127.0.0.1:8000/update_db', {method : "PUT"} )
  // if (!response.ok) throw new Error('Network error');

  let data = "";
  if(response.status != 204) {
    data = await response.json()
  }

  return { success : (response.status == 204), data : data }

}

const SimpleRequest = () => {

  const lang  = useContext(LanguageContext)
  console.log("current lang: ", lang)

  const [status, setStatus] = useState<'idle' | 'loading' | 'success' | 'error'>('idle');
  const [message, setMessage] = useState('');
  const lightningRef1 = useRef<HTMLDivElement>(null);
  const lightningRef2 = useRef<HTMLDivElement>(null);
  const handleRequest = async () => {
    setStatus('loading');

    const fetch_result = await fetch_request();

    if (fetch_result.success) {
      setStatus('success');
      setMessage('Excel updated successfully! Boobies');

      // Trigger lightning animation
      if (lightningRef1.current && lightningRef2.current) {
        lightningRef1.current.classList.add('lightning-animate');
        lightningRef2.current.classList.add('lightning-animate');

        setTimeout(() => {
          if (lightningRef1.current && lightningRef2.current) {
            lightningRef1.current.classList.remove('lightning-animate');
            lightningRef2.current.classList.remove('lightning-animate');
          }
        }, 1000);
      }
    } else {
      setStatus('error');
      setMessage('Failed to update Excel. Error: ' + JSON.stringify(fetch_result.data));
    }
  };

  return <div className="max-w-2xl mx-auto">
      <LinkToHomePage />
      <div className="bg-slate-800 p-8 rounded-lg shadow-lg border border-slate-700 relative">
        <div className="absolute top-4 left-4">
          <div ref={lightningRef1}>
            <ZapIcon className="h-6 w-6 text-yellow-300 lightning-icon" />
          </div>
        </div>
        <div className="absolute top-4 right-4">
          <div ref={lightningRef2}>
            <ZapIcon className="h-6 w-6 text-yellow-300 lightning-icon" />
          </div>
        </div>
        <h2 className="text-2xl font-bold text-white mb-6 text-center">
          {lang == 'en' ? "Simple Excel Update" : "שינוי תוכן באקסל"}
        </h2>
        <div className="text-center mb-8">
          <p className="text-gray-300 mb-6">
            {lang == 'en' ? "Click the button below to send a request to update the Excel file." : "לחץ על מנת לבצע שינויים בכלל האקסלים אוטומטית בהתאם לשינויים הידניים שבוצעו"}
          </p>
          <SubmitButton onClick={handleRequest} disabled={status === 'loading'} status={status}/>
        </div>
        <SubmitMessage status={status} message={message}/>
      </div>
    </div>;
};
export default SimpleRequest;
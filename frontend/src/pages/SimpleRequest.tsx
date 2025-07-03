import React, { useState, useRef } from 'react';
import { CheckCircleIcon, XCircleIcon, ArrowLeftIcon, ZapIcon } from 'lucide-react';
import { Link } from 'react-router-dom';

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
      <Link to="/" className="inline-flex items-center text-indigo-400 hover:text-indigo-300 mb-6">
        <ArrowLeftIcon className="h-4 w-4 mr-1" /> Back to Home
      </Link>
      <div className="bg-slate-800 p-8 rounded-lg shadow-lg border border-slate-700 relative">
        <div className="absolute top-4 left-4">
          <div ref={lightningRef1}>
            <ZapIcon className="h-6 w-6 text-yellow-300 filter drop-shadow-[0_0_8px_rgba(253,224,71,0.8)]" />
          </div>
        </div>
        <div className="absolute top-4 right-4">
          <div ref={lightningRef2}>
            <ZapIcon className="h-6 w-6 text-yellow-300 filter drop-shadow-[0_0_8px_rgba(253,224,71,0.8)]" />
          </div>
        </div>
        <h2 className="text-2xl font-bold text-white mb-6 text-center">
          Simple Excel Update
        </h2>
        <div className="text-center mb-8">
          <p className="text-gray-300 mb-6">
            Click the button below to send a request to update the Excel file.
          </p>
          <button onClick={handleRequest} disabled={status === 'loading'} className="bg-indigo-600 text-white px-6 py-3 rounded-md font-medium hover:bg-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-400 focus:ring-offset-2 focus:ring-offset-slate-800 disabled:opacity-50 disabled:cursor-not-allowed">
            {status === 'loading' ? 'Processing...' : 'Update Excel'}
          </button>
        </div>
        {status === 'success' && <div className="flex items-center p-4 bg-green-900/50 border border-green-700 rounded-md">
            <CheckCircleIcon className="h-5 w-5 text-green-400 mr-3" />
            <p className="text-green-300">{message}</p>
          </div>}
        {status === 'error' && <div className="flex items-center p-4 bg-red-900/50 border border-red-700 rounded-md">
            <XCircleIcon className="h-5 w-5 text-red-400 mr-3" />
            <p className="text-red-300">{message}</p>
          </div>}
      </div>
    </div>;
};
export default SimpleRequest;
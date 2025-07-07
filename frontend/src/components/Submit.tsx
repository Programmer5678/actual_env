import React, { useState, useContext } from 'react'; // ✅ Only useState is used
import { CheckCircleIcon, XCircleIcon } from 'lucide-react'; // ✅ Both used in SubmitMessage
import { LanguageContext } from '../LanguageStuff';

export const SubmitMessage = ({status, message}) => {
  return <div dir="ltr">{status === 'success' && <div className="mt-6 flex items-center p-4 bg-green-900/50 border border-green-700 rounded-md">
          <CheckCircleIcon className="h-5 w-5 text-green-400 mr-3" />
          <p className="text-green-300">{message}</p>
        </div>}
      {status === 'error' && <div className="mt-6 flex items-center p-4 bg-red-900/50 border border-red-700 rounded-md">
          <XCircleIcon className="h-5 w-5 text-red-400 mr-3" />
          <p className="text-red-300">{message}</p>
        </div>}</div>
}


export const SubmitButton = ({ onClick, disabled, status }) => {

  const lang = useContext(LanguageContext)

  return (
    <div className="text-center">
      <button
        onClick={onClick}
        disabled={disabled}
        className="bg-indigo-600 text-white px-8 py-3 rounded-md font-medium hover:bg-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-400 focus:ring-offset-2 focus:ring-offset-slate-900 disabled:opacity-50 disabled:cursor-not-allowed"
      >
        {status === 'loading' 
          ? (lang === 'en' ? 'Processing...' : 'מעבד...') 
          : (lang === 'en' ? 'Process All Actions' : 'סע')}
      </button>

    </div>
  );
};

export const Submit = ({listActionBlockInfo, actionType, animateLightning}) => {

  const [status, setStatus] = useState<'idle' | 'loading' | 'success' | 'error'>('idle');
  const [message, setMessage] = useState('');

    // Prepares the request body for the PUT API call
  const createRequestBody = () => {
    return listActionBlockInfo.map(obj => {

      return {
        view_name: obj.actionSelectedSheet,
        ids: obj.actionBlockRowIds,
      };
    });
  };

  // Sends the PUT request to the backend and returns whether it succeeded and the response message
  const sendChangeIdsRequest = async (body) => {
    try {
      const response = await fetch('http://127.0.0.1:8000/'+ actionType.uri, {
        method: actionType.method,
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(body)
      });

      const data = await response.json();
      return { ok: response.ok, detail: data.detail };
    } catch (error) {
      return { ok: false, detail: error.message || 'Unknown error occurred' };
    }
  };

  // Called when the request succeeds
  // Changes status to 'success', sets success message and triggers animation
  const handleSuccess = (detail) => {
    setStatus('success'); // Changes button color to green and enables it again
    setMessage(
      `Successfully processed ${listActionBlockInfo.length} action block${listActionBlockInfo.length !== 1 ? 's' : ''}!\n${detail}`
    );
    animateLightning(); // Optional success animation
  };

  // Called when the request fails
  // Changes status to 'error' and sets error message
  const handleError = (detail) => {
    setStatus('error'); // Changes button color to red and enables it again
    setMessage(`Failed to update Excel rows. Please check your inputs and try again.\n${detail}`);
  };

  // Main handler for submit button click
  const handleSubmit = async () => {
    setStatus('loading'); // Disables the submit button and shows "Processing..."

    const body = createRequestBody(); // Build request body from the current action block info
    const { ok, detail } = await sendChangeIdsRequest(body); // Send request and get result

    if (ok) {
      handleSuccess(detail); // Show green success message
    } else {
      handleError(detail); // Show red error message
    }
  };

  return <>
   <SubmitButton onClick={handleSubmit} status={status}
   disabled = {listActionBlockInfo.length === 0 || status === 'loading'} />
   <SubmitMessage status={status} message={message}/>
  </>
}


import React, { useState, useRef } from 'react';
import { PlusIcon, ArrowLeftIcon, CheckCircleIcon, XCircleIcon, ZapIcon } from 'lucide-react';
import { Link } from 'react-router-dom';
import ActionBlock from '../components/ActionBlock';
const ExcelUpdater = () => {


  const [ listActionBlockInfo, setListActionBlockInfo ] = useState( [
    {
      actionBlockId: Date.now(), 
      actionBlockRowIds: []
    }
  ])

  const [status, setStatus] = useState<'idle' | 'loading' | 'success' | 'error'>('idle');
  const [message, setMessage] = useState('');

  const lightningRefs = useRef<Array<HTMLDivElement | null>>([]);

  const addBlock = () => {

    setListActionBlockInfo((listActionBlockInfo) => {
      const newListActionBlockInfo = [...listActionBlockInfo];
      newListActionBlockInfo.push({
        actionBlockId: Date.now(),
        actionBlockRowIds: [],
      });
      return newListActionBlockInfo;
    });

    console.log("current : \n", listActionBlockInfo)

  };
  const removeBlock = (indexToRemove: number) => {

    setListActionBlockInfo(listActionBlockInfo.filter((_, index) => index !== indexToRemove));

  };
  const animateLightning = () => {
    lightningRefs.current.forEach(ref => {
      if (ref) {
        ref.classList.add('lightning-animate');
        setTimeout(() => {
          if (ref) {
            ref.classList.remove('lightning-animate');
          }
        }, 1000);
      }
    });
  };

  // Prepares the request body for the PUT API call
  const createRequestBody = () => {
    return listActionBlockInfo.map(obj => ({
      view_name: 'view1',
      ids: obj.actionBlockRowIds
    }));
  };

  // Sends the PUT request to the backend and returns whether it succeeded and the response message
  const sendChangeIdsRequest = async (body) => {
    const response = await fetch('http://127.0.0.1:8000/change_ids', {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(body)
    });

    const data = await response.json();
    return { ok: response.ok, detail: data.detail };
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




  const handleUpdateActionRowIds = (index: number, newActionRowIds: string[]) => {
  setListActionBlockInfo((prev) => {
    console.log("current listActionBlockInfo before changing anything --> ", prev);
    const updated = structuredClone(prev);
    updated[index].actionBlockRowIds = newActionRowIds;
    return updated;
  });
};

  const renderActionBlock = (
  blockInfo: { actionBlockId: number; actionBlockRowIds: string[] },
  index: number
) => {

  console.log("blockInfo and index and actionBlockRowIds : ", blockInfo , index, blockInfo.actionBlockRowIds )

  return <ActionBlock
    key={blockInfo.actionBlockId}
    index={index}
    onDelete={() => removeBlock(index)}
    actionRowIds={blockInfo.actionBlockRowIds}
    updateActionRowIds={(newRowIds) => handleUpdateActionRowIds(index, newRowIds)}
  />
};


  return <div className="max-w-3xl mx-auto">
      <Link to="/" className="inline-flex items-center text-indigo-400 hover:text-indigo-300 mb-6">
        <ArrowLeftIcon className="h-4 w-4 mr-1" /> Back to Home
      </Link>
      <div className="bg-slate-800 p-8 rounded-lg shadow-lg mb-6 border border-slate-700 relative">
        {/* Lightning icons at corners */}
        <div className="absolute top-4 left-4">
          <div ref={el => lightningRefs.current[0] = el}>
            <ZapIcon className="h-6 w-6 text-yellow-300 filter drop-shadow-[0_0_8px_rgba(253,224,71,0.8)]" />
          </div>
        </div>
        <div className="absolute top-4 right-4">
          <div ref={el => lightningRefs.current[1] = el}>
            <ZapIcon className="h-6 w-6 text-yellow-300 filter drop-shadow-[0_0_8px_rgba(253,224,71,0.8)]" />
          </div>
        </div>
        <div className="absolute bottom-4 left-4">
          <div ref={el => lightningRefs.current[2] = el}>
            <ZapIcon className="h-6 w-6 text-yellow-300 filter drop-shadow-[0_0_8px_rgba(253,224,71,0.8)]" />
          </div>
        </div>
        <div className="absolute bottom-4 right-4">
          <div ref={el => lightningRefs.current[3] = el}>
            <ZapIcon className="h-6 w-6 text-yellow-300 filter drop-shadow-[0_0_8px_rgba(253,224,71,0.8)]" />
          </div>
        </div>
        <h2 className="text-2xl font-bold text-white mb-6">
          Excel Row Manager
        </h2>
        <p className="text-gray-300 mb-6">
          Add multiple action blocks to add, update, or remove rows from your
          Excel file.
        </p>
        {/* {blocks.map((block, index) => <ActionBlock key={block.id} index={index} onDelete={() => removeBlock(index)} 
        actionRowIds={ listActionBlockRowIds[index] } updateActionRowIds={(newActionRowIds) => {
          setListActionBlockRowIds((listActionBlockRowIds) => {
            console.log("current listActionBlockRowIds before changing anything --> ", listActionBlockRowIds)
            const newListRowIds = [...listActionBlockRowIds];   // ✅ make a copy
            newListRowIds[index] = newActionRowIds;        // ✅ safe mutation on copy
            return newListRowIds;                    // ✅ return new list
          });


        }} />)} */}

        {listActionBlockInfo.map(renderActionBlock)}

        <button onClick={addBlock} className="w-full border-2 border-dashed border-slate-600 rounded-md py-4 flex items-center justify-center text-gray-400 hover:text-indigo-400 hover:border-indigo-500 transition-colors">
          <PlusIcon className="h-5 w-5 mr-2" />
          Add Another Action Block
        </button>
      </div>
      <div className="text-center">
        <button onClick={handleSubmit} disabled={listActionBlockInfo.length === 0 || status === 'loading'} className="bg-indigo-600 text-white px-8 py-3 rounded-md font-medium hover:bg-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-400 focus:ring-offset-2 focus:ring-offset-slate-900 disabled:opacity-50 disabled:cursor-not-allowed">
          {status === 'loading' ? 'Processing...' : 'Process All Actions'}
        </button>
      </div>
      {status === 'success' && <div className="mt-6 flex items-center p-4 bg-green-900/50 border border-green-700 rounded-md">
          <CheckCircleIcon className="h-5 w-5 text-green-400 mr-3" />
          <p className="text-green-300">{message}</p>
        </div>}
      {status === 'error' && <div className="mt-6 flex items-center p-4 bg-red-900/50 border border-red-700 rounded-md">
          <XCircleIcon className="h-5 w-5 text-red-400 mr-3" />
          <p className="text-red-300">{message}</p>
        </div>}
    </div>;
};
export default ExcelUpdater;
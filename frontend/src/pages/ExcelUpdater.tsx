import React, { useState, useRef } from 'react'; // ✅ useState, useRef both used
import { ArrowLeftIcon } from 'lucide-react'; // ✅ Used in <ArrowLeftIcon />
import { Link } from 'react-router-dom'; // ✅ Used in <Link>
import LightningIcons from '../components/LightningIcons'; // ✅ Used in JSX
import { actionTypes, ActionType, ActionBlockInfo } from '../types'; // ✅ All types and constants used
import ActionBlockList from '../components/ActionBlockList'; // ✅ Used in JSX
import Submit from "../components/Submit"; // ✅ Used at bottom


const ExcelUpdater = () => {

  const [listActionBlockInfo, setListActionBlockInfo] = useState<ActionBlockInfo[]>([]); 
  const [actionType, setActionType] = useState<ActionType>('add');

  const lightningRefs = useRef<Array<HTMLDivElement | null>>([]);


  const handleActionTypeChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    setActionType(e.target.value as ActionType);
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



  return <div className="max-w-3xl mx-auto">
      <Link to="/" className="inline-flex items-center text-indigo-400 hover:text-indigo-300 mb-6">
        <ArrowLeftIcon className="h-4 w-4 mr-1" /> Back to Home
      </Link>
      <div className="bg-slate-800 p-8 rounded-lg shadow-lg mb-6 border border-slate-700 relative">
        {/* Lightning icons at corners */}
        <LightningIcons lightningRefs={lightningRefs} />
        <h2 className="text-2xl font-bold text-white mb-6">
          Excel Row Manager
        </h2>
        <div className="mb-6">
          <label className="block text-sm font-medium text-gray-200 mb-1">
            Action Type (applies to all blocks)
          </label>
          <select value={actionType} onChange={handleActionTypeChange} className="w-full bg-slate-700 border-slate-600 text-white rounded-md shadow-sm focus:border-indigo-500 focus:ring-indigo-500">
            {Object.keys(actionTypes).map(x => (
              <option key={x} value={x}>{x}</option>
            ))}
          </select>
        </div>
        <p className="text-gray-300 mb-6">
          Add multiple action blocks to add, update, or remove rows from your
          Excel file.
        </p>

        <ActionBlockList listActionBlockInfo={listActionBlockInfo} setListActionBlockInfo={setListActionBlockInfo}/>
      </div>


      <Submit actionType={actionType} listActionBlockInfo={listActionBlockInfo} animateLightning={animateLightning}/>

    </div>;
};
export default ExcelUpdater;
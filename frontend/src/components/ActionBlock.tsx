import React, { useState } from 'react';
import { Trash2Icon, ChevronDownIcon, ChevronUpIcon, AlertCircleIcon } from 'lucide-react';
type ActionType = 'add' | 'update' | 'remove';
interface ActionBlockProps {
  onDelete: () => void;
  index: number;
}
const ActionBlock: React.FC<ActionBlockProps> = ({
  onDelete,
  index,
  actionRowIds,
  updateActionRowIds
}) => {
  const [actionType, setActionType] = useState<ActionType>('add');

  // const [actionRowIds, setActionRowIds] = useState<string[]>([]);
  const setActionRowIds = updateActionRowIds
  // setActionRowIds(  )

  const [inputValue, setInputValue] = useState('');
  const [isExpanded, setIsExpanded] = useState(false);
  const [validationError, setValidationError] = useState<string | null>(null);
  // Number of IDs to show in collapsed view
  const previewCount = 3;
  const handleActionTypeChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    setActionType(e.target.value as ActionType);
  };
  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    console.log("The input value is..., ", e.target.value)
    setInputValue(e.target.value);
    setValidationError(null);
  };
  const validateInput = (input: string): boolean => {
    // Empty input is valid (though it won't be added)
    if (!input.trim()) return true;
    // Check for comma-separated format
    if (input.includes(',')) {
      const parts = input.split(',').map(part => part.trim());
      for (const part of parts) {
        // Each part should be a number without spaces
        if (!/^\d+$/.test(part)) {
          setValidationError(`Invalid format: "${part}" contains non-numeric characters or spaces`);
          return false;
        }
      }
      return true;
    }
    // Check for space-separated format
    else {
      const parts = input.split(' ').filter(part => part.trim() !== '');
      for (const part of parts) {
        if (!/^\d+$/.test(part)) {
          setValidationError(`Invalid format: "${part}" contains non-numeric characters`);
          return false;
        }
      }
      return true;
    }
  };
  const addRowId = () => {
    if (inputValue.trim() && validateInput(inputValue)) {
      if (inputValue.includes(',')) {
        // Handle comma-separated values
        const newIds = inputValue.split(',').map(id => id.trim()).filter(id => id !== '');
        console.log("The ids after split: ", newIds)

        setActionRowIds([...actionRowIds, ...newIds]);
      } else {
        // Handle space-separated values
        const newIds = inputValue.split(' ').filter(id => id.trim() !== '');
        console.log("The ids after split: ", newIds)

        console.log("new set ", [...actionRowIds, ...newIds])

        setActionRowIds([...actionRowIds, ...newIds]);
      }
      setInputValue('');
      setValidationError(null);
    }
  };
  const removeRowId = (indexToRemove: number) => {
    setActionRowIds(actionRowIds.filter((_, i) => i !== indexToRemove));
  };
  const toggleExpand = () => {
    setIsExpanded(!isExpanded);
  };
  return <div className="bg-slate-800 p-6 rounded-lg shadow-md mb-6 relative border border-slate-700">
      <button onClick={onDelete} className="absolute top-3 right-3 text-gray-400 hover:text-red-400" aria-label="Delete block">
        <Trash2Icon className="h-5 w-5" />
      </button>
      <div className="mb-4">
        <label className="block text-sm font-medium text-gray-200 mb-1">
          Action Type
        </label>
        <select value={actionType} onChange={handleActionTypeChange} className="w-full bg-slate-700 border-slate-600 text-white rounded-md shadow-sm focus:border-indigo-500 focus:ring-indigo-500">
          <option value="add">Add</option>
          <option value="update">Update</option>
          <option value="remove">Remove</option>
        </select>
      </div>
      <div className="mb-2">
        <label className="block text-sm font-medium text-gray-200 mb-1">
          Row IDs (Enter numbers separated by spaces or commas)
        </label>
        <div className="flex">
          <input type="text" value={inputValue} onChange={handleInputChange} placeholder="Example: 123 456 789 or 123, 456, 789" className={`flex-grow bg-slate-700 border-slate-600 text-white rounded-l-md shadow-sm focus:ring-indigo-500 placeholder-gray-400 ${validationError ? 'border-red-400 focus:border-red-500' : 'focus:border-indigo-500'}`} />
          <button onClick={addRowId} className="bg-indigo-600 text-white px-4 py-2 rounded-r-md hover:bg-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-400 focus:ring-offset-2 focus:ring-offset-slate-800">
            Add
          </button>
        </div>
        {validationError && <div className="mt-1 flex items-center text-red-400 text-sm">
            <AlertCircleIcon className="h-4 w-4 mr-1" />
            <span>{validationError}</span>
          </div>}
        <div className="mt-1 text-xs text-gray-400">
          Valid formats: "123 456 789" or "123, 456, 789" (numbers only)
        </div>
      </div>
      {actionRowIds.length > 0 && <div className="mt-4">
          <div className="flex justify-between items-center mb-2">
            <label className="block text-sm font-medium text-gray-200">
              Selected Row IDs: ({actionRowIds.length})
            </label>
            {actionRowIds.length > previewCount && <button onClick={toggleExpand} className="text-indigo-400 hover:text-indigo-300 text-sm flex items-center">
                {isExpanded ? <>
                    <span className="mr-1">Collapse</span>
                    <ChevronUpIcon className="h-4 w-4" />
                  </> : <>
                    <span className="mr-1">Expand</span>
                    <ChevronDownIcon className="h-4 w-4" />
                  </>}
              </button>}
          </div>
          <div className="bg-slate-700 rounded-md overflow-hidden">
            <div className={`${isExpanded ? 'max-h-60 overflow-y-auto' : 'max-h-full'}`}>
              <ul className="divide-y divide-slate-600">
                {/* Show either all IDs when expanded or just the first few when collapsed */}
                {(isExpanded ? actionRowIds : actionRowIds.slice(0, previewCount)).map((id, i) => <li key={i} className="px-3 py-2 flex justify-between items-center">
                      <span className="text-gray-200">{id}</span>
                      <button onClick={() => removeRowId(i)} className="text-gray-400 hover:text-red-400 focus:outline-none" aria-label="Remove row ID">
                        &times;
                      </button>
                    </li>)}
              </ul>
            </div>
            {/* Show ellipsis indicator when collapsed and there are more items */}
            {!isExpanded && actionRowIds.length > previewCount && <div className="px-3 py-2 text-center text-gray-400 bg-slate-750 cursor-pointer hover:bg-slate-650" onClick={toggleExpand}>
                {actionRowIds.length - previewCount} more...
              </div>}
          </div>
        </div>}
      <div className="mt-4 text-sm text-gray-400">
        Block #{index + 1}: {actionType} {actionRowIds.length} row
        {actionRowIds.length !== 1 ? 's' : ''}
      </div>
    </div>;
};
export default ActionBlock;
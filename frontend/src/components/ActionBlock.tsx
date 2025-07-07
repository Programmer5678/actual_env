import React, { useState, useContext } from 'react';
import {
  Trash2Icon,
  ChevronDownIcon,
  ChevronUpIcon,
  AlertCircleIcon
} from 'lucide-react';
import { LanguageContext } from '../LanguageStuff';
import { ActionBlockInfo } from '../types';

interface PreviewIdsProps {
  rowIds: number[];
  removeRowId: (indexToRemove: number) => void;
}


// This prop previews all the ids. it only shows previewCount ids but can collapse to show full scrollable list
const PreviewIds: React.FC<PreviewIdsProps> = ({ rowIds, removeRowId }) => {
  const lang = useContext(LanguageContext);
  const [isExpanded, setIsExpanded] = useState(false);
  const toggleExpand = () => setIsExpanded(!isExpanded);
  const previewCount = 3;

  if (rowIds.length === 0) return null;

  return (
    <div className="mt-4">
      <div className="flex justify-between items-center mb-2">
        <label className="block text-sm font-medium text-gray-200">
          {lang === 'en'
            ? `Selected Row IDs: (${rowIds.length})`
            : `מזהי שורות שנבחרו: (${rowIds.length})`}
        </label>

        {rowIds.length > previewCount && (
          <button
            onClick={toggleExpand}
            className="text-indigo-400 hover:text-indigo-300 text-sm flex items-center"
          >
            {isExpanded ? (
              <>
                <span className="mr-1">{lang === 'en' ? 'Collapse' : 'הסתר'}</span>
                <ChevronUpIcon className="h-4 w-4" />
              </>
            ) : (
              <>
                <span className="mr-1">{lang === 'en' ? 'Expand' : 'הצג עוד'}</span>
                <ChevronDownIcon className="h-4 w-4" />
              </>
            )}
          </button>
        )}
      </div>

      <div className="bg-slate-700 rounded-md overflow-hidden">
        <div className={`${isExpanded ? 'max-h-60 overflow-y-auto' : 'max-h-full'}`}>
          <ul className="divide-y divide-slate-600">
            {(isExpanded ? rowIds : rowIds.slice(0, previewCount)).map((id, i) => (
              <li key={i} className="px-3 py-2 flex justify-between items-center">
                <span className="text-gray-200">{id}</span>
                <button
                  onClick={() => removeRowId(i)}
                  className="text-gray-400 hover:text-red-400 focus:outline-none"
                  aria-label={lang === 'en' ? 'Remove row ID' : 'הסר מזהה שורה'}
                >
                  &times;
                </button>
              </li>
            ))}
          </ul>
        </div>

        {!isExpanded && rowIds.length > previewCount && (
          <div
            className="px-3 py-2 text-center text-gray-400 bg-slate-750 cursor-pointer hover:bg-slate-650"
            onClick={toggleExpand}
          >
            {lang === 'en'
              ? `${rowIds.length - previewCount} more...`
              : `+${rowIds.length - previewCount} נוספים`}
          </div>
        )}
      </div>
    </div>
  );
};

interface ActionBlockProps {
  index: number;
  onDelete: () => void;
  sheetOptions: string[];
  info: ActionBlockInfo;
  update: {
    selectedSheet: (sheet: string) => void;
    rowIds: (rowIds: number[]) => void;
  };
  actionTypePlainText: string;
}

const ActionBlock: React.FC<ActionBlockProps> = ({
  index,
  onDelete,
  sheetOptions,
  info,
  update,
  actionTypePlainText
}) => {
  const lang = useContext(LanguageContext);
  const [inputValue, setInputValue] = useState('');
  const [validationError, setValidationError] = useState<string | null>(null);

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setInputValue(e.target.value);
    setValidationError(null);
  };

  const handleSheetChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    update.selectedSheet(e.target.value);
  };

  const validateInput = (input: string): boolean => {
    if (!input.trim()) return true;

    const parts = input.includes(',')
      ? input.split(',').map(part => part.trim())
      : input.split(' ').filter(part => part.trim() !== '');

    for (const part of parts) {
      if (!/^\d+$/.test(part)) {
        setValidationError(
          lang === 'en'
            ? `Invalid format: "${part}" contains non-numeric characters${input.includes(',') ? ' or spaces' : ''}`
            : `פורמט לא חוקי: "${part}" מכיל תווים לא מספריים`
        );
        return false;
      }
    }

    return true;
  };

  const addRowId = () => {
    if (inputValue.trim() && validateInput(inputValue)) {
      const newIds = inputValue
        .split(inputValue.includes(',') ? ',' : ' ')
        .map(id => id.trim())
        .filter(id => id !== '');

      update.rowIds([...info.actionBlockRowIds, ...newIds]);
      setInputValue('');
      setValidationError(null);
    }
  };

  const removeRowId = (indexToRemove: number) => {
    update.rowIds(info.actionBlockRowIds.filter((_, i) => i !== indexToRemove));
  };

  return (
    <div className="bg-slate-800 p-6 rounded-lg shadow-md mb-6 relative border border-slate-700">
      <button
        onClick={onDelete}
        className="absolute top-3 right-3 text-gray-400 hover:text-red-400"
        aria-label={lang === 'en' ? 'Delete block' : 'מחק בלוק'}
      >
        <Trash2Icon className="h-5 w-5" />
      </button>

      <div className="mb-4">
        <label className="block text-sm font-medium text-gray-200 mb-1">
          {lang === 'en' ? 'Sheet' : 'גיליון'}
        </label>
        <select
          value={info.actionSelectedSheet}
          onChange={handleSheetChange}
          className="w-full bg-slate-700 border-slate-600 text-white rounded-md shadow-sm focus:border-indigo-500 focus:ring-indigo-500"
        >
          {sheetOptions.map(sheet => (
            <option key={sheet} value={sheet}>
              {sheet}
            </option>
          ))}
        </select>
      </div>

      <div className="mb-2">
        <label className="block text-sm font-medium text-gray-200 mb-1">
          {lang === 'en'
            ? 'Row IDs (Enter numbers separated by spaces or commas)'
            : 'מזהי שורות (הכנס מספרים מופרדים ברווחים או פסיקים)'}
        </label>
        <div className="flex">
          <input
            type="text"
            dir="ltr"
            value={inputValue}
            onChange={handleInputChange}
            placeholder={
              lang === 'en'
                ? 'Example: 123 456 789 or 123, 456, 789'
                : 'לדוגמה: 123 456 789 או 123, 456, 789'
            }
            className={`${
              lang === 'en' ? '' : 'rtl-placeholder'
            } flex-grow bg-slate-700 border-slate-600 text-white rounded-l-md shadow-sm focus:ring-indigo-500 placeholder-gray-400 ${
              validationError ? 'border-red-400 focus:border-red-500' : 'focus:border-indigo-500'
            }`}
          />
          <button
            onClick={addRowId}
            className={`${lang === 'en' ? '' : 'rotate-container-180'} bg-indigo-600 text-white px-4 py-2 rounded-r-md hover:bg-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-400 focus:ring-offset-2 focus:ring-offset-slate-800`}
          >
            <span style={{ display: 'block' }}>
              {lang === 'en' ? 'Add' : 'הוסף'}
            </span>
          </button>

        </div>

        {validationError && (
          <div className="mt-1 flex items-center text-red-400 text-sm">
            <AlertCircleIcon className="h-4 w-4 mr-1" />
            <span>{validationError}</span>
          </div>
        )}

        <div className="mt-1 text-xs text-gray-400">
          {lang === 'en'
            ? 'Valid formats: "123 456 789" or "123, 456, 789" (numbers only)'
            : 'פורמטים חוקיים: "123 456 789" או "123, 456, 789" (מספרים בלבד)'}
        </div>
      </div>

      <PreviewIds rowIds={info.actionBlockRowIds} removeRowId={removeRowId} />

      <div className="mt-4 text-sm text-gray-400">
        {lang === 'en'
          ? `Block #${index + 1}: ${actionTypePlainText} ${info.actionBlockRowIds.length} row${
              info.actionBlockRowIds.length !== 1 ? 's' : ''
            } in ${info.actionSelectedSheet}`
          : `בלוק #${index + 1}: ${actionTypePlainText} ${info.actionBlockRowIds.length} ${
              info.actionBlockRowIds.length !== 1 ? 'שורות' : 'שורה'
            } בגיליון ${info.actionSelectedSheet}`}
      </div>
    </div>
  );
};

export default ActionBlock;

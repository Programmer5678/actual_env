import React, { useState, useRef, useContext } from 'react';
import LightningIcons from '../components/LightningIcons';
import { actionTypes, ActionType, ActionBlockInfo } from '../types';
import ActionBlockList from '../components/ActionBlockList';
import {Submit} from "../components/Submit";
import { LanguageContext } from '../LanguageStuff';

import LinkToHomePage from '../components/LinkToHomePage'

const ExcelUpdater = () => {
  const lang = useContext(LanguageContext);

  const [listActionBlockInfo, setListActionBlockInfo] = useState<ActionBlockInfo[]>([]);
  const [actionType, setActionType] = useState<ActionType>( actionTypes[0] );

  const lightningRefs = useRef<Array<HTMLDivElement | null>>([]);

  const handleActionTypeChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    const selectedActionTypeId = Number(e.target.value)
    const selectedAction = actionTypes.find(el => el.id === selectedActionTypeId );
    setActionType( selectedAction );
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

  return (
    <div className="max-w-3xl mx-auto">

      <LinkToHomePage />

      <div className="bg-slate-800 p-8 rounded-lg shadow-lg mb-6 border border-slate-700 relative">
        <LightningIcons lightningRefs={lightningRefs} />

        <h2 className="text-2xl font-bold text-white mb-6">
          {lang === 'en' ? "Excel Row Manager" : "ניהול שורות אקסל"}
        </h2>

        <div className="mb-6">
          <label className="block text-sm font-medium text-gray-200 mb-1">
            {lang === 'en' ? "Action Type (applies to all blocks)" : "סוג פעולה (חל על כל הבלוקים)"}
          </label>
          <select
            value={actionType.id}
            onChange={handleActionTypeChange}
            className="w-full bg-slate-700 border-slate-600 text-white rounded-md shadow-sm focus:border-indigo-500 focus:ring-indigo-500"
          >
            {actionTypes.map(action => (
              <option key={action.id} value={action.id}>
                { ( lang == "en" ? action.plaintext_en : action.plaintext_he )}
              </option>
            ))}

          </select>
        </div>

        <p className="text-gray-300 mb-6">
          {lang === 'en'
            ? "Add multiple action blocks to add, update, or remove rows from your Excel file."
            : "בצע מספר פעולות על שורות קבצי אקסל"}
        </p>

        <ActionBlockList
          actionTypePlainText={( lang == "en" ? actionType.plaintext_en : actionType.plaintext_he ) }
          listActionBlockInfo={listActionBlockInfo}
          setListActionBlockInfo={setListActionBlockInfo}
        />
      </div>

      <Submit
        actionType={actionType}
        listActionBlockInfo={listActionBlockInfo}
        animateLightning={animateLightning}
      />
    </div>
  );
};

export default ExcelUpdater;

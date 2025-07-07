import React, {createContext} from 'react';

export type Language = 'en' | 'he';
export const LanguageContext = createContext<Language | undefined>(undefined);

//The language selector - select he or english
export const LanguageSelector: React.FC<Props> = ({ language, setLanguage }) => {
  return (
    <div className="absolute top-4 right-4 bg-slate-900 text-white rounded-full shadow-md border border-slate-700 px-3 py-1 text-sm">
      <button
        onClick={() => setLanguage('en')}
        className={`px-2 transition-colors ${
          language === 'en' ? 'text-indigo-400 font-semibold' : 'text-slate-400 hover:text-white'
        }`}
      >
        EN
      </button>
      <span className="text-slate-500">|</span>
      <button
        onClick={() => setLanguage('he')}
        className={`px-2 transition-colors ${
          language === 'he' ? 'text-indigo-400 font-semibold' : 'text-slate-400 hover:text-white'
        }`}
      >
        עברית
      </button>
    </div>
  );
};

// dont forget to import useContext
// import {LanguageContext} from '../LanguageStuff'
// const lang = useContext(LanguageContext)
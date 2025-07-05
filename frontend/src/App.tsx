import React, {useState} from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import Home from './pages/Home';
import SimpleRequest from './pages/SimpleRequest';
import ExcelUpdater from './pages/ExcelUpdater';
import {LanguageSelector, LanguageContext, Language} from './LanguageStuff';

const MainRouter = () => {
  return <Router>
          <Routes>
            <Route path="/" element={<Layout />}>
              <Route index element={<Home />} />
              <Route path="simple-request" element={<SimpleRequest />} />
              <Route path="excel-updater" element={<ExcelUpdater />} />
            </Route>
          </Routes>
        </Router>
}

export function App() {

  const [language, setLanguage] = useState<Language>('he');

  return <LanguageContext.Provider value={language}>
      <LanguageSelector language={language} setLanguage={setLanguage} />
      <div dir={ language == 'en' ? 'ltr' : 'rtl' } lang={language} >
        <MainRouter />
      </div>
    </LanguageContext.Provider>
    ;
}
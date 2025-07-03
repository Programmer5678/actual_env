import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import Home from './pages/Home';
import SimpleRequest from './pages/SimpleRequest';
import ExcelUpdater from './pages/ExcelUpdater';
export function App() {
  return <Router>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Home />} />
          <Route path="simple-request" element={<SimpleRequest />} />
          <Route path="excel-updater" element={<ExcelUpdater />} />
        </Route>
      </Routes>
    </Router>;
}
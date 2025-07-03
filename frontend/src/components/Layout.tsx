import React from 'react';
import { Outlet } from 'react-router-dom';
import Header from './Header';
const Layout = () => {
  return <div className="flex flex-col min-h-screen bg-slate-900">
      <Header />
      <main className="flex-grow container mx-auto px-4 py-8">
        <Outlet />
      </main>
      <footer className="bg-slate-800 py-4 text-center text-gray-400 text-sm">
        <div className="container mx-auto">YOSSI Excel Management Tool</div>
      </footer>
    </div>;
};
export default Layout;
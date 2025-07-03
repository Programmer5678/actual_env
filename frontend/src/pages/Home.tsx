import React from 'react';
import { Link } from 'react-router-dom';
import { FileSpreadsheetIcon, ListIcon } from 'lucide-react';
const Home = () => {
  return <div className="max-w-3xl mx-auto">
      <section className="text-center mb-12">
        <h2 className="text-3xl font-bold text-white mb-4">Welcome to YOSSI</h2>
        <p className="text-xl text-gray-300">Excel Management Made Simple</p>
      </section>
      <div className="grid md:grid-cols-2 gap-8">
        <Link to="/simple-request" className="bg-slate-800 p-8 rounded-lg shadow-md hover:shadow-lg transition-shadow flex flex-col items-center text-center border border-slate-700 hover:border-indigo-500">
          <FileSpreadsheetIcon className="h-16 w-16 text-indigo-400 mb-4" />
          <h3 className="text-xl font-semibold text-white mb-2">
            Simple Excel Update
          </h3>
          <p className="text-gray-300">
            Send a request to update Excel with one click
          </p>
        </Link>
        <Link to="/excel-updater" className="bg-slate-800 p-8 rounded-lg shadow-md hover:shadow-lg transition-shadow flex flex-col items-center text-center border border-slate-700 hover:border-indigo-500">
          <ListIcon className="h-16 w-16 text-indigo-400 mb-4" />
          <h3 className="text-xl font-semibold text-white mb-2">
            Excel Row Manager
          </h3>
          <p className="text-gray-300">
            Add, update, or remove multiple Excel rows
          </p>
        </Link>
      </div>
    </div>;
};
export default Home;